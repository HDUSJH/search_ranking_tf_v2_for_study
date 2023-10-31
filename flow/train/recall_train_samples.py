import sys, os
import warnings
from itertools import chain
import numpy as np
import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, MapType, StructField, StructType, ArrayType, BinaryType
from pyspark.sql.window import Window
from pyspark.sql.dataframe import DataFrame
import random

warnings.filterwarnings('ignore')


@F.udf(StringType())
def join_logid(req, mid, qry, item, neg_item):
    req = str(req) if req is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(qry) if qry is not None else "0"
    item = str(item) if item is not None else "0"
    neg_item = str(neg_item) if neg_item is not None else "0"
    return "_".join([req, mid, qry, item, neg_item])


schema_ent = ArrayType(
    StructType([
        StructField("id", StringType(), True),
        StructField("type_id", IntegerType(), True),
        StructField("value", BinaryType(), True)
    ])
)


@F.udf(schema_ent)
def gen_entity_list(req, uid, qry, item, neg_item, global_neg_item, global_neg_item_2):
    """

    召回侧工程的映射关系见：http://gitlab.tools.vipshop.com/tesseract/merger/-/blob/master/merger/comm/internal_define.h#L278
    具体的枚举值如下
    enum SearchRecallEntityType {      // 描述|id类型|是否有value|level|字段填充
      kSearchRecallEntityContext = 1,  // 上下文 | requestid| 有|0|other    //////////暂时不用
      kSearchRecallEntityQuery = 3,    // 搜索词 | query | 无| 0| memory
      kSearchRecallEntityUser = 4,     // 用户   |uid   |无 |0  |redis    /////////暂时不用
      kSearchRecallEntityQp = 5,       // 搜索词分词| log_id(request_id)| 无|0| memory
      kSearchRecallEntityUserRT = 6,   // 搜索词分词| query| 无|0| memory
    };
    注意：由于召回双塔建模的特殊性，商品侧线上的typeid没有定义，因此，商品侧特征的typeId可以自由定义

    :param req: 请求ID
    :param uid: 用户ID(注意不是mid)
    :param qry: 搜索词query
    :param item: 商品ID
    :param neg_item: 负样本商品ID
    :return: 返回一个数组，保存了特征和ID的映射关系
    """

    x = []

    if req is not None and req != '':
        x.append((req, 1, None))  # context
        x.append((req, 5, None))  # QP
        x.append((req, 6, None))  # userRT

    if qry is not None and qry != "":
        x.append((qry, 3, None))  # QueryExtra
        x.append((qry, 7, None))  # QueryFeedbackV2

    if uid is not None and int(uid) > 0:
        x.append((uid, 4, None))  # user

    # 上面的id均按照merger的定义来配置，接下来的item特征，可以自定义
    if item is not None and str(item) != '':
        x.append((item, 8, None))  # Item(pos)
        x.append((item, 9, None))  # ItemExtra(pos)
        x.append((item, 10, None))  # 新增的item特征 by leo04.zhang

    # 负样本的特征同上述的正样本特征
    if neg_item is not None and str(neg_item) != '':
        x.append((neg_item, 11, None))
        x.append((neg_item, 12, None))
        x.append((neg_item, 13, None))

    if global_neg_item is not None and str(global_neg_item) != '':
        x.append((global_neg_item, 15, None))
        x.append((global_neg_item, 16, None))
        x.append((global_neg_item, 17, None))

    if global_neg_item_2 is not None and str(global_neg_item_2) != '':
        x.append((global_neg_item_2, 15, None))
        x.append((global_neg_item_2, 16, None))
        x.append((global_neg_item_2, 17, None))

    return x


@F.udf(MapType(StringType(), StringType()))
def gen_dummy_extra():
    return {"dummy": "1"}


def get_pos_clk(df_imp, sc):
    # 1.取点击数据并过滤低频query
    df_imp.registerTempTable("tmp_tab_df_imp")
    sql_1 = \
        """
        select a.*
        from
        (
            select 
                request_id, mid, user_id, item_id, search_query, is_clk, is_like, is_addcart, is_order 
            from tmp_tab_df_imp 
            where is_clk > 0 and user_id > 0 and search_query is not null and search_query <> '' and request_id is not null
        ) a
        join
        (
            select 
                search_query 
            from tmp_tab_df_imp 
            where search_query is not null and search_query <> ''
            group by search_query 
            having count(*) > {k}
        ) b
        on a.search_query = b.search_query
        """.format(k=DROP_LOW_FREQ_QRY)
    df_res = sc.sql(sql_1)
    print("[DEBUG] get_pos_clk, cnt df_res: {}".format(df_res.count()))

    return df_res


