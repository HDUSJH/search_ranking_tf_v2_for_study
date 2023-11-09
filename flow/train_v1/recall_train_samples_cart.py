import os
import random
import sys
import warnings
from itertools import chain

import numpy as np
import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, StructField, StructType, ArrayType, BinaryType, MapType
from concurrent.futures import ThreadPoolExecutor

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


def gen_carted_data(date, spark_context, alpha=0.00001):
    print("[LOG] Start generate base expose data...")
    # (sqrt(click_pv_rate/0.00001) + 1) * 0.00001/click_pv_rate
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
                nvl(cat2_set, array(-1)) as cat2_set,
                nvl(cat3_set, array(-1)) as cat3_set,
                rand_data,
                nvl(cart_pv, 0) as cart_pv,
                cart_pv_rate,
                (sqrt(cart_pv_rate/{alpha}) + 1) * {alpha}/cart_pv_rate as sample_rate
            from vip_searecap_sea.ads_recall_cart_sample
            where dt = '{dt}' and (is_addcart = 1 or is_order = 1)
        """.format(dt=date, alpha=alpha)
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


@F.udf(schema_ent)
def gen1_entity_list(req, uid, qry, item, hard_neg_1, easy_neg_1, easy_neg_2):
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

    # easy 正样本
    if easy_neg_1 is not None and str(easy_neg_1) != '':
        x.append((easy_neg_1, 23, None))
        x.append((easy_neg_1, 24, None))
        x.append((easy_neg_1, 25, None))

    if easy_neg_2 is not None and str(easy_neg_2) != '':
        x.append((easy_neg_2, 27, None))
        x.append((easy_neg_2, 28, None))
        x.append((easy_neg_2, 29, None))

    return x


####################

def add_neg(positive_sample, neg):
    '''
     # 生成相关性的负样本。
    # 相关性负样本定义。
    # 困难负样本
    # 第1中困难负样本：1)未曝光随机；且2)且是同类目预测的；且3)不同于当前交互商品 bc_non_expose
    # 第2中困难负样本：1)曝光随机；且2)且是同类目预测的；且3)不同于当前交互商品 bc_expose_neg
    # 第3种困难负样本：1)点击随机；且2)是同类目预测的；且3)不同于当前交互商品 bc_click_neg
    # 第4种困难负样本：1)加购随机；且2)是同类目预测的；且3)不同于当前交互商品 bc_cart_neg
    # 第5种困难负样本：1)成交随机；且2)是同类目预测的；且3)不同于当前交互商品 bc_order_neg
    # 简单负样本
    # 第1种简单负样本：1)未曝光随机；且2)且是不同类目预测的；且3)不同于当前交互商品
    # 第2种简单负样本：1)曝光随机；且2)且是不同类目预测的；且3)不同于当前交互商品

    效率的负样本定义
    # 简单负样本
    # 第1种困难负样本：1)未曝光随机；且2)不同于当前交互商品
    # 第2种困难负样本：1)曝光随机；且2)不同于当前交互商品
    # 第3种困难负样本：1)点击随机；且2)不同于当前交互商品
    # 第4种困难负样本：1)加购随机；且2)不同于当前交互商品
    # 第5种困难负样本：1)成交随机；且2)不同于当前交互商品
    :param positive_sample:
    :param neg:
    :return:
    '''
    print(f'Start add_hard_neg...')
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query', 'is_clk', 'is_addcart', 'is_order', 'cat2_set', 'cat3_set',
            'rel_non_expose_neg', 'rel_expose_neg', 'rel_click_neg', 'rel_cart_neg', 'rel_order_neg',
            'rel_non_expose_easy_neg', 'rel_expose_easy_neg',
            'non_expose_neg', 'expose_neg', 'click_neg', 'cart_neg', 'order_neg']

    positive_data = positive_sample.repartition(1024).rdd.map(
        lambda x: (x.request_id, x.mid, x.user_id, x.item_id, x.search_query, x.is_clk, x.is_addcart, x.is_order, x.cat2_set, x.cat3_set,
                   add_rel_hard_neg(neg['bc_rel_non_expose_list'].value, neg['bc_neg_size'].value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg['bc_rel_expose_neg_list'].value, neg['bc_neg_size'].value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg['bc_rel_click_neg_list'].value, neg['bc_neg_size'].value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg['bc_rel_cart_neg_list'].value, neg['bc_neg_size'].value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg['bc_rel_order_neg_list'].value, neg['bc_neg_size'].value, x.item_id, x.cat2_set, x.cat3_set),

                   add_rel_easy_neg(neg['bc_rel_non_expose_list'].value, neg['bc_neg_size'].value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_easy_neg(neg['bc_rel_expose_neg_list'].value, neg['bc_neg_size'].value, x.item_id, x.cat2_set, x.cat3_set),

                   add_non_rel_neg(neg['bc_rel_non_expose_list'].value, neg['bc_neg_size'].value, x.item_id),
                   add_non_rel_neg(neg['bc_rel_expose_neg_list'].value, neg['bc_neg_size'].value, x.item_id),
                   add_non_rel_neg(neg['bc_rel_click_neg_list'].value, neg['bc_neg_size'].value, x.item_id),
                   add_non_rel_neg(neg['bc_rel_cart_neg_list'].value, neg['bc_neg_size'].value, x.item_id),
                   add_non_rel_neg(neg['bc_rel_order_neg_list'].value, neg['bc_neg_size'].value, x.item_id)
                   )
    ).map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], x[11], x[12], x[13], x[14], x[15], x[16], x[17], x[18], x[19], x[20], x[21])
    ).toDF(cols)
    return positive_data


def add_rel_hard_neg(sampled_neg_list, sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    try_time = 0
    # (x.goods_id, x.cat2_id, x.cat3_id)
    while True:
        try_time += 1
        temp_info = sampled_neg_list[random.randint(0, sample_size - 1)]
        temp_id = int(temp_info['goods_id'])
        temp_cat2 = int(temp_info['cat2_id'])
        temp_cat3 = int(temp_info['cat3_id'])
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= MAX_TRY or temp_cat3 is None or temp_cat2 is None:
            mini_try = 0
            while True:
                mini_try += 1
                mini_item = int(sampled_neg_list[random.randint(0, sample_size - 1)]['goods_id'])
                if mini_item != target_item:
                    return mini_item
                elif mini_try >= ITEM_TRY:
                    return mini_item

        if temp_cat2 in cat2_set and temp_cat3 in cat3_set and temp_id != target_item:
            return temp_id


def add_rel_easy_neg(sampled_neg_list, sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    try_time = 0
    while True:
        try_time += 1
        temp_info = sampled_neg_list[random.randint(0, sample_size - 1)]
        temp_id = int(temp_info['goods_id'])
        temp_cat2 = int(temp_info['cat2_id'])
        temp_cat3 = int(temp_info['cat3_id'])
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= MAX_TRY or temp_cat3 is None or temp_cat2 is None:
            mini_try = 0
            while True:
                mini_try += 1
                mini_item = int(sampled_neg_list[random.randint(0, sample_size - 1)]['goods_id'])
                if mini_item != target_item:
                    return mini_item
                elif mini_try >= ITEM_TRY:
                    return mini_item
        if temp_cat2 not in cat2_set and temp_cat3 not in cat3_set and temp_id != target_item:
            return temp_id


def add_non_rel_neg(sampled_neg_list, sample_size: int, target_item: int):
    try_time = 0
    while True:
        try_time += 1
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= MAX_TRY:
            return int(sampled_neg_list[random.randint(0, sample_size - 1)]['goods_id'])
        temp_info = sampled_neg_list[random.randint(0, sample_size - 1)]
        temp_id = int(temp_info['goods_id'])
        if temp_id != target_item:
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

    # rel(relevance) 相关性-未曝光曝光
    non_expose_data = relevance_data.filter(relevance_data.expose_rate == 0).rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id})
    ).collect()
    bc_neg_size = sc.sparkContext.broadcast(positive_count)
    # rel(relevance) 相关性-无曝光
    print(f'the length of rel non_expose_data : {len(non_expose_data)}')
    print(f'the content of non_expose_data is {non_expose_data[:10]}')
    print(f'the type of non_expose_data is {type(non_expose_data)}')
    non_expose_data = np.random.choice(a=non_expose_data, size=positive_count)
    bc_rel_non_expose_list = sc.sparkContext.broadcast(non_expose_data)

    # rel(relevance) 相关性-曝光
    rel_expose_data = relevance_data.filter(relevance_data.expose_rate > 0).rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.expose_rate})
    ).collect()
    print(f'the length of rel expose data : {len(rel_expose_data)}')
    bc_rel_expose_neg_list = bc_sampled_list(datas=rel_expose_data, sample_count=positive_count)

    # rel(relevance) 相关性-点击
    rel_click_data = relevance_data.filter(relevance_data.click_rate > 0).rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.click_rate})
    ).collect()
    print(f'the length of rel_click_data : {len(rel_click_data)}')
    bc_rel_click_neg_list = bc_sampled_list(datas=rel_click_data, sample_count=positive_count)

    # rel(relevance) 相关性-加购
    rel_cart_data = relevance_data.filter(relevance_data.cart_rate > 0).rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.cart_rate})
    ).collect()
    print(f'the length of rel_cart_data : {len(rel_cart_data)}')
    bc_rel_cart_neg_list = bc_sampled_list(datas=rel_cart_data, sample_count=positive_count)

    # rel(relevance) 相关性-成交
    rel_order_data = relevance_data.filter(relevance_data.order_rate > 0).rdd.map(
        lambda x: ({'goods_id': x.goods_id, 'cat2_id': x.cat2_id, 'cat3_id': x.cat3_id, 'rate': x.order_rate})
    ).collect()
    print(f'the length of rel_order_data : {len(rel_order_data)}')
    bc_rel_order_neg_list = bc_sampled_list(datas=rel_order_data, sample_count=positive_count)

    return {
        'bc_neg_size': bc_neg_size,
        'bc_rel_non_expose_list': bc_rel_non_expose_list,
        'bc_rel_expose_neg_list': bc_rel_expose_neg_list,
        'bc_rel_click_neg_list': bc_rel_click_neg_list,
        'bc_rel_cart_neg_list': bc_rel_cart_neg_list,
        'bc_rel_order_neg_list': bc_rel_order_neg_list
    }


@F.udf(StringType())
def gen_logid(request, mid, query, item):
    req = str(request) if request is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(query) if query is not None else "0"
    item = str(item) if item is not None else "0"
    return "_".join([req, mid, qry, item])


@F.udf(schema_ent)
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

    if rel_non_expose_neg is not None and str(rel_non_expose_neg) != '':
        ans.append((rel_non_expose_neg, 11, None))

    if rel_expose_neg is not None and str(rel_expose_neg) != '':
        ans.append((rel_expose_neg, 12, None))

    if rel_click_neg is not None and str(rel_click_neg) != '':
        ans.append((rel_click_neg, 13, None))

    if rel_cart_neg is not None and str(rel_cart_neg) != '':
        ans.append((rel_cart_neg, 14, None))

    if rel_order_neg is not None and str(rel_order_neg) != '':
        ans.append((rel_order_neg, 15, None))

    if rel_non_expose_easy_neg is not None and str(rel_non_expose_easy_neg) != '':
        ans.append((rel_non_expose_easy_neg, 16, None))

    if rel_expose_easy_neg is not None and str(rel_expose_easy_neg) != '':
        ans.append((rel_expose_easy_neg, 17, None))

    if non_expose_neg is not None and str(non_expose_neg) != '':
        ans.append((non_expose_neg, 18, None))

    if expose_neg is not None and str(expose_neg) != '':
        ans.append((expose_neg, 19, None))

    if click_neg is not None and str(click_neg) != '':
        ans.append((click_neg, 20, None))

    if cart_neg is not None and str(cart_neg) != '':
        ans.append((cart_neg, 21, None))

    if order_neg is not None and str(order_neg) != '':
        ans.append((order_neg, 22, None))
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
    cart_data = gen_carted_data(date=dt, spark_context=sc, alpha=alpha)
    cart_data.cache()
    print(f'Before filtered, the click_data count is {cart_data.count()}')

    # 进行概率采样，来打压头部热门商品
    positive_sample = cart_data.repartition(1024).filter(cart_data.rand_data < cart_data.sample_rate)
    positive_sample_count = positive_sample.count()
    print(f'After filtered, the click_data count is {positive_sample_count}')

    negative = gen_relevance_neg_info(dt=dt, positive_count=positive_sample_count, sc=sc)
    sample_with_hard_neg = add_neg(positive_sample=positive_sample, neg=negative)
    sample_with_hard_neg.createOrReplaceTempView("sample_with_hard_neg_view")
    drop_and_create_table(data=sample_with_hard_neg, table_name=f"temp_vip_searecap_sea.leo_check_cart_sample_with_hard_neg_{dt}", sc=sc)

    # 开始生成orc的逻辑
    '''
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query', 'is_clk', 'is_addcart', 'is_order', 'cat2_set', 'cat3_set',
            'rel_non_expose_neg', 'rel_expose_neg', 'rel_click_neg', 'rel_cart_neg', 'rel_order_neg',
            'rel_non_expose_easy_neg', 'rel_expose_easy_neg',
            'non_expose_neg', 'expose_neg', 'click_neg', 'cart_neg', 'order_neg']
    '''
    request_id = sample_with_hard_neg['request_id']
    mid = sample_with_hard_neg['mid']
    uid = sample_with_hard_neg['user_id']
    query = sample_with_hard_neg['search_query']
    item_id = sample_with_hard_neg['item_id']

    rel_non_expose_neg = sample_with_hard_neg['rel_non_expose_neg']
    rel_expose_neg = sample_with_hard_neg['rel_expose_neg']
    rel_click_neg = sample_with_hard_neg['rel_click_neg']
    rel_cart_neg = sample_with_hard_neg['rel_cart_neg']
    rel_order_neg = sample_with_hard_neg['rel_order_neg']
    rel_non_expose_easy_neg = sample_with_hard_neg['rel_non_expose_easy_neg']
    rel_expose_easy_neg = sample_with_hard_neg['rel_expose_easy_neg']
    non_expose_neg = sample_with_hard_neg['non_expose_neg']
    expose_neg = sample_with_hard_neg['expose_neg']
    click_neg = sample_with_hard_neg['click_neg']
    cart_neg = sample_with_hard_neg['cart_neg']
    order_neg = sample_with_hard_neg['order_neg']

    col_log_id = gen_logid(request_id, mid, query, item_id).alias("logid")
    '''
    req, uid, qry, item, rel_non_expose_neg, rel_expose_neg, rel_click_neg,
               rel_cart_neg, rel_order_neg, rel_non_expose_easy_neg, rel_expose_easy_neg,
               non_expose_neg, expose_neg, click_neg, cart_neg, order_neg
    '''
    col_entities = gen_entity(request_id, uid, query, item_id, rel_non_expose_neg, rel_expose_neg, rel_click_neg,
                              rel_cart_neg, rel_order_neg, rel_non_expose_easy_neg, rel_expose_easy_neg,
                              non_expose_neg, expose_neg, click_neg, cart_neg, order_neg).alias('entities')
    col_label = F.create_map(list(chain(*((F.lit(name), F.col(name).cast(FloatType())) for name in sample_with_hard_neg.columns if "is_" in name)))).alias("label")
    col_extra = gen_dummy_extra().alias("extra")

    final = sample_with_hard_neg.select(col_log_id, col_entities, col_label, col_extra).alias("logid")
    save_path = "hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/recall/samples/recall_train_cart_samples_v20231030_heat/{dt}/".format(dt=dt)
    final.write.format("orc").mode("overwrite").save(save_path)
    drop_and_create_table(data=final, table_name=f"temp_vip_searecap_sea.leo_check_entity_cart_sample_{dt}", sc=sc)
