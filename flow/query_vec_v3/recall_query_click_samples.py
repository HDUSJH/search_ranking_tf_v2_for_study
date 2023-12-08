import os
import sys
from itertools import chain

from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, create_map, col, lit, expr
import pyspark.sql.functions as F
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
def gen_logid(*args):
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


def drop_and_create_table(data, table_name, sc: SparkSession):
    sc.sql(f'drop table if exists {table_name}')
    data.write.mode("overwrite").format('ORC').saveAsTable(table_name)

def save_sample(sample, flag):
    print(f"Start save samples of {flag}")
    # sample = sample.filter(expr(f"pv_type == '{flag}'"))
    sample = sample.filter(sample.pv_type == flag)
    print(f'After {flag} filtering, the count of sample if {sample.count()}')
    request_id = sample['request_id']
    uid = sample['user_id']
    item_id = sample['item_id']
    query = sample['search_query']
    col_label = F.create_map(list(chain(*((F.lit(name), F.col(name).cast(FloatType())) for name in sample.columns if "is_" in name)))).alias("label")
    col_extra = create_map().cast(MapType(StringType(), StringType())).alias("extra")
    col_log_id = gen_logid(request_id, item_id, query, uid).alias("logid")
    col_entities = gen_entity_list(request_id, uid, query).alias('entities')
    sample = sample.select(col_log_id, col_entities, col_label, col_extra)
    path = 'hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/query_samples_20231122_click_{flag}/{dt}'.format(flag=flag, dt=dt)
    sample.repartition(1024).write.format("orc").mode("overwrite").save(path)
    print(f'save as table of temp_vip_searecap_sea.query_samples_20231122_{flag}_{dt}')
    drop_and_create_table(data=sample, table_name=f"temp_vip_searecap_sea.query_samples_20231122_click_{flag}_{dt}", sc=sc)



if __name__ == "__main__":
    os.environ['HADOOP_USER_NAME'] = 'apps'
    sc = SparkSession.builder.appName("RecallQuery").enableHiveSupport().getOrCreate()

    DROP_LOW_FREQ_QRY = 3
    dt = sys.argv[2]
    get_sql = """
        select 
            request_id, a.search_query, item_id, user_id, is_addcart, is_order , nvl(pv_type, 'long_tail') as pv_type
        from
        (
            select
                request_id,
                user_mid as mid, 
                user_id, 
                goods_id  as item_id, 
                search_query, 
                nvl(is_clk, 0.0) as is_clk,
                nvl(is_spu_addcart, 0.0) as is_addcart, 
                nvl(is_spu_order, 0.0) as is_order
            from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
            where dt = '{dt}'
                and is_clk = 1
                and imp_shuffle_flag in (1,2)
                and user_id is not null and user_id > 0
                and search_query is not null and search_query <> ''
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
                    when pv_heat_type = '高频' then 'high_freq'
                    when pv_heat_type = '中频' then 'med_freq'
                    when pv_heat_type = '低频' then 'low_freq'
                    else 'long_tail' end as pv_type
            from
            (
                select 
                    query, 
                    max(pv_heat_type) as pv_heat_type 
                from hive_temp_bad.user_imp_purchase_efficiency_query
                where dt = '{dt}'
                group by query
            )as tb_base
        )as tb_info on a.search_query = tb_info.query
        """.format(dt=dt, k=DROP_LOW_FREQ_QRY)
    print(get_sql)
    impression_df_raw = sc.sql(get_sql)
    print(f'Before filtering, the count of data is {impression_df_raw.count()}')
    save_sample(impression_df_raw, 'high_freq')
    save_sample(impression_df_raw, 'med_freq')
    save_sample(impression_df_raw, 'low_freq')
    save_sample(impression_df_raw, 'long_tail')
    sc.stop()