def get_neg_of_clk(df_clk, df_imp, sc, dt):
    # 点击正样本, 从同mid+search_query下进行负采样 (当天用户同query所有曝光未点击商品)

    df_pos = df_clk.withColumn("row_num",
                               F.row_number().over(Window.partitionBy("mid", "search_query").orderBy(F.lit(1)))
                               )
    # print("[DEBUG] get_neg_of_clk_only, cnt#0 df_pos: {}".format(df_pos.count()))

    sql_1 = \
        """
        select
            a.mid, a.search_query, a.item_id, b.pos_cnt
        from
        (
            select mid, search_query, item_id 
            from tmp_tab_df_imp 
            where is_clk = 0 
        ) a
        join
        (
            select mid, search_query, max(row_num) as pos_cnt 
            from tmp_tab_df_pos 
            group by mid, search_query
        ) b on a.mid = b.mid and a.search_query = b.search_query
        left join
        (
            select 
                distinct mid, search_query, item_id 
            from tmp_tab_df_imp where is_clk > 0
        ) c on a.mid = c.mid and a.search_query = c.search_query and a.item_id = c.item_id
        where c.item_id is null
        """

    df_pos.registerTempTable("tmp_tab_df_pos")
    df_imp.registerTempTable("tmp_tab_df_imp")
    df_neg_cand = sc.sql(sql_1)
    # print("[DEBUG] get_neg_of_clk_only, cnt#1 df_neg_cand: {}".format(df_neg_cand.count()))

    sql_2 = \
        """
        select
            mid, search_query, item_id, row_num
        from
        (
            select
                mid, 
                search_query, 
                item_id, 
                pos_cnt,
                row_number() over(partition by mid, search_query order by rand()) as row_num
            from tmp_tab_df_neg_cand
        ) a
        where row_num <= pos_cnt
        """

    df_neg_cand.registerTempTable("tmp_tab_df_neg_cand")
    df_neg_cand = sc.sql(sql_2)

    sql_3 = \
        """
        select
            a.request_id, a.mid, a.user_id, a.item_id, a.search_query, a.is_clk, a.is_like, a.is_addcart, a.is_order,
            b.item_id as neg_item_id
        from
        (
            select
                request_id, mid, user_id, item_id, search_query, is_clk, is_like, is_addcart, is_order, row_num
            from tmp_tab_df_pos
        ) a
        join
        (
            select
                mid, search_query, item_id, row_num
            from tmp_tab_df_neg_cand
        ) b
        on a.mid = b.mid and a.search_query = b.search_query and a.row_num = b.row_num
        where a.item_id != b.item_id
        """

    df_pos.registerTempTable("tmp_tab_df_pos")
    df_neg_cand.registerTempTable("tmp_tab_df_neg_cand")

    df_res = sc.sql(sql_3)
    print("[DEBUG] get_neg_of_clk_only, cnt df_res: {}".format(df_res.count()))

    return df_res


def get_global_neg_sample(df_res, sc, dt):
    # 取出现有的数据
    df_res.createOrReplaceTempView("current_neg")
    sql_global_1 = """
        select 
            request_id, 
            mid, 
            user_id, 
            item_id, 
            search_query, 
            is_addcart, 
            is_order,
            neg_item_id,
            global_neg_item,
            global_neg_item_2
        from
        (
            select 
                request_id, 
                mid, 
                user_id, 
                item_id, 
                search_query, 
                is_addcart, 
                is_order,
                neg_item_id,
                cast(rand() * 5000000 as int) as rank_index
            from current_neg
        )as tb_base
        left join
        (  
            select 
                goods_id as global_neg_item,
                row_number() over(order by rand()) as rank_index
            from vip_searecap_sea.ads_search_item_statistic_smooth
            where dt = '{dt}'
        )as tb_info on tb_base.rank_index = tb_info.rank_index
        left join
        (
            select 
                goods_id as global_neg_item_2,
                row_number() over(order by rand()) as rank_index
            from vip_searecap_sea.ads_search_item_statistic_smooth
            where dt = '{dt}' and order_pv_30d > 0 and cart_pv_30d > 0
        )as tb_info_2 on tb_base.rank_index = tb_info_2.rank_index
    """.format(dt=dt)
    return sc.sql(sql_global_1)


