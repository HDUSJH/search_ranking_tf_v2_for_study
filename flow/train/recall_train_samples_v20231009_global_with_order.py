import os
import sys
import warnings
from itertools import chain

import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, MapType, StructField, StructType, ArrayType, BinaryType
from pyspark.sql.window import Window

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
        x.append((global_neg_item_2, 18, None))
        x.append((global_neg_item_2, 19, None))
        x.append((global_neg_item_2, 20, None))

    return x


@F.udf(MapType(StringType(), StringType()))
def gen_dummy_extra():
    return {"dummy": "1"}


def get_pos_sample(df_imp, sc):
    # 1.取点击数据并过滤低频query
    df_imp.registerTempTable("tmp_tab_df_imp")
    sql_1 = \
        """
        select a.*
        from
        (
            select 
                request_id, mid, user_id, item_id, search_query, is_addcart, is_order 
            from tmp_tab_df_imp 
            where (is_addcart > 0 or is_order > 0)
                and user_id > 0 and search_query is not null and search_query <> '' and request_id is not null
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
    print("[DEBUG] get_pos_sample, cnt df_res: {}".format(df_res.count()))

    return df_res


def get_neg_sample(df_pos_sample, df_imp, sc):
    # 点击正样本, 从同mid+search_query下进行负采样 (当天用户同query所有曝光未点击商品)

    df_pos = df_pos_sample.withColumn("row_num", F.row_number().over(Window.partitionBy("mid", "search_query").orderBy(F.lit(1))))

    sql_1 = \
        """
        select
            a.mid, a.search_query, a.item_id, b.pos_cnt
        from
        (
            select mid, search_query, item_id 
            from tmp_tab_df_imp 
            where is_addcart = 0 and is_order = 0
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
            from tmp_tab_df_imp 
            where (is_addcart > 0 or is_order > 0)
        ) c on a.mid = c.mid and a.search_query = c.search_query and a.item_id = c.item_id
        where c.item_id is null
        """

    df_pos.registerTempTable("tmp_tab_df_pos")
    df_imp.registerTempTable("tmp_tab_df_imp")
    df_neg_cand = sc.sql(sql_1)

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
            a.request_id, a.mid, a.user_id, a.item_id, a.search_query, a.is_addcart, a.is_order,
            b.item_id as neg_item_id
        from
        (
            select
                request_id, mid, user_id, item_id, search_query, is_addcart, is_order, row_num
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
    print("[DEBUG] get_neg_sample, cnt df_res: {}".format(df_res.count()))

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
            where dt = '{dt}' and order_pv_30d = 0 and cart_pv_30d = 0
        )as tb_info_2 on tb_base.rank_index = tb_info_2.rank_index
        where tb_base.item_id <> global_neg_item and tb_base.item_id <> global_neg_item_2
    """.format(dt=dt)
    return sc.sql(sql_global_1)
########################################################################
if __name__ == '__main__':

    os.environ['HADOOP_USER_NAME'] = 'hdfs'
    sc = SparkSession.builder.appName("Search-Recall-UQI").enableHiveSupport().getOrCreate()

    dt = sys.argv[2]  # 外部传入的日期参数

    DROP_LOW_FREQ_QRY = 3
    sql_get_imp = \
        """
            select
                request_id,
                user_mid as mid, 
                user_id, 
                goods_id  as item_id, 
                search_query, 
                is_spu_addcart as is_addcart, 
                is_spu_order as is_order
            from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
            where dt = '{dt}'
                and imp_shuffle_flag in (1,2)
                and user_id is not null and user_id > 0
                and search_query is not null and search_query <> ''
                and request_id is not null
                and length(search_query) <= 66
        """.format(dt=dt)

    df_imp = sc.sql(sql_get_imp)
    df_imp.cache()

    df_pos_sample = get_pos_sample(df_imp, sc)
    df_res = get_neg_sample(df_pos_sample, df_imp, sc)
    df_res = get_global_neg_sample(df_res, sc, dt)

    df_imp.unpersist()

    # entity orc
    col_req = df_res["request_id"]
    col_mid = df_res["mid"]
    col_uid = df_res["user_id"]
    col_iid = df_res["item_id"]
    col_niid = df_res["neg_item_id"]
    col_qry = df_res["search_query"]
    col_global_neg_item = df_res["global_neg_item"]
    col_global_neg_item_2 = df_res["global_neg_item_2"]

    col_label = F.create_map(list(chain(*((F.lit(name), F.col(name).cast(FloatType())) for name in df_res.columns if "is_" in name)))).alias("label")

    col_logid = join_logid(col_req, col_mid, col_qry, col_iid, col_niid).alias("logid")
    col_ent_lst = gen_entity_list(col_req, col_uid, col_qry, col_iid, col_niid, col_global_neg_item, col_global_neg_item_2).alias('entities')
    col_extra = gen_dummy_extra().alias("extra")

    df_res = df_res.select(col_logid, col_ent_lst, col_label, col_extra)
    # v20231001.0 的版本使用了心的imp表
    save_path = "hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/recall_train_samples_v20231009_global_with_order/{dt}/".format(dt=dt)
    df_res.repartition(1500).write.format("orc").mode("overwrite").save(save_path)
    try:
        sc.stop()
    except:
        pass
