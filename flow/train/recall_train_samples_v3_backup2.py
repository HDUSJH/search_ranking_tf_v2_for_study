import os
import random
import sys
import warnings

import numpy as np
import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, IntegerType, StructField, StructType, ArrayType, BinaryType, MapType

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
                mid, 
                user_id, 
                item_id, 
                search_query, 
                is_clk, 
                is_addcart, 
                is_order,
                cat2_set,
                cat3_set,
                rand_data,
                click_pv,
                click_pv_rate,
                sample_rate
            from vip_searecap_sea.ads_recall_base_sample
            where dt = '{dt}'
        """.format(dt=date)
    print(f"[LOG] The sql is {expose_data}")
    return spark_context.sql(expose_data)


@F.udf(StringType())
def gen1_logid(req, mid, qry, item, neg_item):
    req = str(req) if req is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(qry) if qry is not None else "0"
    item = str(item) if item is not None else "0"
    neg_item = str(neg_item) if neg_item is not None else "0"
    return "_".join([req, mid, qry, item, neg_item])


####################

def add_neg(positive_sample, neg_size, neg):
    '''
        # 生成相关性的负样本。
        # 相关性负样本定义。
        # 困难负样本
        # 第1中困难负样本：1)全局随机；且2)且是同类目预测的；且3)不同于当前交互商品 bc_non_expose
        # 第2中困难负样本：1)曝光随机；且2)且是同类目预测的；且3)不同于当前交互商品 bc_expose_neg
        # 第3种困难负样本：1)点击随机；且2)是同类目预测的；且3)不同于当前交互商品 bc_click_neg
        # 第4种困难负样本：1)加购随机；且2)是同类目预测的；且3)不同于当前交互商品 bc_cart_neg
        # 第5种困难负样本：1)成交随机；且2)是同类目预测的；且3)不同于当前交互商品 bc_order_neg
        # 简单负样本
        # 第1种困难负样本：1)未曝光随机；且2)且是不同类目预测的；且3)不同于当前交互商品
        # 第2种困难负样本：1)已曝光随机；且2)且是不同类目预测的；且3)不同于当前交互商品

        # 简单负样本
        # 第1种困难负样本：1)全局随机；且2)且是不同类目预测的；且3)不同于当前交互商品
        # 第2种困难负样本：1)曝光随机；且2)且是不同类目预测的；且3)不同于当前交互商品
        # 第3种困难负样本：1)点击随机；且2)是不同类目预测的；且3)不同于当前交互商品
        # 第4种困难负样本：1)加购随机；且2)是不同类目预测的；且3)不同于当前交互商品
        # 第5种困难负样本：1)成交随机；且2)是不同类目预测的；且3)不同于当前交互商品

    :param positive_sample: 正样本
    :param neg: 负样本序列信息
    :return: 拼接了负样本的样本集合
    '''
    print(f'Start add_hard_neg...')
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query', 'is_clk', 'is_addcart', 'is_order', 'cat2_set', 'cat3_set',
            'rel_non_expose_neg']
    # bc_neg_size, bc_rel_non_expose_list, bc_rel_expose_neg_list, bc_rel_click_neg_list, bc_rel_cart_neg_list, bc_rel_order_neg_list
    print(f'length of aaa: {len(neg.value)}')
    print(f'neg[1].value[:10]: {neg.value[:10]}')
    print(f'neg[0].value: {neg_size.value}')
    positive_data = positive_sample.repartition(2000).rdd.map(
        lambda x: (x.request_id, x.mid, x.user_id, x.item_id, x.search_query, x.is_clk, x.is_addcart, x.is_order, x.cat2_set, x.cat3_set,
                   add_rel_hard_neg(neg.value, neg_size.value, x.item_id, x.cat2_set, x.cat3_set)
                   )
    ).map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10])
    ).toDF(cols)
    return positive_data


def add_rel_hard_neg(sampled_neg_list, sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    max_try = 100000
    try_time = 0
    # (x.goods_id, x.cat2_id, x.cat3_id)
    while True:
        try_time += 1
        temp_info = sampled_neg_list[random.randint(0, sample_size - 1)]
        temp_id = int(temp_info['goods_id'])
        temp_cat2 = int(temp_info['cat2_id'])
        temp_cat3 = int(temp_info['cat3_id'])
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= max_try or temp_cat3 is None or temp_cat2 is None:
            return int(sampled_neg_list[random.randint(0, sample_size - 1)]['goods_id'])
        if cat2_set is not None and temp_cat2 in cat2_set and cat3_set is not None and temp_cat3 in cat3_set and temp_id != target_item:
            return temp_id


def add_rel_easy_neg(sampled_neg_list, sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    max_try = 100000
    try_time = 0
    while True:
        try_time += 1
        temp_info = sampled_neg_list[random.randint(0, sample_size - 1)]
        temp_id = int(temp_info['goods_id'])
        temp_cat2 = int(temp_info['cat2_id'])
        temp_cat3 = int(temp_info['cat3_id'])
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= max_try or temp_cat3 is None or temp_cat2 is None:
            return int(sampled_neg_list[random.randint(0, sample_size - 1)]['goods_id'])
        if temp_cat2 not in cat2_set and temp_cat3 not in cat3_set and temp_id != target_item:
            return temp_id


def add_non_rel_neg(sampled_neg_list, sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    max_try = 100000
    try_time = 0
    while True:
        try_time += 1
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= max_try:
            return int(sampled_neg_list[random.randint(0, sample_size - 1)]['goods_id'])
        temp_info = sampled_neg_list[random.randint(0, sample_size - 1)]
        temp_id = int(temp_info['goods_id'])
        if int(temp_info['goods_id']) != target_item:
            return temp_id


@F.udf(MapType(StringType(), StringType()))
def gen_dummy_extra():
    return {"dummy": "1"}


def bc_sampled_list(datas, sample_count: int = None):
    prop = np.array([float(item_info['rate']) for item_info in datas])
    arr = np.array(datas)
    print(f'the datas: {datas[:5]}')
    print(f'the prop: {prop[:5]}')
    rank_list = np.random.choice(a=arr, size=sample_count, p=prop)
    sampled_list = sc.sparkContext.broadcast(rank_list)
    return sampled_list


def gen_relevance_neg_info(dt: str, positive_count: int, sc: SparkSession):
    print("Start run gen_relevance_neg_info...")
    neg_sql = """
        select 
            goods_id,
            cat2_id,
            cat3_id,
            expose_rate,
            click_rate,
            cart_rate,
            order_rate
        from vip_searecap_sea.ads_recall_sample_pv_proportion
        where dt = '{dt}'
    """.format(dt=dt)
    relevance_data = sc.sql(neg_sql)
    relevance_data.cache()
    non_expose_data = relevance_data.filter(relevance_data.expose_rate == 0).rdd.map(lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id})).collect()
    print(f'non_expose_data[:5]: {non_expose_data[:5]}')
    non_expose_data = np.random.choice(a=non_expose_data, size=positive_count)
    bc_rel_non_expose_list = sc.sparkContext.broadcast(non_expose_data)  # todo 需要申城随机序列

    bc_neg_size = sc.sparkContext.broadcast(positive_count)

    # # rel(relevance) 相关性-曝光
    # rel_expose_data = relevance_data.filter(relevance_data.expose_rate > 0).rdd.map(
    #     lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.expose_rate})
    # ).collect()
    # print(f'the length of rel expose data : {len(rel_expose_data)}')
    # print(f'the content of rel_expose_data is {rel_expose_data[:10]}')
    # print(f'the type of rel_expose_data is {type(rel_expose_data)}')
    # bc_rel_expose_neg_list = bc_sampled_list(datas=rel_expose_data, sample_count=positive_count)
    #
    # # rel(relevance) 相关性-点击
    # rel_click_data = relevance_data.filter(relevance_data.click_rate > 0).rdd.map(
    #     lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.click_rate})
    # ).collect()
    # print(f'the length of rel_click_data : {len(rel_click_data)}')
    # bc_rel_click_neg_list = bc_sampled_list(datas=rel_click_data, sample_count=positive_count)
    #
    # # rel(relevance) 相关性-加购
    # rel_cart_data = relevance_data.filter(relevance_data.cart_rate > 0).rdd.map(
    #     lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.cart_rate})
    # ).collect()
    # print(f'the length of rel_cart_data : {len(rel_cart_data)}')
    # bc_rel_cart_neg_list = bc_sampled_list(datas=rel_cart_data, sample_count=positive_count)
    #
    # # rel(relevance) 相关性-成交
    # rel_order_data = relevance_data.filter(relevance_data.order_rate > 0).rdd.map(
    #     lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.order_rate})
    # ).collect()
    # print(f'the length of rel_order_data : {len(rel_order_data)}')
    # bc_rel_order_neg_list = bc_sampled_list(datas=rel_order_data, sample_count=positive_count)

    return bc_neg_size, bc_rel_non_expose_list  # , bc_rel_expose_neg_list, bc_rel_click_neg_list, bc_rel_cart_neg_list, bc_rel_order_neg_list


def gen_logid(request, mid, query, item, item_neg):
    req = str(request) if request is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(query) if query is not None else "0"
    item = str(item) if item is not None else "0"
    neg_item = str(item_neg) if item_neg is not None else "0"
    return "_".join([req, mid, qry, item, neg_item])


def item_entity_helper(col, id_1, id_2, id_3, x):
    if col is not None and str(col) != '':
        x.append((col, id_1, None))
        x.append((col, id_2, None))
        x.append((col, id_3, None))
    return x


def gen_entity(req, uid, qry, item, rel_non_expose_neg, rel_expose_neg, rel_click_neg,
               rel_cart_neg, rel_order_neg, rel_non_expose_easy_neg, rel_expose_easy_neg,
               non_expose_neg, expose_neg, click_neg, cart_neg, order_neg):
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
    x = item_entity_helper(item, 8, 9, 10, x)
    x = item_entity_helper(rel_non_expose_neg, 11, 12, 13, x)
    x = item_entity_helper(rel_expose_neg, 14, 15, 16, x)
    x = item_entity_helper(rel_click_neg, 17, 18, 19, x)
    x = item_entity_helper(rel_cart_neg, 20, 21, 22, x)
    x = item_entity_helper(rel_order_neg, 23, 24, 25, x)
    x = item_entity_helper(rel_non_expose_easy_neg, 26, 27, 28, x)
    x = item_entity_helper(rel_expose_easy_neg, 29, 30, 31, x)
    x = item_entity_helper(non_expose_neg, 32, 33, 34, x)
    x = item_entity_helper(expose_neg, 35, 36, 37, x)
    x = item_entity_helper(click_neg, 38, 39, 40, x)
    x = item_entity_helper(cart_neg, 41, 42, 43, x)
    x = item_entity_helper(order_neg, 44, 45, 46, x)

    return x


if __name__ == '__main__':
    os.environ['HADOOP_USER_NAME'] = 'hdfs'
    sc = SparkSession.builder.appName("Search-Recall-UQI-Heat-Beat").enableHiveSupport().getOrCreate()

    dt = sys.argv[2]  # 外部传入的日期参数

    expose_data = gen_expose_data(date=dt, spark_context=sc)  # 产出基本的数据集合
    print(f'expose_data count is {expose_data.count()}')

    # 生成正样本
    positive_sample = expose_data.filter(expose_data.rand_data < expose_data.sample_rate).filter(expose_data.is_clk == 1)
    positive_sample_count = positive_sample.count() * 2
    print(f'positive_sample_count is {positive_sample_count / 2.0}')

    bc_neg_size, bc_rel_non_expose_list = gen_relevance_neg_info(dt=dt, positive_count=positive_sample_count, sc=sc)
    sample_with_hard_neg = add_neg(positive_sample=positive_sample, neg_size=bc_neg_size, neg=bc_rel_non_expose_list)
    sample_with_hard_neg.createOrReplaceTempView("sample_with_hard_neg_view")
    sample_with_hard_neg.repartition(2000).write.mode("overwrite").format('ORC').saveAsTable(f"temp_vip_searecap_sea.leo_check_sample_with_hard_neg_v3_{dt}")

    """
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query', 'is_clk', 'is_addcart', 'is_order', 'cat2_set', 'cat3_set',
                'rel_non_expose_neg', 'rel_expose_neg', 'rel_click_neg', 'rel_cart_neg', 'rel_order_neg',
                'rel_non_expose_easy_neg', 'rel_expose_easy_neg',
                'non_expose_neg', 'expose_neg', 'click_neg', 'cart_neg', 'order_neg']
    """
    final = sample_with_hard_neg.rdd.map(
        lambda x:
        gen_logid(x.request_id, x.mid, x.search_query, x.item_id, x.rel_click_neg),

    )