def gen_negtive_sample_rate(date, spark_context: SparkSession):
    sample_rate_sql = """        
        select 
            goods_id,
            click_uv_rate
        from
        (
            select 
                goods_id,
                power(click_uv, 0.75)/(sum(power(click_uv, 0.75)) over() + 0.0) as click_uv_rate
            from 
            (
                select 
                    goods_id,
                    if(sum(click_uv) = 0, 1, sum(click_uv)) as click_uv
                from vip_searecap_sea.ads_search_item_daily_statistic
                where dt = '{dt}'
                group by goods_id
            )as tb_base
        )as tb_base
        """.format(dt=date)
    sample_rate_data = spark_context.sql(sample_rate_sql)
    sample_map = sample_rate_data.rdd.map(lambda x: (x[0], x[1])).collectAsMap()

    items = np.array(list(sample_map.keys()))
    props = np.array([sample_map[item] for item in items])

    bc_items = spark_context.sparkContext.broadcast(items)
    bc_props = spark_context.sparkContext.broadcast(props)
    return bc_items, bc_props


def gen_expose_data(date, spark_context):
    print("[LOG] Start generate base expose data...")
    expose_data = """
            select
                request_id,
                user_mid as mid, 
                user_id, 
                goods_id  as item_id, 
                search_query, 
                is_clk, 
                1 as is_like,
                is_spu_addcart as is_addcart, 
                is_spu_order as is_order
            from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
            where dt = '{dt}'
                and imp_shuffle_flag in (1,2)
                and user_id is not null and user_id > 0
                and search_query is not null and search_query <> ''
                and request_id is not null
                and length(search_query) <= 66
        """.format(dt=date)
    print(f"[LOG] The sql is {expose_data}")
    return spark_context.sql(expose_data)


def gen_sampled_positive_sample(date, spark_context, base_data_view):
    print(f'Start gen_sampled_positive_sample...')
    sample_rate_sql = """
        select 
            tb_base.request_id,
            tb_base.mid, 
            tb_base.user_id, 
            tb_base.item_id, 
            tb_base.search_query, 
            tb_base.is_clk, 
            tb_base.is_like,
            tb_base.is_addcart, 
            tb_base.is_order,
            tb_base.rand_data,
            tb_info.sample_rate
        from
        (
            select 
                request_id,
                mid, 
                user_id, 
                item_id, 
                search_query, 
                is_clk, 
                is_like,
                is_addcart, 
                is_order,
                rand() as rand_data
            from {base_data_view}
            where is_clk = 1
        )as tb_base
        inner join
        (
            select 
                search_query 
            from {base_data_view} 
            where search_query is not null and search_query <> ''
            group by search_query 
            having count(*) > 3
        ) as tb_filter on tb_base.search_query = tb_filter.search_query
        left join
        (
            select 
                goods_id,
                (sqrt(click_pv_rate/0.00001) + 1) * 0.00001/click_pv_rate as sample_rate
            from
            (
                select 
                    goods_id,
                    click_pv,
                    click_pv/(sum(click_pv) over() + 0.0) as click_pv_rate
                from 
                (
                    select 
                        goods_id,
                        if(sum(click_pv) = 0, 1, sum(click_pv)) as click_pv
                    from vip_searecap_sea.ads_search_item_daily_statistic
                    where dt = '{dt}'
                    group by goods_id
                )as tb_base
            )as tb_base
        )as tb_info on tb_base.item_id = tb_info.goods_id
        
        """.format(dt=date, base_data_view=base_data_view)
    # where tb_base.rand_data <= tb_info.sample_rate
    print(f'The sql is {sample_rate_sql}')
    return spark_context.sql(sample_rate_sql)


