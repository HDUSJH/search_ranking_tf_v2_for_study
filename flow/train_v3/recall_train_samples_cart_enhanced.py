import os
import random
import sys
import warnings
from itertools import chain

import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, StructField, StructType, ArrayType, BinaryType, MapType

warnings.filterwarnings('ignore')
MAX_TRY = 10000
ITEM_TRY = 50
schema_ent = ArrayType(
    StructType([
        StructField("id", StringType(), True),
        StructField("type_id", IntegerType(), True),
        StructField("value", BinaryType(), True)
    ])
)


def gen_carted_data(date, spark_context, alpha=0.0001):
    print("[LOG] Start generate base expose data...")
    # (sqrt(click_pv_rate/0.00001) + 1) * 0.00001/click_pv_rate
    expose_data = """
            select 
                tb_base.request_id,
                tb_base.mid, 
                tb_base.user_id, 
                tb_base.item_id, 
                tb_base.search_query, 
                is_clk, 
                is_addcart, 
                is_order,
                nvl(is_heat_weight, 5) as is_heat_weight,
                cat2_set,
                cat3_set,
                rand_data,
                cart_pv,
                cart_pv_rate,
                sample_rate,
                item_set
            from
            (
                select 
                    request_id,
                    mid, 
                    user_id, 
                    item_id, 
                    search_query, 
                    is_clk, 
                    is_addcart, 
                    is_order,
                    nvl(cat2_set, array(-1)) as cat2_set,
                    nvl(cat3_set, array(-1)) as cat3_set,
                    rand_data,
                    nvl(cart_pv, 0) as cart_pv,
                    cart_pv_rate,
                    (sqrt(cart_pv_rate/{alpha}) + 1) * {alpha}/cart_pv_rate as sample_rate
                from vip_searecap_sea.ads_ads_recall_cart_sample_enhanced
                where dt = '{dt}' and (is_addcart = 1 or is_order = 1)
            )as tb_base
            left join
            (
                select 
                    search_query,
                    mid,
                    collect_set(item_id) as item_set
                from vip_searecap_sea.ads_recall_cart_sample
                where dt = '{dt}' and is_addcart = 0 and is_order = 0
                group by search_query, mid
            )as tb_info on tb_base.search_query = tb_info.search_query and tb_base.mid = tb_info.mid
            left join
            (
                select 
                    query,
                    case
                        when pv_heat_type = '高频' then 1
                        when pv_heat_type = '中频' then 2
                        when pv_heat_type = '低频' then 3
                        when pv_heat_type = '长尾' then 4
                        when pv_heat_type = '未知' then 5
                        else 5 end as is_heat_weight
                from
                (
                    select 
                        query, 
                        max(pv_heat_type) as pv_heat_type 
                    from hive_temp_bad.user_imp_purchase_efficiency_query
                    where dt = '{dt}'
                    group by query
                )as tb_base
            )as tb_query on tb_base.search_query = tb_query.query
        """.format(dt=date, alpha=alpha)
    print(f"[LOG] The sql is {expose_data}")
    return spark_context.sql(expose_data)


####################

def gen_hard_neg(item_set: set, item_id: int, candidate: list):
    if item_set is None or len(item_set) == 0:
        max_try = 1000
        count = 0
        while True:
            count += 1
            rand_item = int(random.choice(candidate)['goods_id'])
            if item_id != rand_item:
                return rand_item
            if count == max_try:
                return rand_item

    return int(random.choice(list(item_set)))


def gen_easy_neg(item_id: int, candidate: list):
    if candidate is not None and len(candidate) > 0:
        max_try = 1000
        count = 0
        while True:
            count += 1
            rand_item = int(random.choice(candidate)['goods_id'])
            if item_id != rand_item:
                return rand_item
            if count == max_try:
                return rand_item


