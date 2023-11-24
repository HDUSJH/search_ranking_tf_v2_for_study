import os
import sys
from itertools import chain

from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, create_map, col, lit, expr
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
    sc = SparkSession.builder.appName("RecallQuery").enableHiveSupport().getOrCreate()

    DROP_LOW_FREQ_QRY = 3
    dt = sys.argv[2]
    get_sql = """
        select 
            request_id, a.search_query, item_id, user_id, is_addcart, is_order , nvl(is_heat_weight, 3) as is_heat_weight
        from
        (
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
                and (is_addcart > 0 or is_order > 0)
                and imp_shuffle_flag in (1,2)
                and user_id is not null and user_id > 0
                and search_query is not null and search_query <> ''
                and request_id is not null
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
        left join
        (
            select 
                query,
                case
                    when pv_heat_type = '高频' then 6
                    when pv_heat_type = '中频' then 5
                    when pv_heat_type = '低频' then 4
                    else 3 end as is_heat_weight
            from
            (
                select 
                    query, 
                    max(pv_heat_type) as pv_heat_type 
                from hive_temp_bad.user_imp_purchase_efficiency_query
                where dt = '{dt}'
                group by query
            )as tb_base
        )as tb_info on a.search_query = tb_info.is_heat_weight
        """.format(dt=dt, k=DROP_LOW_FREQ_QRY)

    impression_df_raw = sc.sql(get_sql)

    sample_high_freq = impression_df_raw.rdd.filter(expr('is_heat_weight == 6'))
    col_label = F.create_map(list(chain(*((F.lit(name), F.col(name).cast(FloatType())) for name in sample_high_freq.columns if "is_" in name)))).alias("label")

    sample_med_freq = impression_df_raw.rdd.filter(expr('is_heat_weight == 5'))
    sample_low_freq = impression_df_raw.rdd.filter(expr('is_heat_weight == 4'))
    sample_long_tail = impression_df_raw.rdd.filter(expr('is_heat_weight == 3'))


    impression_df = (((impression_df_raw.withColumn("is_addcart", impression_df_raw["is_addcart"].cast(FloatType()))))
                     .withColumn("is_order", impression_df_raw["is_order"].cast(FloatType())))

    label = create_map(list(chain(*((lit(name), col(name)) for name in impression_df.columns if name in ["is_addcart", "is_order", "id"])))).alias("label")

    extend = create_map().cast(MapType(StringType(), StringType())).alias("extra")
    impression_df = impression_df.select(
        test('request_id', 'item_id', 'search_query', 'user_id').alias('logid'),
        gen_entity_list('request_id', 'user_id', 'search_query').alias('entities'), label, extend)

    query_tower_samples = 'hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/recall_query_samples_v20231009_with_order/{dt}'.format(dt=dt)
    impression_df.repartition(1500).write.format("orc").mode("overwrite").save(query_tower_samples)
    sc.stop()