def gen_hard_neg(expose_sample_view, spark_context: SparkSession):
    print(f'Start gen_hard_neg_props...')
    hard_neg_prop_sql = """
        select 
            item_id,
            power(uv, 0.75)/(sum(power(uv, 0.75)) over() + 0.0) as rate
        from 
        (
            select 
                item_id, 
                count(distinct mid) as uv
            from {expose_sample_view}
            where is_clk = 1
            group by item_id
        )as tb_base
    """.format(expose_sample_view=expose_sample_view)
    hard_neg_props_data = spark_context.sql(hard_neg_prop_sql)
    hard_neg_props_map = hard_neg_props_data.rdd.map(lambda x: (x[0], x[1])).collectAsMap()

    items = np.array(list(hard_neg_props_map.keys()))
    props = np.array([hard_neg_props_map[item] for item in items])

    positive_count = gen_positive_count(expose_sample_view='expose_sample_view', sc=sc)
    bc_neg_list = sc.sparkContext.broadcast(np.random.choice(a=items, size=positive_count * 5, p=props))
    bc_neg_size = sc.sparkContext.broadcast(positive_count * 5)
    return bc_neg_list, bc_neg_size


def gen_positive_count(expose_sample_view, sc: SparkSession):
    sample_count_sql = """
        select 
            item_id
        from {expose_sample_view}
        where is_clk = 1
    """.format(expose_sample_view=expose_sample_view)
    return sc.sql(sample_count_sql).count()


def add_neg_sample(sampled_list, sampled_size, current):
    _sampled_list = sampled_list.value
    _sampled_size = sampled_size.value
    max_try = 1000
    try_time = 0
    ans = set()
    while True:
        try_time += 1
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= max_try:
            for _ in range(3 - len(ans)):
                ans.add(_sampled_list[random.randint(0, _sampled_size)])
            return list(ans)

        sampled_item = _sampled_list[random.randint(0, _sampled_size)]
        if len(ans) < 3:
            if sampled_item == current or sampled_item in ans:
                continue
            else:
                ans.add(sampled_item)
        else:
            return list(ans)


def add_hard_neg(positive_sample_view, neg_list, neg_size, sc: SparkSession):
    print(f'Start add_hard_neg...')
    positive_sql = """
        select 
            request_id,
            mid, 
            user_id, 
            item_id, 
            search_query, 
            is_clk, 
            is_like,
            is_addcart, 
            is_order
        from {positive_sample_view}
    """.format(positive_sample_view=positive_sample_view)
    positive_data = sc.sql(positive_sql)
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query',
            'is_clk', 'is_like', 'is_addcart', 'is_order',
            'hard_neg_1', 'hard_neg_2', 'hard_neg_3']
    positive_data = positive_data.repartition(2500).rdd.map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], add_neg_sample(neg_list, neg_size, x.item_id))
    ).map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9][0], x[9][1], x[9][2])
    ).toDF(cols)
    return positive_data


def gen_easy_neg(date, spark_context: SparkSession):
    print(f'Start gen_easy_neg_prop...')
    sample_rate_sql = """        
        select 
            goods_id,
            power(click_uv, 0.75)/(sum(power(click_uv, 0.75)) over() + 0.0) as rate
        from 
        (
            select 
                goods_id,
                if(sum(click_uv) = 0, 1, sum(click_uv)) as click_uv
            from vip_searecap_sea.ads_search_item_daily_statistic
            where dt = '{dt}'
            group by goods_id
        )as tb_base
        """.format(dt=date)
    sample_rate_data = spark_context.sql(sample_rate_sql)
    sample_map = sample_rate_data.rdd.map(lambda x: (x[0], x[1])).collectAsMap()
    neg_item_count = sample_rate_data.count()

    items = np.array(list(sample_map.keys()))
    props = np.array([sample_map[item] for item in items])

    bc_list = sc.sparkContext.broadcast(np.random.choice(a=items, size=neg_item_count * 5, p=props))
    bc_size = sc.sparkContext.broadcast(neg_item_count * 5)
    return bc_list, bc_size