def add_neg(positive_sample, neg):
    '''
    request_id, mid, user_id, item_id, search_query, is_clk, is_addcart, is_order, cat2_set,
    cat3_set, rand_data, cart_pv, cart_pv_rate, sample_rate, item_set
    '''
    print(f'Start add_hard_neg...')
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query', 'is_clk', 'is_addcart', 'is_order', 'is_heat_weight',
            'cat2_set', 'cat3_set', 'hard_neg', 'easy_neg_1', 'easy_neg_2', 'easy_neg_3']

    positive_data = positive_sample.repartition(1024).rdd.map(
        lambda x: (x.request_id, x.mid, x.user_id, x.item_id, x.search_query, x.is_clk, x.is_addcart, x.is_order, x.is_heat_weight, x.cat2_set, x.cat3_set,
                   gen_hard_neg(x.item_set, x.item_id, neg['bc_all_data'].value),
                   gen_easy_neg(x.item_id, neg['bc_all_data'].value),
                   gen_easy_neg(x.item_id, neg['bc_rel_non_expose_list'].value),
                   gen_easy_neg(x.item_id, neg['bc_rel_expose_list'].value)
                   )
    ).map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], x[11], x[12], x[13], x[14])
    ).toDF(cols)
    return positive_data


@F.udf(MapType(StringType(), StringType()))
def gen_dummy_extra():
    return {"dummy": "1"}


def gen_relevance_neg_info(dt: str, positive_count: int, sc: SparkSession):
    '''
    :param dt: 日期
    :param positive_count: 正样本数量
    :param sc: sparkSession
    :return: 广播变量
    '''
    print("Start run gen_relevance_neg_info...")
    neg_sql = """
        select 
            goods_id,
            nvl(cat2_id, -999) as cat2_id,
            nvl(cat3_id, -999) as cat3_id,
            nvl(expose_rate, 0) as expose_rate,
            nvl(click_rate, 0) as click_rate,
            nvl(cart_rate, 0) as cart_rate,
            nvl(order_rate, 0) as order_rate
        from vip_searecap_sea.ads_recall_sample_pv_proportion
        where dt = '{dt}' and goods_id is not null
    """.format(dt=dt)
    relevance_data = sc.sql(neg_sql)
    relevance_data.cache()

    all_data = relevance_data.rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id})
    ).collect()
    bc_all_data = sc.sparkContext.broadcast(all_data)

    # rel(relevance) 相关性-未曝光曝光
    non_expose_data = relevance_data.filter(relevance_data.expose_rate == 0).rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id})
    ).collect()
    bc_rel_non_expose_list = sc.sparkContext.broadcast(non_expose_data)

    # rel(relevance) 相关性-曝光
    rel_expose_data = relevance_data.filter(relevance_data.expose_rate > 0).rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id})
    ).collect()
    bc_rel_expose_list = sc.sparkContext.broadcast(rel_expose_data)

    return {
        'bc_all_data': bc_all_data,
        'bc_rel_non_expose_list': bc_rel_non_expose_list,
        'bc_rel_expose_list': bc_rel_expose_list
    }


@F.udf(StringType())
def gen_logid(request, mid, query, item):
    req = str(request) if request is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(query) if query is not None else "0"
    item = str(item) if item is not None else "0"
    return "_".join([req, mid, qry, item])


@F.udf(schema_ent)
def gen_entity(req, uid, qry, item, hard_neg, easy_neg_1, easy_neg_2, easy_neg_3):
    ans = []

    if req is not None and req != '':
        ans.append((req, 1, None))  # context
        ans.append((req, 5, None))  # QP
        ans.append((req, 6, None))  # userRT

    if qry is not None and qry != "":
        ans.append((qry, 3, None))  # QueryExtra
        ans.append((qry, 7, None))  # QueryFeedbackV2

    if uid is not None and int(uid) > 0:
        ans.append((uid, 4, None))  # user

    if item is not None and str(item) != '':
        ans.append((item, 10, None))
        ans.append((item, 11, None))
        ans.append((item, 12, None))

    if hard_neg is not None and str(hard_neg) != '':
        ans.append((hard_neg, 13, None))
        ans.append((hard_neg, 14, None))
        ans.append((hard_neg, 15, None))

    if easy_neg_1 is not None and str(easy_neg_1) != '':
        ans.append((easy_neg_1, 16, None))
        ans.append((easy_neg_1, 17, None))
        ans.append((easy_neg_1, 18, None))

    if easy_neg_2 is not None and str(easy_neg_2) != '':
        ans.append((easy_neg_2, 19, None))
        ans.append((easy_neg_2, 20, None))
        ans.append((easy_neg_2, 21, None))

    if easy_neg_3 is not None and str(easy_neg_3) != '':
        ans.append((easy_neg_3, 22, None))
        ans.append((easy_neg_3, 23, None))
        ans.append((easy_neg_3, 24, None))

    return ans


