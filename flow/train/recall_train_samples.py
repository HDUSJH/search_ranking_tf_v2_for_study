import os
import random
import sys
import warnings
from itertools import chain

import numpy as np
import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, StructField, StructType, ArrayType, BinaryType

warnings.filterwarnings('ignore')

schema_ent = ArrayType(
    StructType([
        StructField("id", StringType(), True),
        StructField("type_id", IntegerType(), True),
        StructField("value", BinaryType(), True)
    ])
)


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
                (sqrt(click_pv_rate/0.000009) + 1) * 0.000009/click_pv_rate as sample_rate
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
        where tb_base.rand_data <= tb_info.sample_rate
        """.format(dt=date, base_data_view=base_data_view)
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

    positive_count = gen_positive_count(expose_sample_view=expose_sample_view, sc=sc)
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
                ans.add(int(_sampled_list[random.randint(0, _sampled_size)]))
            return list(ans)

        sampled_item = int(_sampled_list[random.randint(0, _sampled_size)])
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
    positive_data = positive_data.repartition(2000).rdd.map(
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
            hard_neg_2,
            hard_neg_3
        from {base_data_view}
    """.format(base_data_view=base_data_view)
    base_data = spark_context.sql(base_data_sql)
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query',
            'is_clk', 'is_like', 'is_addcart', 'is_order',
            'hard_neg_1', 'hard_neg_2', 'hard_neg_3', 'easy_neg_1', 'easy_neg_2', 'easy_neg_3']
    base_data = base_data.repartition(6000).rdd.map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], x[11], add_neg_sample(neg_list, neg_size, x.item_id))
    ).map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], x[11], x[12][0], x[12][1], x[12][2])
    ).toDF(cols)
    return base_data


@F.udf(StringType())
def gen_logid(req, mid, qry, item, neg_item):
    req = str(req) if req is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(qry) if qry is not None else "0"
    item = str(item) if item is not None else "0"
    neg_item = str(neg_item) if neg_item is not None else "0"
    return "_".join([req, mid, qry, item, neg_item])


@F.udf(schema_ent)
def gen_entity_list(req, uid, qry, item, hard_neg_1, hard_neg_2, hard_neg_3, easy_neg_1, easy_neg_2, easy_neg_3):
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

    # Hard 负样本
    if hard_neg_1 is not None and str(hard_neg_1) != '':
        x.append((hard_neg_1, 11, None))
        x.append((hard_neg_1, 12, None))
        x.append((hard_neg_1, 13, None))

    if hard_neg_2 is not None and str(hard_neg_2) != '':
        x.append((hard_neg_2, 15, None))
        x.append((hard_neg_2, 16, None))
        x.append((hard_neg_2, 17, None))

    if hard_neg_3 is not None and str(hard_neg_3) != '':
        x.append((hard_neg_3, 19, None))
        x.append((hard_neg_3, 20, None))
        x.append((hard_neg_3, 21, None))

    # easy 正样本

    if easy_neg_1 is not None and str(easy_neg_1) != '':
        x.append((easy_neg_1, 23, None))
        x.append((easy_neg_1, 24, None))
        x.append((easy_neg_1, 25, None))

    if easy_neg_2 is not None and str(easy_neg_2) != '':
        x.append((easy_neg_2, 27, None))
        x.append((easy_neg_2, 28, None))
        x.append((easy_neg_2, 29, None))

    if easy_neg_3 is not None and str(easy_neg_3) != '':
        x.append((easy_neg_3, 31, None))
        x.append((easy_neg_3, 32, None))
        x.append((easy_neg_3, 33, None))

    return x


if __name__ == '__main__':

    os.environ['HADOOP_USER_NAME'] = 'hdfs'
    sc = SparkSession.builder.appName("Search-Recall-UQI-Heat-Beat").enableHiveSupport().getOrCreate()

    dt = sys.argv[2]  # 外部传入的日期参数

    # expose_data = gen_expose_data(date=dt, spark_context=sc)  # 产出基本的数据集合
    # expose_data.createOrReplaceTempView("expose_data_view")
    #
    # # 生成正样本
    # positive_sample = gen_sampled_positive_sample(date=dt, spark_context=sc, base_data_view='expose_data_view')
    # positive_sample.createOrReplaceTempView("positive_sample_view")
    # positive_sample.repartition(2000).write.mode("overwrite").format('ORC').saveAsTable("temp_vip_searecap_sea.leo_check_positive_sample")
    #
    # # 开始生成有热门打压的hard负样本，并拼接 hard negative的拼接
    # hard_neg_list, hard_neg_size = gen_hard_neg(expose_sample_view='expose_data_view', spark_context=sc)
    # sample_with_hard_neg = add_hard_neg(positive_sample_view='positive_sample_view', neg_list=hard_neg_list, neg_size=hard_neg_size, sc=sc)
    # sample_with_hard_neg.createOrReplaceTempView("sample_with_hard_neg_view")
    # sample_with_hard_neg.repartition(2000).write.mode("overwrite").format('ORC').saveAsTable("temp_vip_searecap_sea.leo_check_sample_with_hard_neg")

    sql = """
        select *
        from temp_vip_searecap_sea.leo_check_sample_with_hard_neg
    """
    df = sc.sql(sql)
    df.createOrReplaceTempView("sample_with_hard_neg_view")
    # 开始生成热门打压的负样本，并进行全局负样本拼接
    easy_neg_list, easy_neg_size = gen_easy_neg(date=dt, spark_context=sc)
    sample = add_easy_neg(base_data_view='sample_with_hard_neg_view', neg_list=easy_neg_list, neg_size=easy_neg_size, spark_context=sc)
    sample.repartition(3000).write.mode("overwrite").format('ORC').saveAsTable("temp_vip_searecap_sea.leo_check_sample")

    # 开始生成ORC
    col_req = sample["request_id"]
    col_mid = sample["mid"]
    col_uid = sample["user_id"]
    col_iid = sample["item_id"]
    col_qry = sample["search_query"]
    col_hniid_1 = sample["hard_neg_1"]
    col_hniid_2 = sample['hard_neg_2']
    col_hniid_3 = sample['hard_neg_3']
    col_eniid_1 = sample["easy_neg_1"]
    col_eniid_2 = sample["easy_neg_2"]
    col_eniid_3 = sample["easy_neg_3"]

    col_logid = gen_logid(col_req, col_mid, col_qry, col_iid, col_hniid_1).alias("logid")
    col_ent_lst = gen_entity_list(col_req, col_uid, col_qry,
                                  col_iid, col_hniid_1, col_hniid_2, col_hniid_3,
                                  col_eniid_1, col_eniid_2, col_eniid_3).alias('entities')
    col_label = F.create_map(list(chain(*((F.lit(name), F.col(name).cast(FloatType())) for name in sample.columns if "is_" in name)))).alias("label")
    sample = sample.select(col_logid, col_ent_lst, col_label)
    # v20231001.0 的版本使用了心的imp表
    save_path = "hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/recall_train_samples_v20231030_heat/{dt}/".format(dt=dt)
    sample.repartition(3000).write.format("orc").mode("overwrite").save(save_path)
    try:
        sc.stop()
    except:
        pass