def add_easy_neg(base_data_view, neg_list, neg_size, spark_context: SparkSession):
    print(f'Start add_easy_neg...')
    base_data_sql = """
        select 
            request_id,
            mid, 
            user_id, 
            item_id, 
            search_query, 
            is_clk, 
            is_like,
            is_addcart, 
            is_order,
            hard_neg_1,
            hard_neg_2
        from {base_data_view}
    """.format(base_data_view=base_data_view)
    base_data = spark_context.sql(base_data_sql)
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query',
            'is_clk', 'is_like', 'is_addcart', 'is_order',
            'hard_neg_1', 'hard_neg_2', 'hard_neg_3','easy_neg_1', 'easy_neg_2', 'easy_neg_3']
    base_data = base_data.repartition(2500).rdd.map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], add_neg_sample(neg_list, neg_size, x.item_id))
    ).map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], x[11], x[12][0], x[12][1], x[12][2])
    ).toDF(cols)
    return base_data


if __name__ == '__main__':

    os.environ['HADOOP_USER_NAME'] = 'hdfs'
    sc = SparkSession.builder.appName("Search-Recall-UQI-Heat-Beat").enableHiveSupport().getOrCreate()

    dt = sys.argv[2]  # 外部传入的日期参数

    expose_data = gen_expose_data(date=dt, spark_context=sc)  # 产出基本的数据集合
    expose_data.createOrReplaceTempView("expose_data_view")

    # 生成正样本
    positive_sample = gen_sampled_positive_sample(date=dt, spark_context=sc, base_data_view='expose_data_view')
    positive_sample.createOrReplaceTempView("positive_sample_view")
    positive_sample.repartition(2000).write.mode("overwrite").format('ORC').saveAsTable("temp_vip_searecap_sea.leo_check_positive_sample")

    # 开始拼接 hard negative
    hard_neg_list, hard_neg_size = gen_hard_neg(expose_sample_view='expose_data_view', spark_context=sc)
    sample_with_hard_neg = add_hard_neg(positive_sample_view='positive_sample_view',neg_list=hard_neg_list,neg_size=hard_neg_size,sc=sc)
    sample_with_hard_neg.createOrReplaceTempView("sample_with_hard_neg_view")
    sample_with_hard_neg.write.mode("overwrite").format('ORC').saveAsTable("temp_vip_searecap_sea.leo_check_sample_with_hard_neg")

    # 开始生成热门打压的负样本并进行 全局负采样
    easy_neg_list, easy_neg_size = gen_easy_neg(date=dt, spark_context=sc)
    sample = add_easy_neg(base_data_view='sample_with_hard_neg_view', neg_list=easy_neg_list, neg_size=easy_neg_size, spark_context=sc)
    sample.write.mode("overwrite").format('ORC').saveAsTable("temp_vip_searecap_sea.leo_check_sample")

    # # 计算商品的采样概率  easy_neg_list, easy_neg_size
    # bc_items, bc_props = gen_negtive_sample_rate(date=dt, spark_context=sc)
    #
    # # 正样本进行热门商品打压
    # item_positive_sample = gen_sampled_positive_sample(date=dt, spark_context=sc, base_data=expose_data, bc_items=bc_items, bc_props=bc_props)
    #
    # expose_data.unpersist()
    #
    # # entity orc
    # col_req = item_positive_sample["request_id"]
    # col_mid = item_positive_sample["mid"]
    # col_uid = item_positive_sample["user_id"]
    # col_iid = item_positive_sample["item_id"]
    # col_niid = item_positive_sample["neg_item_id"]
    # col_qry = item_positive_sample["search_query"]
    # col_global_neg_item = item_positive_sample["global_neg_item"]
    # col_global_neg_item_2 = item_positive_sample["global_neg_item_2"]
    #
    # col_label = F.create_map(
    #     list(
    #         chain(*((F.lit(name), F.col(name).cast(FloatType())) for name in df_res.columns if "is_" in name))
    #     )
    # ).alias("label")
    #
    # col_logid = join_logid(col_req, col_mid, col_qry, col_iid, col_niid).alias("logid")
    # col_ent_lst = gen_entity_list(col_req, col_uid, col_qry, col_iid, col_niid, col_global_neg_item, col_global_neg_item_2).alias('entities')
    # col_extra = gen_dummy_extra().alias("extra")
    #
    # df_res = df_res.select(col_logid, col_ent_lst, col_label, col_extra)
    # # v20231001.0 的版本使用了心的imp表
    # save_path = "hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/recall_train_samples_v20231001_1_global/{dt}/".format(dt=dt)
    # df_res.repartition(500).write.format("orc").mode("overwrite").save(save_path)
    try:
        sc.stop()
    except:
        pass