def drop_and_create_table(data, table_name, sc: SparkSession):
    sc.sql(f'drop table if exists {table_name}')
    data.write.mode("overwrite").format('ORC').saveAsTable(table_name)


if __name__ == '__main__':
    os.environ['HADOOP_USER_NAME'] = 'hdfs'
    sc = SparkSession.builder.appName("Search-Recall-UQI-Heat-Beat").enableHiveSupport().getOrCreate()
    dt = sys.argv[2]  # 外部传入的日期参数
    alpha = float(sys.argv[3])
    print(f'the sys is {sys}, dt is {dt}, alpha is {alpha}')
    # 产出基础的数据正样本
    positive_sample = gen_carted_data(date=dt, spark_context=sc, alpha=alpha)
    positive_sample.cache()
    print(f'Before filtered, the positive_sample count is {positive_sample.count()}')

    # 进行概率采样，来打压头部热门商品
    if alpha < 1:
        print(f"Data will be sample by rate {alpha}")
        positive_sample = positive_sample.repartition(1024).filter(positive_sample.rand_data < positive_sample.sample_rate)
    positive_sample_count = positive_sample.count()
    print(f'After filtered, the click_data count is {positive_sample_count}')

    negative = gen_relevance_neg_info(dt=dt, positive_count=positive_sample_count, sc=sc)

    sample_with_hard_neg = add_neg(positive_sample=positive_sample, neg=negative)
    sample_with_hard_neg.createOrReplaceTempView("sample_with_hard_neg_view")
    drop_and_create_table(data=sample_with_hard_neg, table_name=f"temp_vip_searecap_sea.leo_check_cart_sample_with_hard_neg_{dt}", sc=sc)

    # 开始生成orc的逻辑
    request_id = sample_with_hard_neg['request_id']
    mid = sample_with_hard_neg['mid']
    uid = sample_with_hard_neg['user_id']
    item_id = sample_with_hard_neg['item_id']
    query = sample_with_hard_neg['search_query']

    hard_neg = sample_with_hard_neg['hard_neg']
    easy_neg_1 = sample_with_hard_neg['easy_neg_1']
    easy_neg_2 = sample_with_hard_neg['easy_neg_2']
    easy_neg_3 = sample_with_hard_neg['easy_neg_3']

    col_log_id = gen_logid(request_id, mid, query, item_id).alias("logid")
    col_entities = gen_entity(request_id, uid, query, item_id, hard_neg, easy_neg_1, easy_neg_2, easy_neg_3).alias('entities')
    col_label = F.create_map(list(chain(*((F.lit(name), F.col(name).cast(FloatType())) for name in sample_with_hard_neg.columns if "is_" in name)))).alias("label")
    col_extra = gen_dummy_extra().alias("extra")

    final = sample_with_hard_neg.select(col_log_id, col_entities, col_label, col_extra).alias("logid")
    save_path = "hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/recall_train_cart_samples_v202311122_enhanced/{dt}/".format(dt=dt)
    final.write.format("orc").mode("overwrite").save(save_path)
    drop_and_create_table(data=final, table_name=f"temp_vip_searecap_sea.leo_recall_train_cart_samples_v202311122_enhanced_{dt}", sc=sc)
