from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, MapType, StructField, StructType, ArrayType, BinaryType, ByteType, LongType
import pyspark.sql.functions as F

import warnings

warnings.filterwarnings('ignore')
import math, sys, time, os, random, subprocess, datetime, json, re
from pyspark.sql.functions import udf, create_map, col, lit

os.environ['HADOOP_USER_NAME'] = 'hdfs'

HIVE_TAB_IMP = "vipreco.ads_log_impression_search_ranking_req_cd_df"

DROP_LOW_FREQ_QRY = 3

schema_ent = ArrayType(
    StructType([
        StructField("id", StringType(), True),
        StructField("type_id", IntegerType(), True),
        StructField("value", BinaryType(), True)
    ])
)


@F.udf(StringType())
def join_logid(req, mid, qry, item):
    req = str(req) if req is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(qry) if qry is not None else "0"
    item = str(item) if item is not None else "0"
    return "_".join([req, mid, qry, item])


@F.udf(schema_ent)
def gen_entity_list_1(req, mid, uid, qry, item, neg_item):
    x = []
    try:
        if req is not None and req != "":
            x.append((req, 3, None))  # QP
            x.append((req, 4, None))  # Context
            x.append((req, 5, None))  # UserRT
    except:
        pass
    try:
        if uid is not None and uid >= 0:
            x.append((uid, 1, None))  # User
    except:
        pass
    try:
        if qry is not None and qry != "":
            x.append((qry, 7, None))  # QueryFeedback
            x.append((qry, 8, None))  # QueryExtra
    except:
        pass

    try:
        if item is not None and item > 0 and str(item) != "":
            x.append((item, 2, None))  # Item (Pos)
            x.append((item, 9, None))  # ItemExtra (Pos)
            x.append((item, 6, None))  # itemRT pos    商品货池表 没有hour itemid唯一的 不需要用Itemi+hm
    except:
        pass
    try:
        if neg_item is not None and neg_item > 0 and str(neg_item) != "":
            x.append((neg_item, 10, None))  # Item (Neg)
            x.append((neg_item, 11, None))  # ItemExtra (Neg)
            x.append((item, 12, None))  # itemRT neg
    except:
        pass

    return x


@F.udf(schema_ent)
def gen_entity_list(req, uid, qry, item, neg_item):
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

    return x


########################################################################
if __name__ == '__main__':

    dt = sys.argv[2]
    sc = SparkSession.builder \
        .config('spark.default.parallelism', 800) \
        .config('spark.sql.shuffle.partitions', 800) \
        .appName("ItemTowerSamples").enableHiveSupport().getOrCreate()

    # step_1
    sql_1 = \
        """
        select 
            a.request_id,
            a.mid,
            a.user_id,
            a.item_id,
            a.search_query,
            '1' neg_item_id,
            map(
                'is_clk', cast(a.is_clk as float),
                'is_like', cast(a.is_like as float),
                'is_addcart', cast(a.is_addcart as float),
                'is_order', cast(a.is_order as float)
            ) as label,
            map('dummy', 1) as extra
        from 
        (
            select 
                '1' as request_id, 
                spu_id, 
                '1' as search_query, 
                '1' as user_id,
                item_id,
                '1' as is_clk,
                '1' as is_like, 
                '1' as is_addcart,
                '1' as is_order, 
                '1' as mid from
            (
                 select  
                    goods_id as item_id,  
                    spu_id 
                from vipreco.ads_item_entity 
                where dt={dt}
            )t     
        )a
        """.format(
            dt=dt
        )

    df_imp = sc.sql(sql_1)

    print("####################")
    print("####################")
    print(sql_1)
    print("####################")
    print("####################")

    # step_2
    col_req = df_imp["request_id"]
    col_mid = df_imp["mid"]
    col_uid = df_imp["user_id"]
    col_iid = df_imp["item_id"]
    col_niid = df_imp["neg_item_id"]
    col_qry = df_imp["search_query"]

    col_logid = join_logid(col_req, col_mid, col_qry, col_iid).alias("logid")
    col_ent_lst = gen_entity_list(col_req, col_uid, col_qry, col_iid, col_niid).alias('entities')
    # gen_entity_list(req, uid, qry, item, neg_item):

    df_res = df_imp.select(col_logid, col_ent_lst, "label", "extra")

    save_path = "hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall_samples/item_tower/recall_item_samples_for_hub/{}".format(dt)
    print(f"[DEBUG] cnt itemid imp : {df_res.count()} ")
    print(f"save path: {save_path}")
    df_res.repartition(500).write.format("orc").mode("overwrite").save(save_path)

    ########################################################################
    try:
        sc.stop()
    except:
        pass
