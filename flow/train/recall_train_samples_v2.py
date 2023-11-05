import os
import random
import sys
import warnings
from itertools import chain

import numpy as np
import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, StructField, StructType, ArrayType, BinaryType, MapType
from pyspark.broadcast import Broadcast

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
                tb_base.search_query, 
                is_clk, 
                is_addcart, 
                is_order,
                cat2_set,
                cat3_set
            from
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
                    and imp_shuffle_flag in (1,2)
                    and user_id is not null and user_id > 0
                    and search_query is not null and search_query <> ''
                    and request_id is not null
                    and length(search_query) <= 66
            )as tb_base
            left join
            (
                select 
                    search_query,
                    collect_set(cat2_id) as cat2_set,
                    collect_set(cat3_id) as cat3_set
                from 
                (
                    select
                        goods_id  as item_id, 
                        search_query
                    from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
                    where dt = '{dt}'
                        and imp_shuffle_flag in (1,2)
                        and user_id is not null and user_id > 0
                        and search_query is not null and search_query <> ''
                        and request_id is not null
                        and length(search_query) <= 66
                )as tb_base
                inner join
                (
                    select
                        goods_id,
                        cat2_id,
                        cat3_id
                    from vip_searecap.v_ads_common_item_entity
                    where dt = '{dt}'
                )as tb_info on tb_base.item_id = tb_info.goods_id
                group by search_query
            )as aaa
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
            tb_base.is_addcart, 
            tb_base.is_order,
            tb_base.cat2_set,
            tb_base.cat3_set,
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
                is_addcart, 
                is_order,
                cat2_set,
                cat3_set,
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
        where tb_base.rand_data <= tb_info.sample_rate
        """.format(dt=date, base_data_view=base_data_view)
    print(f'The sql is {sample_rate_sql}')
    return spark_context.sql(sample_rate_sql)


@F.udf(StringType())
def gen_logid(req, mid, qry, item, neg_item):
    req = str(req) if req is not None else "0"
    mid = str(mid) if mid is not None else "0"
    qry = str(qry) if qry is not None else "0"
    item = str(item) if item is not None else "0"
    neg_item = str(neg_item) if neg_item is not None else "0"
    return "_".join([req, mid, qry, item, neg_item])


@F.udf(schema_ent)
def gen_entity_list(req, uid, qry, item, hard_neg_1, easy_neg_1, easy_neg_2):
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
class Negative:
    def __init__(self, bc_neg_size: Broadcast, bc_rel_non_expose_list: Broadcast,
                 bc_rel_expose_neg_list: Broadcast, bc_rel_click_neg_list: Broadcast,
                 bc_rel_cart_neg_list: Broadcast, bc_rel_order_neg_list: Broadcast):
        self.bc_neg_size = bc_neg_size
        self.bc_rel_non_expose_list = bc_rel_non_expose_list
        self.bc_rel_expose_neg_list = bc_rel_expose_neg_list
        self.bc_rel_click_neg_list = bc_rel_click_neg_list
        self.bc_rel_cart_neg_list = bc_rel_cart_neg_list
        self.bc_rel_order_neg_list = bc_rel_order_neg_list


class ItemInfo:
    def __init__(self, goods_id, cat2, cat3, prop=0):
        self.goods_id = int(goods_id)
        self.cat2_id = int(cat2)
        self.cat3_id = int(cat3)
        self.prop = int(prop)

    def __repr__(self):
        return f"<goods_id->{self.goods_id}, cat2_id->{self.cat2_id}, cat3_id->{self.cat3_id}, prop->{self.prop}>"


def add_neg(positive_sample_view: str, neg: Negative, sc: SparkSession):
    print(f'Start add_hard_neg...')
    positive_sql = """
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
            cat3_set
        from {positive_sample_view}
    """.format(positive_sample_view=positive_sample_view)
    positive_data = sc.sql(positive_sql)
    cols = ['request_id', 'mid', 'user_id', 'item_id', 'search_query', 'is_clk', 'is_addcart', 'is_order', 'cat2_set', 'cat3_set',
            'rel_non_expose_neg', 'rel_expose_neg', 'rel_click_neg', 'rel_cart_neg', 'rel_order_neg',
            'rel_non_expose_easy_neg', 'rel_expose_easy_neg',
            'non_expose_neg', 'expose_neg', 'click_neg', 'cart_neg', 'order_neg',]
    positive_data = positive_data.repartition(2000).rdd.map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9],
                   add_rel_hard_neg(neg.bc_rel_non_expose_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg.bc_rel_expose_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg.bc_rel_click_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg.bc_rel_cart_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_hard_neg(neg.bc_rel_order_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),

                   add_rel_easy_neg(neg.bc_rel_non_expose_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_rel_easy_neg(neg.bc_rel_expose_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),

                   add_non_rel_neg(neg.bc_rel_non_expose_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_non_rel_neg(neg.bc_rel_expose_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_non_rel_neg(neg.bc_rel_click_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_non_rel_neg(neg.bc_rel_cart_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set),
                   add_non_rel_neg(neg.bc_rel_order_neg_list.value, neg.bc_neg_size.value, x.item_id, x.cat2_set, x.cat3_set)

                   )
    ).map(
        lambda x: (x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10], x[11], x[12], x[13], x[14], x[15], x[16], x[17], x[18], x[19], x[20], x[21])
    ).toDF(cols)
    return positive_data


def add_rel_hard_neg(sampled_neg_list: list[ItemInfo], sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    max_try = 100000
    try_time = 0
    while True:
        try_time += 1
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= max_try:
            return int(sampled_neg_list[random.randint(0, sample_size)].goods_id)
        temp_info = sampled_neg_list[random.randint(0, sample_size)]
        temp_id = temp_info.goods_id
        temp_cat2 = temp_info.cat2_id
        temp_cat3 = temp_info.cat3_id
        if temp_cat2 in cat2_set and temp_cat3 in cat3_set and temp_id != target_item:
            return temp_id


def add_rel_easy_neg(sampled_neg_list: list[ItemInfo], sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    max_try = 100000
    try_time = 0
    while True:
        try_time += 1
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= max_try:
            return int(sampled_neg_list[random.randint(0, sample_size)].goods_id)
        temp_info = sampled_neg_list[random.randint(0, sample_size)]
        temp_cat2 = temp_info.cat2_id
        temp_cat3 = temp_info.cat3_id
        if temp_cat2 not in cat2_set and temp_cat3 not in cat3_set:
            return temp_info.goods_id


def add_non_rel_neg(sampled_neg_list: list[ItemInfo], sample_size: int, target_item: int, cat2_set: set, cat3_set: set):
    max_try = 100000
    try_time = 0
    while True:
        try_time += 1
        # 不能陷入死循环，给出一个跳出的保护逻辑
        if try_time >= max_try:
            return int(sampled_neg_list[random.randint(0, sample_size)].goods_id)
        temp_info = sampled_neg_list[random.randint(0, sample_size)]
        if temp_info.goods_id != target_item:
            return temp_info.goods_id


@F.udf(MapType(StringType(), StringType()))
def gen_dummy_extra():
    return {"dummy": "1"}


def bc_sampled_list(datas: list[ItemInfo], sample_count: int = None):
    prop = np.array([item_info.prop for item_info in datas])
    sampled_list = sc.sparkContext.broadcast(np.random.choice(a=datas, size=sample_count, p=prop))
    return sampled_list


def gen_relevance_neg_info(dt: str, positive_count: int, sc: SparkSession):
    neg_sql = """
        select 
            goods_id,
            cat2_id,
            cat3_id,
            if(expose_pv = 0, 0, expose_pv/(sum(expose_pv) over() + 0.0)) as expose_rate,
            if(click_pv = 0, 0, click_pv/(sum(click_pv) over() + 0.0)) as click_rate,
            if(cart_pv = 0, 0, cart_pv/(sum(cart_pv) over() + 0.0)) as cart_rate,
            if(order_pv = 0, 0, order_pv/(sum(order_pv) over() + 0.0)) as order_rate
        from
        (
            select 
                tb_base.goods_id,
                tb_base.cat2_id,
                tb_base.cat3_id,
                nvl(expose_pv, 0) as expose_pv,
                nvl(click_pv, 0) as click_pv,
                nvl(cart_pv, 0) as cart_pv,
                nvl(order_pv, 0) as order_pv
            from 
            (
                select
                    goods_id,
                    cat2_id,
                    cat3_id
                from vip_searecap.v_ads_common_item_entity
                where dt = '{dt}'
            )as tb_base
            left join
            (
                select  
                    goods_id,
                    expose_pv,
                    click_pv,
                    cart_pv,
                    order_pv
                from vip_searecap_sea.ads_search_item_daily_statistic
                where dt = '{dt}'
            )as tb_info on tb_base.goods_id = tb_info.goods_id
        )as tb_base
    """.format(dt=dt)
    relevance_data = sc.sql(neg_sql)
    relevance_data.cache()
    non_expose_data = relevance_data.filter("expose_rate = 0").rdd.map(lambda x: (ItemInfo(x.goods_id, x.cat2_id, x.cat3_id))).collect()
    bc_rel_non_expose_list = sc.sparkContext.broadcast(non_expose_data)

    bc_neg_size = sc.sparkContext.broadcast(positive_count)

    # rel(relevance) 相关性-曝光
    rel_expose_data = relevance_data.filter('expose_rate > 0').rdd.map(lambda x: (ItemInfo(x.goods_id, x.cat2_id, x.cat3_id, x.expose_rate))).collect()
    bc_rel_expose_neg_list = bc_sampled_list(datas=rel_expose_data, sample_count=positive_count)

    # rel(relevance) 相关性-点击
    rel_click_data = relevance_data.filter('click_rate > 0').rdd.map(lambda x: (ItemInfo(x.goods_id, x.cat2_id, x.cat3_id, x.click_rate))).collect()
    bc_rel_click_neg_list = bc_sampled_list(datas=rel_click_data, sample_count=positive_count)

    # rel(relevance) 相关性-加购
    rel_cart_data = relevance_data.filter('cart_rate > 0').rdd.map(lambda x: (ItemInfo(x.goods_id, x.cat2_id, x.cat3_id, x.cart_rate))).collect()
    bc_rel_cart_neg_list = bc_sampled_list(datas=rel_cart_data, sample_count=positive_count)

    # rel(relevance) 相关性-成交
    rel_order_data = relevance_data.filter('order_rate > 0').rdd.map(lambda x: (ItemInfo(x.goods_id, x.cat2_id, x.cat3_id, x.order_rate))).collect()
    bc_rel_order_neg_list = bc_sampled_list(datas=rel_order_data, sample_count=positive_count)

    return Negative(bc_neg_size, bc_rel_non_expose_list, bc_rel_expose_neg_list, bc_rel_click_neg_list, bc_rel_cart_neg_list, bc_rel_order_neg_list)


if __name__ == '__main__':
    os.environ['HADOOP_USER_NAME'] = 'hdfs'
    sc = SparkSession.builder.appName("Search-Recall-UQI-Heat-Beat").enableHiveSupport().getOrCreate()

    dt = sys.argv[2]  # 外部传入的日期参数

    expose_data = gen_expose_data(date=dt, spark_context=sc)  # 产出基本的数据集合
    expose_data.createOrReplaceTempView("expose_data_view")
    expose_data.repartition(2000).write.mode("overwrite").format('ORC').saveAsTable(f"temp_vip_searecap_sea.leo_check_expose_data_v2_{dt}")

    # 生成正样本
    positive_sample = gen_sampled_positive_sample(date=dt, spark_context=sc, base_data_view='expose_data_view')
    positive_sample.createOrReplaceTempView("positive_sample_view")
    positive_sample_count = positive_sample.count() * 2

    # 生成相关性的负样本。
    # 相关性负样本定义。
    # 困难负样本
    # 第1中困难负样本：1)全局随机；且2)且是同类目预测的；且3)不同于当前交互商品✅ bc_non_expose
    # 第2中困难负样本：1)曝光随机；且2)且是同类目预测的；且3)不同于当前交互商品✅ bc_expose_neg
    # 第3种困难负样本：1)点击随机；且2)是同类目预测的；且3)不同于当前交互商品✅ bc_click_neg
    # 第4种困难负样本：1)加购随机；且2)是同类目预测的；且3)不同于当前交互商品✅ bc_cart_neg
    # 第5种困难负样本：1)成交随机；且2)是同类目预测的；且3)不同于当前交互商品✅ bc_order_neg
    # 简单负样本
    # 第1中困难负样本：1)全局随机；且2)且是不同类目预测的；且3)不同于当前交互商品✅

    # 简单负样本
    # 第1中困难负样本：1)全局随机；且2)且是不同类目预测的；且3)不同于当前交互商品✅
    # 第2中困难负样本：1)曝光随机；且2)且是不同类目预测的；且3)不同于当前交互商品✅
    # 第3种困难负样本：1)点击随机；且2)是不同类目预测的；且3)不同于当前交互商品✅
    # 第4种困难负样本：1)加购随机；且2)是不同类目预测的；且3)不同于当前交互商品✅
    # 第5种困难负样本：1)成交随机；且2)是不同类目预测的；且3)不同于当前交互商品✅

    # 生成 第1种困难负样本：1)点击样本；且2)是同类目预测的；且3)不同于当前交互商品✅
    negative = gen_relevance_neg_info(dt=dt, positive_count=positive_sample_count, sc=sc)

    sample_with_hard_neg = add_neg(positive_sample_view='positive_sample_view', sc=sc, neg=negative)
    sample_with_hard_neg.createOrReplaceTempView("sample_with_hard_neg_view")
    sample_with_hard_neg.repartition(2000).write.mode("overwrite").format('ORC').saveAsTable(f"temp_vip_searecap_sea.leo_check_sample_with_hard_neg_v2_{dt}")
