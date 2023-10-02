import os
import sys
from itertools import chain

from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, create_map, col, lit
from pyspark.sql.types import StringType, FloatType, IntegerType, MapType, StructField, StructType, ArrayType, BinaryType


class Const(object):
    HADOOP_USER_NAME = "hdfs"
    APP_NAME = "SearchRecallImpression"


schema = ArrayType(StructType([
    StructField("id", StringType(), True),
    StructField("type_id", IntegerType(), True),
    StructField("value", BinaryType(), True)
]))


####优化迭代udf函数
@udf(StringType())
def test(*args):
    res = ''
    for x in args:
        res += str(x) + '_'

    res = res.strip('_')
    return res


@udf(schema)
def gen_entity_list(req, uid, qry):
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

    return x


if __name__ == "__main__":
    os.environ['HADOOP_USER_NAME'] = 'apps'
    sc = SparkSession.builder \
        .config('spark.default.parallelism', 800) \
        .config('spark.sql.shuffle.partitions', 800) \
        .appName("SearchRerankTop100Samples").enableHiveSupport().getOrCreate()

    HIVE_TAB_IMP = "vipreco.ads_log_impression_search_ranking_req_cd_df"
    DROP_LOW_FREQ_QRY = 3
    dt = sys.argv[2]
    get_sql = """
        select request_id, a.search_query, item_id, user_id, is_clk, is_addcart, is_order from
        (
            select
                request_id,
                user_mid as mid, 
                user_id, 
                goods_id  as item_id, 
                search_query, 
                is_clk, 
                is_spu_addcart as is_addcart, 
                is_spu_order as is_order
            from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
            where dt = '{dt}'
                and is_clk = 1
                and imp_shuffle_flag in (1,2)
                and user_id is not null and user_id > 0
                and search_query is not null and search_query <> ''
                and request_id is not null
            group by request_id, user_mid, user_id , goods_id, search_query, is_clk, is_spu_addcart , is_spu_order
        ) a
        join
        (
            select 
                search_query
            from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
            where dt = '{dt}'
                and imp_shuffle_flag in (1,2)
                and user_id is not null and user_id > 0
                and search_query is not null and search_query <> ''
                and request_id is not null
            group by search_query
            having count(*) > {k}
        ) b on a.search_query = b.search_query
        """.format(dt=dt, k=DROP_LOW_FREQ_QRY)

    impression_df = sc.sql(get_sql)
    impression_df = (((impression_df.withColumn("is_clk", impression_df["is_clk"].cast(FloatType()))
                       .withColumn("is_addcart", impression_df["is_addcart"].cast(FloatType()))))
                     .withColumn("is_order", impression_df["is_order"].cast(FloatType())))

    label = create_map(list(chain(*((lit(name), col(name)) for name in impression_df.columns if name in ["is_clk", "is_addcart", "is_order", "id"])))).alias("label")

    extend = create_map().cast(MapType(StringType(), StringType())).alias("extra")
    impression_df = impression_df.select(
        test('request_id', 'item_id', 'search_query', 'user_id').alias('logid'),
        gen_entity_list('request_id', 'user_id', 'search_query').alias('entities'), label, extend)

    impression_df = impression_df.sample(False, 0.1, seed=42)
    impression_df.createOrReplaceTempView("recall_tmp")
    query_tower_samples = 'hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/recall_query_samples_v20231001.1/{dt}'.format(dt=dt)
    impression_df.repartition(888).write.format("orc").mode("overwrite").save(query_tower_samples)
    sc.stop()
