
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.repeated import UI32List, UI64List
from fepie.frontend.ast.primitive import F32, UI64
from fepie.frontend.ast.save import FeatureExtract


from schema.ItemEntitySearch import ItemSchema
from schema.ItemRT import ItemRTSchema
from schema.userRT import UserRTSchema
from schema.UserEntity import UserSchema
from schema.query_process_info import QueryProcessInfoSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.context import ContextSchema
from schema.ItemHistoryPrice import ItemHistoryPriceSchema
from schema.QueryPrice import QueryPriceSchema
from schema.image_v3 import ImageV3Schema
from schema.UserQueryInfoV2 import UserQueryInfoSchema as UserQueryInfoV2Schema
from schema.user_imp_behavior_seq import UserImpBehaviorSeqSchema
from schema.Item_sim import Item_simSchema
from typing import Callable, Type, Union
from fepie.frontend.ast.primitive import I32, UI32, PrimitiveVar
from fepie.frontend.ast.entity import (
    PBMapField,
    PBRepeatedPrimitiveField,
    PBRepeatedNestedField,
)
from fepie.frontend.ast.primitive import (
    F32,
    F64,
    I32,
    I64,
    UI32,
    UI64,
    Bool,
    PrimitiveVar,
    String,
    assert_number_type,
)

from features.price_utils import *
def create_item_price_fe(item :ItemSchema, item_rt:ItemRTSchema,
                          item_price : ItemHistoryPriceSchema, context:ContextSchema
):
    now_time = context.timestamp

    # 当前商品价格
    goods_now_price = item_price.around_48_hour_price.get(
        cast(timestamp2str(now_time, "%Y%m%d%H"),UI32), item.goods_price_info.arrival_price
    )
    # 过去2d/1d商品平均价、最低价、最高价

    goods_hour_time = get_map_keys(item_price.around_48_hour_price).to_list()

    timestamp_2d_ago = now_time - 2*3600*24
    timestamp_1d_ago = now_time - 3600*24
    goods_price_mean_2d, goods_price_min_2d, goods_price_max_2d = get_avg_price_from_rt(now_time,timestamp_2d_ago,
                            goods_hour_time, item_price.around_48_hour_price)

    goods_price_mean_1d, goods_price_min_1d, goods_price_max_1d = (
        get_avg_price_from_rt(now_time, timestamp_1d_ago,
                              goods_hour_time,
                              item_price.around_48_hour_price))
    # 未来2d最低价
    goods_price_min_2d_after,_,_ = get_avg_price_from_rt(now_time+2*3600*24, now_time,
                                                         goods_hour_time,
                                                         item_price.around_48_hour_price
                                                         )

    goods_price_3h_after = item_price.around_48_hour_price.get(
        cast(timestamp2str(now_time + 3600*3, "%Y%m%d%H"),UI32), item.goods_price_info.arrival_price
    )

    # 当前可以看到的未来价格
    show_goods_price_after = item_price.show_around_48_hour_price.get(
        cast(timestamp2str(now_time, "%Y%m%d%H"),UI32), item.goods_price_info.arrival_price
    )

    # 商品实时价格：3h、12h、1h
    goods_price_3h_ago =  item_price.around_48_hour_price.get(
        cast(timestamp2str(now_time - 3600*3, "%Y%m%d%H"),UI32), item.goods_price_info.arrival_price
    )
    goods_price_1h_ago =  item_price.around_48_hour_price.get(
        cast(timestamp2str(now_time - 3600 * 1, "%Y%m%d%H"),UI32), item.goods_price_info.arrival_price
    )
    goods_price_12h_ago =  item_price.around_48_hour_price.get(
        cast(timestamp2str(now_time - 3600 * 12, "%Y%m%d%H"),UI32),item.goods_price_info.arrival_price
    )

    # 早10晚8价格
    # 当前小时
    cur_hour = cast(timestamp2str(now_time, "%H"), I32)
    ## 当天9点的价格
    goods_hour_price_09 =  item_price.around_48_hour_price.get(
        cast(str_concat(timestamp2str(context.timestamp, '%Y%m%d'), '09'),UI32),
        item.goods_price_info.arrival_price,
    )

    ## 当天19点的价格
    goods_hour_price_19 =  item_price.around_48_hour_price.get(
        cast(str_concat(timestamp2str(context.timestamp, '%Y%m%d'), '19'),UI32),
         item.goods_price_info.arrival_price,
    )
    # 昨天19点价格
    goods_hour_price_19_lastday =  item_price.around_48_hour_price.get(
       cast( str_concat(timestamp2str(context.timestamp - 24 * 60 * 60, '%Y%m%d'), '19'),UI32),
        item.goods_price_info.arrival_price,
    )
    ## 昨天9点的价格_lastday
    goods_hour_price_09_lastday =  item_price.around_48_hour_price.get(
        cast(str_concat(timestamp2str(context.timestamp - 24 * 60 * 60, '%Y%m%d'), '09'),UI32),
        item.goods_price_info.arrival_price,
    )

    goods_hour_price_09_tomorrow =  item_price.around_48_hour_price.get(
        cast(str_concat(timestamp2str(context.timestamp + 24 * 60 * 60, '%Y%m%d'), '09'),UI32),
        item.goods_price_info.arrival_price,
    )
    goods_hour_price_19_tomorrow =  item_price.around_48_hour_price.get(
        cast(str_concat(timestamp2str(context.timestamp + 24 * 60 * 60, '%Y%m%d'), '19'),UI32),
        item.goods_price_info.arrival_price,
    )
    last_10_price = F32.variable(0.0)
    next_10_price = F32.variable(0.0)
    last_20_price = F32.variable(0.0)
    next_20_price = F32.variable(0.0)

    def true_func(v1,v2,price1,price2):
        v1=v1.set(price1)
        v2=v2.set(price2)
        return v1, v2

    last_10_price, next_10_price = cond(
        cur_hour > 9,
        cond_true= lambda: true_func(last_10_price,next_10_price,goods_hour_price_09,goods_hour_price_09_tomorrow),
        cond_false= lambda: true_func(last_10_price,next_10_price,goods_hour_price_09_lastday,goods_hour_price_09)
    )

    last_20_price, next_20_price = cond(
        cur_hour > 19,
        cond_true= lambda: true_func(last_20_price,next_20_price,goods_hour_price_19,goods_hour_price_19_tomorrow),
        cond_false= lambda: true_func(last_20_price,next_20_price,goods_hour_price_19_lastday,goods_hour_price_19)
    )


    cut_off_divide_bucket = [0.4, 0.6, 0.8, 0.85, 0.9, 0.92, 0.95, 0.98, 1, 1.00000001, 1.02, 1.05, 1.10, 1.15, 1.2]
    cvr_bucket = [0.0, 0.0174, 0.0262, 0.0331, 0.0396, 0.0462, 0.0534, 0.0621, 0.0755]
    rt_car_bucket = [0.0000001, 0.01, 0.02, 0.03, 0.04, 0.05, 0.075,
     0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0]
    ctr_bucket = [0.0,0.0159,0.0247,0.0314,0.0377,0.0439,0.0507,0.0592,0.072]

    price_cat3_level = I32.variable(-1)
    price_cat3_level = get_pirce_level(goods_now_price, item_price.cat3_price_level)

    price_cat3_brandsn_level = I32.variable(-1)
    price_cat3_brandsn_level = get_pirce_level(goods_now_price, item_price.cat3_brand_price_level)



    item_price_com={
        ## 长期比价特征
        #过去7/30/90天平均到手价
        "sparse_1601": sparse(segment(goods_now_price/item_price.avg_hand_price_7d,
                                      cut_off_divide_bucket ), col_id=1601),
        "sparse_1602": sparse(segment(goods_now_price / item_price.avg_hand_price_30d,
                                      cut_off_divide_bucket), col_id=1602),
        "sparse_1603": sparse(segment(goods_now_price / item_price.avg_hand_price_90d,
                                      cut_off_divide_bucket), col_id=1603),
        # 过去7/30/90天最低到手价
        "sparse_1604": sparse(segment(goods_now_price / item_price.min_hand_price_7d,
                                      cut_off_divide_bucket), col_id=1604),
        "sparse_1605": sparse(segment(goods_now_price / item_price.min_hand_price_30d,
                                      cut_off_divide_bucket), col_id=1605),
        "sparse_1606": sparse(segment(goods_now_price / item_price.min_hand_price_90d,
                                      cut_off_divide_bucket), col_id=1606),
        # 过去7/30/90天最常见到手价
        "sparse_1607": sparse(segment(goods_now_price / item_price.frequent_price_7d,
                                      cut_off_divide_bucket), col_id=1607),
        "sparse_1608": sparse(segment(goods_now_price / item_price.frequent_price_30d,
                                      cut_off_divide_bucket), col_id=1608),
        "sparse_1609": sparse(segment(goods_now_price / item_price.frequent_price_90d,
                                      cut_off_divide_bucket), col_id=1609),
        # 过去7/30/90天最高到手价
        "sparse_1610": sparse(segment(goods_now_price / item_price.max_hand_price_7d,
                                      cut_off_divide_bucket), col_id=1610),
        "sparse_1611": sparse(segment(goods_now_price / item_price.max_hand_price_30d,
                                      cut_off_divide_bucket), col_id=1611),
        "sparse_1612": sparse(segment(goods_now_price / item_price.max_hand_price_90d,
                                      cut_off_divide_bucket), col_id=1612),

        ## 实时价格对比
        # 过去2d/1d价格对比
        "sparse_1613": sparse(segment(goods_now_price / goods_price_mean_2d,
                                      cut_off_divide_bucket), col_id=1613),
        "sparse_1614": sparse(segment(goods_now_price / goods_price_mean_1d,
                                      cut_off_divide_bucket), col_id=1614),

        "sparse_1615": sparse(segment(goods_now_price / goods_price_min_2d,
                                      cut_off_divide_bucket), col_id=1615),
        "sparse_1616": sparse(segment(goods_now_price / goods_price_min_1d,
                                      cut_off_divide_bucket), col_id=1616),

        "sparse_1617": sparse(segment(goods_now_price / goods_price_max_2d,
                                      cut_off_divide_bucket), col_id=1617),
        "sparse_1618": sparse(segment(goods_now_price / goods_price_max_1d,
                                      cut_off_divide_bucket), col_id=1618),


        # 过去3h、12h、1h比价
        "sparse_1619": sparse(segment(goods_now_price / goods_price_3h_ago,
                                      cut_off_divide_bucket), col_id=1619),
        "sparse_1620": sparse(segment(goods_now_price / goods_price_12h_ago,
                                      cut_off_divide_bucket), col_id=1620),
        "sparse_1621": sparse(segment(goods_now_price / goods_price_1h_ago,
                                      cut_off_divide_bucket), col_id=1621),

        # 未来比价
        # 未来2天内最低价
        "sparse_1622": sparse(segment(goods_now_price / goods_price_min_2d_after,
                                      cut_off_divide_bucket), col_id=1622),
        # 未来3h价格
        "sparse_1623": sparse(segment(goods_now_price / goods_price_3h_after,
                                      cut_off_divide_bucket), col_id=1623),
        # 未来可以看到的价格
        "sparse_1624": sparse(segment(goods_now_price / show_goods_price_after,
                                      cut_off_divide_bucket), col_id=1624),

        # 早10晚8价格对比
        "sparse_1625": sparse(segment(goods_now_price / last_10_price,
                                      cut_off_divide_bucket), col_id=1625),
        "sparse_1626": sparse(segment(goods_now_price / next_10_price,
                                      cut_off_divide_bucket), col_id=1626),

        "sparse_1627": sparse(segment(goods_now_price / last_20_price,
                                      cut_off_divide_bucket), col_id=1627),
        "sparse_1628": sparse(segment(goods_now_price / next_20_price,
                                      cut_off_divide_bucket), col_id=1628),


        # "sparse_1629": sparse(segment(goods_now_price / goods_hour_price_09_tomorrow,
        #                               cut_off_divide_bucket), col_id=1629),

        # 历史比价 cross 效率
        "sparse_1630": sparse(segment(goods_now_price/item_price.avg_hand_price_7d,
                                      cut_off_divide_bucket ), segment(item.goods_stat_info.goods_cvr_7d,cvr_bucket), col_id=1630),

        "sparse_1631": sparse(segment(goods_now_price / item_price.avg_hand_price_30d,
                                      cut_off_divide_bucket), segment(item.goods_stat_info.goods_cvr_30d, cvr_bucket), col_id=1631),
        "sparse_1632": sparse(segment(goods_now_price / item_price.avg_hand_price_90d,
                                      cut_off_divide_bucket), segment(item.goods_stat_info.goods_cvr_90d, cvr_bucket), col_id=1632),

        "sparse_1633": sparse(segment(goods_now_price / item_price.avg_hand_price_7d, cut_off_divide_bucket),
                              segment(item.goods_stat_info.goods_ctr_7d, ctr_bucket), col_id=1633),

        "sparse_1634": sparse(segment(goods_now_price / item_price.avg_hand_price_30d, cut_off_divide_bucket),
                              segment(item.goods_stat_info.goods_ctr_30d, ctr_bucket), col_id=1634),
        "sparse_1635": sparse(segment(goods_now_price / item_price.avg_hand_price_90d, cut_off_divide_bucket),
                              segment(item.goods_stat_info.goods_ctr_90d, ctr_bucket), col_id=1635),


        # 实时比价 cross 效率

        "sparse_1636": sparse(segment(goods_now_price / goods_price_mean_1d, cut_off_divide_bucket),
                             segment(item_rt.click_count_24h/item_rt.pv_count_24h, rt_car_bucket), col_id=1636),


        "sparse_1637": sparse(segment(goods_now_price / goods_price_3h_ago, cut_off_divide_bucket),
                              segment(item_rt.click_count_3h / item_rt.pv_count_3h, rt_car_bucket), col_id=1637),

        # 实时比价 cross 点击加购率
        "sparse_1638": sparse(segment(goods_now_price / goods_price_mean_1d, cut_off_divide_bucket),
                              segment(item_rt.add_cart_count_24h / item_rt.click_count_24h, rt_car_bucket), col_id=1638),
        "sparse_1639": sparse(segment(goods_now_price / goods_price_mean_1d, cut_off_divide_bucket),
                              segment(item_rt.add_cart_count_3h / item_rt.click_count_3h, rt_car_bucket), col_id=1639),
        # 实时比价 cross 加购下单率
        "sparse_1640": sparse(segment(goods_now_price / goods_price_mean_1d, cut_off_divide_bucket),
                              segment(item_rt.order_count_24h / item_rt.add_cart_count_24h, rt_car_bucket), col_id=1640),
        "sparse_1641": sparse(segment(goods_now_price / goods_price_mean_1d, cut_off_divide_bucket),
                              segment(item_rt.order_count_3h / item_rt.add_cart_count_3h, rt_car_bucket), col_id=1641),


        # 价格段
        "sparse_1642": sparse(item.cat3_id,price_cat3_level, col_id=1642),
        "sparse_1643": sparse(item.cat3_id,item.brandsn, price_cat3_brandsn_level, col_id=1643),


        # 交叉
        "sparse_1644": sparse(item.cat3_id, price_cat3_level,
                              segment(goods_now_price/item_price.avg_hand_price_7d,cut_off_divide_bucket ), col_id=1644),
        "sparse_1645": sparse(item.cat3_id, price_cat3_level,
                              segment(goods_now_price / item_price.avg_hand_price_30d, cut_off_divide_bucket),
                              col_id=1645),
        "sparse_1646": sparse(item.cat3_id, price_cat3_level,
                              segment(goods_now_price / item_price.avg_hand_price_90d, cut_off_divide_bucket),
                              col_id=1646),
        "sparse_1647": sparse(item.cat3_id, price_cat3_level,
                              segment(goods_now_price / goods_price_mean_2d, cut_off_divide_bucket),
                              col_id=1647),
        "sparse_1648": sparse(item.cat3_id, price_cat3_level,
                              segment(goods_now_price / goods_price_mean_1d, cut_off_divide_bucket),
                              col_id=1648),
        "sparse_1649": sparse(item.cat3_id, price_cat3_level,
                              segment(goods_now_price / goods_price_3h_ago, cut_off_divide_bucket),
                              col_id=1649),
        "sparse_1650": sparse(item.cat3_id, price_cat3_level,
                              segment(goods_now_price / goods_price_12h_ago, cut_off_divide_bucket),
                              col_id=1650),

        "item_price_7d": item_price.avg_hand_price_7d,
        "item_price_30d":item_price.avg_hand_price_30d,
        "item_goods_now_price": goods_now_price,
        # "item_goods_hour_price_key": cast(get_map_keys( item_price.around_48_hour_price).to_list().size(),UI64),
        # "item_goods_hour_price_value": cast(get_map_values( item_price.around_48_hour_price).to_list(),F32List),
        #
        # # "item_goods_show_price_key": get_map_keys(item_rt.show_goods_hour_price).to_list(),
        # "item_goods_show_price_value": cast(get_map_values(item_rt.show_goods_hour_price).to_list(),F32List),
        "goods_hour_time": cast(goods_hour_time,UI64List),
        "item_price_diff": goods_now_price/item_price.avg_hand_price_30d,
        "item_price_12h_ago":goods_price_12h_ago,
        "item_price_2d_ago":goods_price_mean_2d,
        "item_price_next20":next_20_price,
        "item_price_last20":last_20_price,
        "item_price_last10":last_10_price,
        "item_price_next10":next_10_price,
        "show_goods_price_after":show_goods_price_after,
        "price_cat3_level":cast(price_cat3_level,UI64),
        "price_cat3_brandsn_level":cast(price_cat3_brandsn_level,UI64),




    }

    return item_price_com


def create_user_price_level_hardsearch_list(
        item_price_level,
        click_cat3_id_list, click_brand_id_list, click_spu_id_list, click_goods_id_list, click_timestamp_list,
        click_price_list,
        add_cat3_id_list, add_brand_id_list, add_spu_id_list, add_goods_id_list, add_timestamp_list, add_price_list,
        order_cat3_id_list, order_brand_id_list, order_spu_id_list, order_goods_id_list, order_timestamp_list,
        order_price_list,
        user_rt: UserRTSchema, item: ItemSchema, item_price: ItemHistoryPriceSchema, context: ContextSchema,
        qp:QueryProcessInfoSchema,query_price: QueryPriceSchema
):
    ## 卡时间 抽子序列
    ### 点击

    long_click_cat3_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                     click_cat3_id_list, click_timestamp_list, UI32List)
    long_click_brand_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                      click_brand_id_list, click_timestamp_list, UI32List)
    long_click_spu_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                    click_spu_id_list, click_timestamp_list, UI64List)
    long_click_goods_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                      click_goods_id_list, click_timestamp_list, UI64List)
    long_click_timestamp_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                       click_timestamp_list, click_timestamp_list, UI64List)
    long_click_price_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                   click_price_list, click_timestamp_list, F32List)

    long_add_cat3_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 58 * 3600 * 24,
                                                   add_cat3_id_list, add_timestamp_list, UI32List)
    long_add_brand_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 58 * 3600 * 24,
                                                    add_brand_id_list, add_timestamp_list, UI32List)
    long_add_spu_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 58 * 3600 * 24,
                                                  add_spu_id_list, add_timestamp_list, UI64List)
    long_add_goods_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 58 * 3600 * 24,
                                                    add_goods_id_list, add_timestamp_list, UI64List)
    long_add_timestamp_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 58 * 3600 * 24,
                                                     add_timestamp_list, add_timestamp_list, UI64List)
    long_add_price_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 58 * 3600 * 24,
                                                 add_price_list, add_timestamp_list, F32List)

    long_order_cat3_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 87 * 3600 * 24,
                                                     order_cat3_id_list, order_timestamp_list, UI32List)
    long_order_brand_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 87 * 3600 * 24,
                                                      order_brand_id_list, order_timestamp_list, UI32List)
    long_order_spu_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 87 * 3600 * 24,
                                                    order_spu_id_list, order_timestamp_list, UI64List)
    long_order_goods_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 87 * 3600 * 24,
                                                      order_goods_id_list, order_timestamp_list, UI64List)
    long_order_timestamp_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 87 * 3600 * 24,
                                                       order_timestamp_list, order_timestamp_list, UI64List)
    long_order_price_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 87 * 3600 * 24,
                                                   order_price_list, order_timestamp_list, F32List)

    long_click_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, long_click_price_list,
                                                                            long_click_cat3_id_list)
    long_click_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                          long_click_price_list,
                                                                                          long_click_cat3_id_list,
                                                                                          long_click_brand_id_list,
                                                                                          )

    long_add_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, long_add_price_list,
                                                                          long_add_cat3_id_list)
    long_add_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                        long_add_price_list,
                                                                                        long_add_cat3_id_list,
                                                                                        long_add_brand_id_list,
                                                                                        )
    long_order_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, long_order_price_list,
                                                                            long_order_cat3_id_list)
    long_order_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                          long_order_price_list,
                                                                                          long_order_cat3_id_list,
                                                                                          long_order_brand_id_list,
                                                                                          )

    long_click_same_cat3_goods_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_click_goods_id_list,
        long_click_cat3_id_list, UI64List
    )
    long_click_same_cat3_spu_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_click_spu_id_list,
        long_click_cat3_id_list, UI64List
    )
    long_click_same_cat3_brand_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_click_brand_id_list,
        long_click_cat3_id_list, UI32List
    )
    long_click_same_cat3_time_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_click_timestamp_list,
        long_click_cat3_id_list, UI64List
    )
    long_add_same_cat3_goods_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_add_goods_id_list,
        long_add_cat3_id_list, UI64List
    )
    long_add_same_cat3_spu_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_add_spu_id_list,
        long_add_cat3_id_list, UI64List
    )
    long_add_same_cat3_brand_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_add_brand_id_list,
        long_add_cat3_id_list, UI32List
    )
    long_add_same_cat3_time_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_add_timestamp_list,
        long_add_cat3_id_list, UI64List
    )

    long_order_same_cat3_goods_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_order_goods_id_list,
        long_order_cat3_id_list, UI64List
    )
    long_order_same_cat3_spu_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_order_spu_id_list,
        long_order_cat3_id_list, UI64List
    )
    long_order_same_cat3_brand_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_order_brand_id_list,
        long_order_cat3_id_list, UI32List
    )
    long_order_same_cat3_time_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, long_order_timestamp_list,
        long_order_cat3_id_list, UI64List
    )

    # 同cat3 同brand
    # 下单
    long_order_same_ct3_brand_goods_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_order_goods_id_list,
        long_order_cat3_id_list,
        long_order_brand_id_list,
        UI64List
    )
    long_order_same_ct3_brand_spu_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_order_spu_id_list,
        long_order_cat3_id_list,
        long_order_brand_id_list, UI64List
    )
    long_order_same_ct3_brand_timestamp_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_order_timestamp_list,
        long_order_cat3_id_list,
        long_order_brand_id_list, UI64List
    )
    # 加购
    long_add_same_ct3_brand_goods_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_add_goods_id_list,
        long_add_cat3_id_list,
        long_add_brand_id_list,
        UI64List
    )
    long_add_same_ct3_brand_spu_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_add_spu_id_list,
        long_add_cat3_id_list,
        long_add_brand_id_list, UI64List
    )
    long_add_same_ct3_brand_timestamp_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_add_timestamp_list,
        long_add_cat3_id_list,
        long_add_brand_id_list, UI64List
    )
    # 点击
    long_click_same_ct3_brand_goods_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_click_goods_id_list,
        long_click_cat3_id_list,
        long_click_brand_id_list,
        UI64List
    )
    long_click_same_ct3_brand_spu_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_click_spu_id_list,
        long_click_cat3_id_list,
        long_click_brand_id_list, UI64List
    )
    long_click_same_ct3_brand_timestamp_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        long_click_timestamp_list,
        long_click_cat3_id_list,
        long_click_brand_id_list, UI64List
    )

    # 同cat3下的相同价格段的商品序列
    # 价格段序列
    long_order_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                 long_order_same_cat3_price_list)

    (long_order_same_ct3_price_level_goods_list, long_order_same_ct3_price_level_spu_list,
     long_order_same_ct3_price_level_brand_list, long_order_same_ct3_price_level_tm_list,
     long_order_same_ct3_price_level_od_list) = get_same_cat3_price_level_goods(item_price_level,
                                                                                long_order_same_cat3_price_level_list,
                                                                                long_order_same_cat3_goods_id_list,
                                                                                long_order_same_cat3_spu_id_list,
                                                                                long_order_same_cat3_brand_id_list,
                                                                                long_order_same_cat3_time_list,
                                                                                context.timestamp)

    long_add_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                               long_add_same_cat3_price_list)

    (long_add_same_ct3_price_level_goods_list, long_add_same_ct3_price_level_spu_list,
     long_add_same_ct3_price_level_brand_list, long_add_same_ct3_price_level_tm_list,
     long_add_same_ct3_price_level_od_list) = get_same_cat3_price_level_goods(item_price_level,
                                                                              long_add_same_cat3_price_level_list,
                                                                              long_add_same_cat3_goods_id_list,
                                                                              long_add_same_cat3_spu_id_list,
                                                                              long_add_same_cat3_brand_id_list,
                                                                              long_add_same_cat3_time_list,
                                                                              context.timestamp)
    long_click_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                 long_click_same_cat3_price_list)

    (long_click_same_ct3_price_level_goods_list, long_click_same_ct3_price_level_spu_list,
     long_click_same_ct3_price_level_brand_list, long_click_same_ct3_price_level_tm_list,
     long_click_same_ct3_price_level_od_list) = get_same_cat3_price_level_goods(item_price_level,
                                                                                long_click_same_cat3_price_level_list,
                                                                                long_click_same_cat3_goods_id_list,
                                                                                long_click_same_cat3_spu_id_list,
                                                                                long_click_same_cat3_brand_id_list,
                                                                                long_click_same_cat3_time_list,
                                                                                context.timestamp)

    ## 双重hardsearch  cat3 brand

    long_order_same_ct3_brand_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                      long_order_same_cat3_brand_price_list)

    (long_order_same_ct3_brand_price_level_goods_list, long_order_same_ct3_brand_price_level_spu_list,
     long_order_same_ct3_brand_price_level_tm_list, long_order_same_ct3_brand_price_level_od_list) = (
        get_same_cat3_brand_price_level_goods(item_price_level,
                                              long_order_same_ct3_brand_price_level_list,
                                              long_order_same_ct3_brand_goods_id_list,
                                              long_order_same_ct3_brand_spu_id_list,
                                              long_order_same_ct3_brand_timestamp_list,
                                              context.timestamp))

    long_add_same_ct3_brand_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                    long_add_same_cat3_brand_price_list)

    (long_add_same_ct3_brand_price_level_goods_list, long_add_same_ct3_brand_price_level_spu_list,
     long_add_same_ct3_brand_price_level_tm_list, long_add_same_ct3_brand_price_level_od_list) = (
        get_same_cat3_brand_price_level_goods(item_price_level,
                                              long_add_same_ct3_brand_price_level_list,
                                              long_add_same_ct3_brand_goods_id_list,
                                              long_add_same_ct3_brand_spu_id_list,
                                              long_add_same_ct3_brand_timestamp_list,
                                              context.timestamp))

    long_click_same_ct3_brand_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                      long_click_same_cat3_brand_price_list)

    (long_click_same_ct3_brand_price_level_goods_list, long_click_same_ct3_brand_price_level_spu_list,
     long_click_same_ct3_brand_price_level_tm_list, long_click_same_ct3_brand_price_level_od_list) = (
        get_same_cat3_brand_price_level_goods(item_price_level,
                                              long_click_same_ct3_brand_price_level_list,
                                              long_click_same_ct3_brand_goods_id_list,
                                              long_click_same_ct3_brand_spu_id_list,
                                              long_click_same_ct3_brand_timestamp_list,
                                              context.timestamp))

    #### 实时
    rt_order_cat3_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.ct3_id, UI32List)
    rt_order_spu_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.spu_id, UI64List)
    rt_order_goods_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.goods_id, UI64List)
    rt_order_brand_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.brand_id,
                                       UI32List)
    rt_order_timestamp_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.timestamp, UI64List)
    rt_order_price_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.real_hand_price,
                                    F32List)

    rt_add_cat3_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.ct3_id, UI32List)
    rt_add_spu_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.spu_id, UI64List)
    rt_add_goods_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.goods_id, UI64List)
    rt_add_brand_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.brand_id,
                                     UI32List)
    rt_add_timestamp_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.timestamp, UI64List)
    rt_add_price_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.real_hand_price,
                                  F32List)

    rt_click_cat3_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.ct3_id, UI32List)
    rt_click_spu_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.spu_id, UI64List)
    rt_click_goods_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.goods_id, UI64List)
    rt_click_brand_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.brand_id,
                                       UI32List)
    rt_click_timestamp_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.timestamp, UI64List)
    rt_click_price_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.real_hand_price,
                                    F32List)

    ## hardsearch 价格序列
    rt_click_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, rt_click_price_list,
                                                                          rt_click_cat3_id_list)
    rt_click_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                        rt_click_price_list,
                                                                                        rt_click_cat3_id_list,
                                                                                        rt_click_brand_id_list,
                                                                                        )

    rt_add_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, rt_add_price_list,
                                                                        rt_add_cat3_id_list)
    rt_add_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                      rt_add_price_list,
                                                                                      rt_add_cat3_id_list,
                                                                                      rt_add_brand_id_list,
                                                                                      )
    rt_order_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, rt_order_price_list,
                                                                          rt_order_cat3_id_list)
    rt_order_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                        rt_order_price_list,
                                                                                        rt_order_cat3_id_list,
                                                                                        rt_order_brand_id_list,
                                                                                        )

    # hardsearch 非价格序列
    rt_click_same_cat3_goods_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_click_goods_id_list,
        rt_click_cat3_id_list, UI64List
    )
    rt_click_same_cat3_spu_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_click_spu_id_list,
        rt_click_cat3_id_list, UI64List
    )
    rt_click_same_cat3_brand_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_click_brand_id_list,
        rt_click_cat3_id_list, UI32List
    )
    rt_click_same_cat3_time_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_click_timestamp_list,
        rt_click_cat3_id_list, UI64List
    )

    rt_add_same_cat3_goods_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_add_goods_id_list,
        rt_add_cat3_id_list, UI64List
    )
    rt_add_same_cat3_spu_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_add_spu_id_list,
        rt_add_cat3_id_list, UI64List
    )
    rt_add_same_cat3_brand_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_add_brand_id_list,
        rt_add_cat3_id_list, UI32List
    )
    rt_add_same_cat3_time_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_add_timestamp_list,
        rt_add_cat3_id_list, UI64List
    )

    rt_order_same_cat3_goods_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_order_goods_id_list,
        rt_order_cat3_id_list, UI64List
    )
    rt_order_same_cat3_spu_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_order_spu_id_list,
        rt_order_cat3_id_list, UI64List
    )
    rt_order_same_cat3_brand_id_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_order_brand_id_list,
        rt_order_cat3_id_list, UI32List
    )
    rt_order_same_cat3_time_list = sparse_hard_search_from_cat3_to_list(
        item.cat3_id, rt_order_timestamp_list,
        rt_order_cat3_id_list, UI64List
    )

    ## cat3_brand hardsearch

    rt_order_same_ct3_brand_goods_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_order_goods_id_list,
        rt_order_cat3_id_list,
        rt_order_brand_id_list,
        UI64List
    )
    rt_order_same_ct3_brand_spu_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_order_spu_id_list,
        rt_order_cat3_id_list,
        rt_order_brand_id_list, UI64List
    )
    rt_order_same_ct3_brand_timestamp_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_order_timestamp_list,
        rt_order_cat3_id_list,
        rt_order_brand_id_list, UI64List
    )

    rt_add_same_ct3_brand_goods_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_add_goods_id_list,
        rt_add_cat3_id_list,
        rt_add_brand_id_list,
        UI64List
    )
    rt_add_same_ct3_brand_spu_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_add_spu_id_list,
        rt_add_cat3_id_list,
        rt_add_brand_id_list, UI64List
    )
    rt_add_same_ct3_brand_timestamp_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_add_timestamp_list,
        rt_add_cat3_id_list,
        rt_add_brand_id_list, UI64List
    )

    rt_click_same_ct3_brand_goods_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_click_goods_id_list,
        rt_click_cat3_id_list,
        rt_click_brand_id_list,
        UI64List
    )
    rt_click_same_ct3_brand_spu_id_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_click_spu_id_list,
        rt_click_cat3_id_list,
        rt_click_brand_id_list, UI64List
    )
    rt_click_same_ct3_brand_timestamp_list = sparse_hard_search_from_cat3_brandid_to_list(
        item.cat3_id, item.brandsn,
        rt_click_timestamp_list,
        rt_click_cat3_id_list,
        rt_click_brand_id_list, UI64List
    )

    # 同cat3下的相同价格段的商品序列
    # 价格段序列
    rt_order_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                               rt_order_same_cat3_price_list)

    (rt_order_same_ct3_price_level_goods_list, rt_order_same_ct3_price_level_spu_list,
     rt_order_same_ct3_price_level_brand_list, rt_order_same_ct3_price_level_tm_list,
     rt_order_same_ct3_price_level_od_list) = get_same_cat3_price_level_goods(item_price_level,
                                                                              rt_order_same_cat3_price_level_list,
                                                                              rt_order_same_cat3_goods_id_list,
                                                                              rt_order_same_cat3_spu_id_list,
                                                                              rt_order_same_cat3_brand_id_list,
                                                                              rt_order_same_cat3_time_list,
                                                                              context.timestamp)

    rt_add_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                             rt_add_same_cat3_price_list)

    (rt_add_same_ct3_price_level_goods_list, rt_add_same_ct3_price_level_spu_list,
     rt_add_same_ct3_price_level_brand_list, rt_add_same_ct3_price_level_tm_list,
     rt_add_same_ct3_price_level_od_list) = get_same_cat3_price_level_goods(item_price_level,
                                                                            rt_add_same_cat3_price_level_list,
                                                                            rt_add_same_cat3_goods_id_list,
                                                                            rt_add_same_cat3_spu_id_list,
                                                                            rt_add_same_cat3_brand_id_list,
                                                                            rt_add_same_cat3_time_list,
                                                                            context.timestamp)
    rt_click_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                               rt_click_same_cat3_price_list)

    (rt_click_same_ct3_price_level_goods_list, rt_click_same_ct3_price_level_spu_list,
     rt_click_same_ct3_price_level_brand_list, rt_click_same_ct3_price_level_tm_list,
     rt_click_same_ct3_price_level_od_list) = get_same_cat3_price_level_goods(item_price_level,
                                                                              rt_click_same_cat3_price_level_list,
                                                                              rt_click_same_cat3_goods_id_list,
                                                                              rt_click_same_cat3_spu_id_list,
                                                                              rt_click_same_cat3_brand_id_list,
                                                                              rt_click_same_cat3_time_list,
                                                                              context.timestamp)

    ## cat3 brand 双hardsearch

    rt_order_same_ct3_brand_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                    rt_order_same_cat3_brand_price_list)

    (rt_order_same_ct3_brand_price_level_goods_list, rt_order_same_ct3_brand_price_level_spu_list,
     rt_order_same_ct3_brand_price_level_tm_list, rt_order_same_ct3_brand_price_level_od_list) = (
        get_same_cat3_brand_price_level_goods(item_price_level,
                                              rt_order_same_ct3_brand_price_level_list,
                                              rt_order_same_ct3_brand_goods_id_list,
                                              rt_order_same_ct3_brand_spu_id_list,
                                              rt_order_same_ct3_brand_timestamp_list,
                                              context.timestamp))
    rt_add_same_ct3_brand_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                  rt_add_same_cat3_brand_price_list)

    (rt_add_same_ct3_brand_price_level_goods_list, rt_add_same_ct3_brand_price_level_spu_list,
     rt_add_same_ct3_brand_price_level_tm_list, rt_add_same_ct3_brand_price_level_od_list) = (
        get_same_cat3_brand_price_level_goods(item_price_level,
                                              rt_add_same_ct3_brand_price_level_list,
                                              rt_add_same_ct3_brand_goods_id_list,
                                              rt_add_same_ct3_brand_spu_id_list,
                                              rt_add_same_ct3_brand_timestamp_list,
                                              context.timestamp))

    rt_click_same_ct3_brand_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                    rt_click_same_cat3_brand_price_list)

    (rt_click_same_ct3_brand_price_level_goods_list, rt_click_same_ct3_brand_price_level_spu_list,
     rt_click_same_ct3_brand_price_level_tm_list, rt_click_same_ct3_brand_price_level_od_list) = (
        get_same_cat3_brand_price_level_goods(item_price_level,
                                              rt_click_same_ct3_brand_price_level_list,
                                              rt_click_same_ct3_brand_goods_id_list,
                                              rt_click_same_ct3_brand_spu_id_list,
                                              rt_click_same_ct3_brand_timestamp_list,
                                              context.timestamp))

    features = {
        # click
        "sparse_seq_long_click_same_ct3_price_level_goods_list": sparse_seq(
            long_click_same_ct3_price_level_goods_list[:50], col_id=3008, fixed_length=50
        ),
        "sparse_seq_long_click_same_ct3_price_level_spu_list": sparse_seq(
            long_click_same_ct3_price_level_spu_list[:50], col_id=3009, fixed_length=50
        ),
        "sparse_seq_long_click_same_ct3_price_level_brand_list": sparse_seq(
            long_click_same_ct3_price_level_brand_list[:50], col_id=3010, fixed_length=50
        ),
        "sparse_seq_long_click_same_ct3_price_level_tm_list": sparse_seq(
            long_click_same_ct3_price_level_tm_list[:50], col_id=3011, fixed_length=50
        ),
        "sparse_seq_long_click_same_ct3_price_level_od_list": sparse_seq(
            long_click_same_ct3_price_level_od_list[:50], col_id=3012, fixed_length=50
        ),

        ## add
        "sparse_seq_long_add_same_ct3_price_level_goods_list": sparse_seq(
            long_add_same_ct3_price_level_goods_list[:50], col_id=3008, fixed_length=50
        ),
        "sparse_seq_long_add_same_ct3_price_level_spu_list": sparse_seq(
            long_add_same_ct3_price_level_spu_list[:50], col_id=3009, fixed_length=50
        ),
        "sparse_seq_long_add_same_ct3_price_level_brand_list": sparse_seq(
            long_add_same_ct3_price_level_brand_list[:50], col_id=3010, fixed_length=50
        ),
        "sparse_seq_long_add_same_ct3_price_level_tm_list": sparse_seq(
            long_add_same_ct3_price_level_tm_list[:50], col_id=3011, fixed_length=50
        ),
        "sparse_seq_long_add_same_ct3_price_level_od_list": sparse_seq(
            long_add_same_ct3_price_level_od_list[:50], col_id=3012, fixed_length=50
        ),

        # order
        "sparse_seq_long_order_same_ct3_price_level_goods_list": sparse_seq(
            long_order_same_ct3_price_level_goods_list[:50], col_id=3008, fixed_length=50
        ),
        "sparse_seq_long_order_same_ct3_price_level_spu_list": sparse_seq(
            long_order_same_ct3_price_level_spu_list[:50], col_id=3009, fixed_length=50
        ),
        "sparse_seq_long_order_same_ct3_price_level_brand_list": sparse_seq(
            long_order_same_ct3_price_level_brand_list[:50], col_id=3010, fixed_length=50
        ),
        "sparse_seq_long_order_same_ct3_price_level_tm_list": sparse_seq(
            long_order_same_ct3_price_level_tm_list[:50], col_id=3011, fixed_length=50
        ),
        "sparse_seq_long_order_same_ct3_price_level_od_list": sparse_seq(
            long_order_same_ct3_price_level_od_list[:50], col_id=3012, fixed_length=50
        ),

        ### 实时特征
        # click
        "sparse_seq_rt_click_same_ct3_price_level_goods_list": sparse_seq(
            rt_click_same_ct3_price_level_goods_list[:50], col_id=3008, fixed_length=50
        ),
        "sparse_seq_rt_click_same_ct3_price_level_spu_list": sparse_seq(
            rt_click_same_ct3_price_level_spu_list[:50], col_id=3009, fixed_length=50
        ),
        "sparse_seq_rt_click_same_ct3_price_level_brand_list": sparse_seq(
            rt_click_same_ct3_price_level_brand_list[:50], col_id=3010, fixed_length=50
        ),
        "sparse_seq_rt_click_same_ct3_price_level_tm_list": sparse_seq(
            rt_click_same_ct3_price_level_tm_list[:50], col_id=3011, fixed_length=50
        ),
        "sparse_seq_rt_click_same_ct3_price_level_od_list": sparse_seq(
            rt_click_same_ct3_price_level_od_list[:50], col_id=3012, fixed_length=50
        ),

        ## add
        "sparse_seq_rt_add_same_ct3_price_level_goods_list": sparse_seq(
            rt_add_same_ct3_price_level_goods_list[:50], col_id=3008, fixed_length=50
        ),
        "sparse_seq_rt_add_same_ct3_price_level_spu_list": sparse_seq(
            rt_add_same_ct3_price_level_spu_list[:50], col_id=3009, fixed_length=50
        ),
        "sparse_seq_rt_add_same_ct3_price_level_brand_list": sparse_seq(
            rt_add_same_ct3_price_level_brand_list[:50], col_id=3010, fixed_length=50
        ),
        "sparse_seq_rt_add_same_ct3_price_level_tm_list": sparse_seq(
            rt_add_same_ct3_price_level_tm_list[:50], col_id=3011, fixed_length=50
        ),
        "sparse_seq_rt_add_same_ct3_price_level_od_list": sparse_seq(
            rt_add_same_ct3_price_level_od_list[:50], col_id=3012, fixed_length=50
        ),

        # order
        "sparse_seq_rt_order_same_ct3_price_level_goods_list": sparse_seq(
            rt_order_same_ct3_price_level_goods_list[:50], col_id=3008, fixed_length=50
        ),
        "sparse_seq_rt_order_same_ct3_price_level_spu_list": sparse_seq(
            rt_order_same_ct3_price_level_spu_list[:50], col_id=3009, fixed_length=50
        ),
        "sparse_seq_rt_order_same_ct3_price_level_brand_list": sparse_seq(
            rt_order_same_ct3_price_level_brand_list[:50], col_id=3010, fixed_length=50
        ),
        "sparse_seq_rt_order_same_ct3_price_level_tm_list": sparse_seq(
            rt_order_same_ct3_price_level_tm_list[:50], col_id=3011, fixed_length=50
        ),
        "sparse_seq_rt_order_same_ct3_price_level_od_list": sparse_seq(
            rt_order_same_ct3_price_level_od_list[:50], col_id=3012, fixed_length=50
        ),

        ## 双重hardsearch
        # 实时 rt
        "sparse_seq_rt_order_same_ct3_brand_price_level_goods_list": sparse_seq(
            rt_order_same_ct3_brand_price_level_goods_list[:50], col_id=3008, fixed_length=50),
        "sparse_seq_rt_order_same_ct3_brand_price_level_spu_list": sparse_seq(
            rt_order_same_ct3_brand_price_level_spu_list[:50], col_id=3009, fixed_length=50),
        "sparse_seq_rt_order_same_ct3_brand_price_level_tm_list": sparse_seq(
            rt_order_same_ct3_brand_price_level_tm_list[:50], col_id=3011, fixed_length=50),
        "sparse_seq_rt_order_same_ct3_brand_price_level_od_list": sparse_seq(
            rt_order_same_ct3_brand_price_level_od_list[:50], col_id=3012, fixed_length=50),

        "sparse_seq_rt_click_same_ct3_brand_price_level_goods_list": sparse_seq(
            rt_click_same_ct3_brand_price_level_goods_list[:50], col_id=3008, fixed_length=50),
        "sparse_seq_rt_click_same_ct3_brand_price_level_spu_list": sparse_seq(
            rt_click_same_ct3_brand_price_level_spu_list[:50], col_id=3009, fixed_length=50),
        "sparse_seq_rt_click_same_ct3_brand_price_level_tm_list": sparse_seq(
            rt_click_same_ct3_brand_price_level_tm_list[:50], col_id=3011, fixed_length=50),
        "sparse_seq_rt_click_same_ct3_brand_price_level_od_list": sparse_seq(
            rt_click_same_ct3_brand_price_level_od_list[:50], col_id=3012, fixed_length=50),

        "sparse_seq_rt_add_same_ct3_brand_price_level_goods_list": sparse_seq(
            rt_add_same_ct3_brand_price_level_goods_list[:50], col_id=3008, fixed_length=50),
        "sparse_seq_rt_add_same_ct3_brand_price_level_spu_list": sparse_seq(
            rt_add_same_ct3_brand_price_level_spu_list[:50], col_id=3009, fixed_length=50),
        "sparse_seq_rt_add_same_ct3_brand_price_level_tm_list": sparse_seq(
            rt_add_same_ct3_brand_price_level_tm_list[:50], col_id=3011, fixed_length=50),
        "sparse_seq_rt_add_same_ct3_brand_price_level_od_list": sparse_seq(
            rt_add_same_ct3_brand_price_level_od_list[:50], col_id=3012, fixed_length=50),

        # 长周期
        "sparse_seq_long_order_same_ct3_brand_price_level_goods_list": sparse_seq(
            long_order_same_ct3_brand_price_level_goods_list[:50], col_id=3008, fixed_length=50),
        "sparse_seq_long_order_same_ct3_brand_price_level_spu_list": sparse_seq(
            long_order_same_ct3_brand_price_level_spu_list[:50], col_id=3009, fixed_length=50),
        "sparse_seq_long_order_same_ct3_brand_price_level_tm_list": sparse_seq(
            long_order_same_ct3_brand_price_level_tm_list[:50], col_id=3011, fixed_length=50),
        "sparse_seq_long_order_same_ct3_brand_price_level_od_list": sparse_seq(
            long_order_same_ct3_brand_price_level_od_list[:50], col_id=3012, fixed_length=50),

        "sparse_seq_long_click_same_ct3_brand_price_level_goods_list": sparse_seq(
            long_click_same_ct3_brand_price_level_goods_list[:50], col_id=3008, fixed_length=50),
        "sparse_seq_long_click_same_ct3_brand_price_level_spu_list": sparse_seq(
            long_click_same_ct3_brand_price_level_spu_list[:50], col_id=3009, fixed_length=50),
        "sparse_seq_long_click_same_ct3_brand_price_level_tm_list": sparse_seq(
            long_click_same_ct3_brand_price_level_tm_list[:50], col_id=3011, fixed_length=50),
        "sparse_seq_long_click_same_ct3_brand_price_level_od_list": sparse_seq(
            long_click_same_ct3_brand_price_level_od_list[:50], col_id=3012, fixed_length=50),

        "sparse_seq_long_add_same_ct3_brand_price_level_goods_list": sparse_seq(
            long_add_same_ct3_brand_price_level_goods_list[:50], col_id=3008, fixed_length=50),
        "sparse_seq_long_add_same_ct3_brand_price_level_spu_list": sparse_seq(
            long_add_same_ct3_brand_price_level_spu_list[:50], col_id=3009, fixed_length=50),
        "sparse_seq_long_add_same_ct3_brand_price_level_tm_list": sparse_seq(
            long_add_same_ct3_brand_price_level_tm_list[:50], col_id=3011, fixed_length=50),
        "sparse_seq_long_add_same_ct3_brand_price_level_od_list": sparse_seq(
            long_add_same_ct3_brand_price_level_od_list[:50], col_id=3012, fixed_length=50),

    }

    user_query_price_fe=create_user_query_price_fe(long_click_price_list,long_add_price_list,long_order_price_list,
        long_click_cat3_id_list, long_add_cat3_id_list, long_order_cat3_id_list,
        rt_click_price_list, rt_add_price_list, rt_order_price_list,
        rt_click_cat3_id_list, rt_add_cat3_id_list, rt_order_cat3_id_list,
        qp,query_price)


    return features,user_query_price_fe


def create_user_price_fe(user:UserSchema,user_v2: UserSchema, user_rt: UserRTSchema, item: ItemSchema, item_rt: ItemRTSchema,
                              item_price: ItemHistoryPriceSchema, context: ContextSchema,
                         qp:QueryProcessInfoSchema,query_price: QueryPriceSchema):
    now_time = context.timestamp
    # 当前商品价格
    goods_now_price =  item_price.around_48_hour_price.get(cast(timestamp2str(now_time, "%Y%m%d%H"),UI32),  item.goods_price_info.arrival_price)
    reject_goods_set = fetch_set(user.seq_return, lambda x: x.goods_id, UI64Set)
    # 点击
    rt_click_timestamp_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.timestamp, UI64List)
    last_rt_click_timestamp = rt_click_timestamp_list.get_by_index(-1, 9999999999)
    click_timestamp_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_click_v2, reject_goods_set,
                                                              last_rt_click_timestamp, field_func1=lambda x: x.goods_id,
                                                              field_func2=lambda x: x.timestamp,
                                                              field_func3=lambda x: x.timestamp, res_type=UI64List)
    click_cat3_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_click_v2, reject_goods_set,
                                                            last_rt_click_timestamp, field_func1=lambda x: x.goods_id,
                                                            field_func2=lambda x: x.ct3_id,
                                                            field_func3=lambda x: x.timestamp, res_type=UI32List)
    click_brand_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_click_v2, reject_goods_set,
                                                             last_rt_click_timestamp, field_func1=lambda x: x.goods_id,
                                                             field_func2=lambda x: x.brand_id,
                                                             field_func3=lambda x: x.timestamp, res_type=UI32List)
    click_spu_id_list = get_raw_seq_withou_return_goods_v4(
                                            user_v2.seq_click_v2, reject_goods_set,
                                            last_rt_click_timestamp, field_func1=lambda x: x.goods_id,
                                            field_func2=lambda x: x.spu_id,
                                            field_func3=lambda x: x.timestamp, res_type=UI64List)
    click_goods_id_list = get_raw_seq_withou_return_goods_v4(
                                            user_v2.seq_click_v2, reject_goods_set,
                                            last_rt_click_timestamp, field_func1=lambda x: x.goods_id,
                                            field_func2=lambda x: x.goods_id,
                                            field_func3=lambda x: x.timestamp, res_type=UI64List)



    click_price_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_click_v2, reject_goods_set,
                                                          last_rt_click_timestamp, field_func1=lambda x: x.goods_id,
                                                          field_func2=lambda x: x.real_hand_price,
                                                          field_func3=lambda x: x.timestamp, res_type=F32List)




    # 加购
    rt_addcart_timestamp_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.timestamp, UI64List)
    last_rt_addcart_timestamp = rt_addcart_timestamp_list.get_by_index(-1, 9999999999)
    addcart_timestamp_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_cart_v2, reject_goods_set,
                                                                last_rt_addcart_timestamp,
                                                                field_func1=lambda x: x.goods_id,
                                                                field_func2=lambda x: x.timestamp,
                                                                field_func3=lambda x: x.timestamp, res_type=UI64List)
    addcart_cat3_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_cart_v2, reject_goods_set,
                                                              last_rt_addcart_timestamp,
                                                              field_func1=lambda x: x.goods_id,
                                                              field_func2=lambda x: x.ct3_id,
                                                              field_func3=lambda x: x.timestamp, res_type=UI32List)
    addcart_brand_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_cart_v2, reject_goods_set,
                                                               last_rt_addcart_timestamp,
                                                               field_func1=lambda x: x.goods_id,
                                                               field_func2=lambda x: x.brand_id,
                                                               field_func3=lambda x: x.timestamp, res_type=UI32List)
    addcart_price_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_cart_v2, reject_goods_set,
                                                            last_rt_addcart_timestamp, field_func1=lambda x: x.goods_id,
                                                            field_func2=lambda x: x.real_hand_price,
                                                            field_func3=lambda x: x.timestamp, res_type=F32List)
    addcart_spu_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_cart_v2, reject_goods_set,
                                                               last_rt_addcart_timestamp,
                                                               field_func1=lambda x: x.goods_id,
                                                               field_func2=lambda x: x.spu_id,
                                                               field_func3=lambda x: x.timestamp, res_type=UI64List)

    addcart_goods_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_cart_v2, reject_goods_set,
                                                               last_rt_addcart_timestamp,
                                                               field_func1=lambda x: x.goods_id,
                                                               field_func2=lambda x: x.goods_id,
                                                               field_func3=lambda x: x.timestamp, res_type=UI64List)

    ## 下单
    rt_order_timestamp_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.timestamp, UI64List)
    last_rt_order_timestamp = rt_order_timestamp_list.get_by_index(-1, 9999999999)
    order_timestamp_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_order_v2, reject_goods_set,
                                                                last_rt_order_timestamp,
                                                                field_func1=lambda x: x.goods_id,
                                                                field_func2=lambda x: x.timestamp,
                                                                field_func3=lambda x: x.timestamp, res_type=UI64List)
    order_cat3_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_order_v2, reject_goods_set,
                                                              last_rt_order_timestamp,
                                                              field_func1=lambda x: x.goods_id,
                                                              field_func2=lambda x: x.ct3_id,
                                                              field_func3=lambda x: x.timestamp, res_type=UI32List)
    order_brand_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_order_v2, reject_goods_set,
                                                               last_rt_order_timestamp,
                                                               field_func1=lambda x: x.goods_id,
                                                               field_func2=lambda x: x.brand_id,
                                                               field_func3=lambda x: x.timestamp, res_type=UI32List)
    order_price_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_order_v2, reject_goods_set,
                                                            last_rt_order_timestamp, field_func1=lambda x: x.goods_id,
                                                            field_func2=lambda x: x.real_hand_price,
                                                            field_func3=lambda x: x.timestamp, res_type=F32List)
    order_spu_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_order_v2, reject_goods_set,
                                                               last_rt_order_timestamp,
                                                               field_func1=lambda x: x.goods_id,
                                                               field_func2=lambda x: x.spu_id,
                                                               field_func3=lambda x: x.timestamp, res_type=UI64List)
    order_goods_id_list = get_raw_seq_withou_return_goods_v4(user_v2.seq_order_v2, reject_goods_set,
                                                               last_rt_order_timestamp,
                                                               field_func1=lambda x: x.goods_id,
                                                               field_func2=lambda x: x.goods_id,
                                                               field_func3=lambda x: x.timestamp, res_type=UI64List)


    #### 7天-30天
    middle_click_cat3_id_list = fetch_list_within_time(context.timestamp - 7 * 3600 * 24, 23 * 3600 * 24,
                                                       click_cat3_id_list, click_timestamp_list, UI32List)
    middle_click_brand_id_list = fetch_list_within_time(context.timestamp - 7 * 3600 * 24, 23 * 3600 * 24,
                                                        click_brand_id_list, click_timestamp_list, UI32List)
    middle_click_price_list = fetch_list_within_time(context.timestamp - 7 * 3600 * 24, 23 * 3600 * 24,
                                                     click_price_list, click_timestamp_list, F32List)
    #### 2天-7天
    short_click_cat3_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 5 * 3600 * 24,
                                                    click_cat3_id_list, click_timestamp_list, UI32List)
    short_click_brand_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 5 * 3600 * 24,
                                                     click_brand_id_list, click_timestamp_list, UI32List)
    short_click_price_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 5 * 3600 * 24, click_price_list,
                                                  click_timestamp_list, F32List)
    #### 2天内
    rt_click_cat3_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.ct3_id, UI32List)
    rt_click_brand_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.brand_id, UI32List)
    rt_click_price_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.real_hand_price, F32List)

    ### 加购
    #### 14天-60天
    middle_addcart_cat3_id_list = fetch_list_within_time(context.timestamp - 14 * 3600 * 24, 46 * 3600 * 24,
                                                         addcart_cat3_id_list, addcart_timestamp_list, UI32List)
    middle_addcart_brand_id_list = fetch_list_within_time(context.timestamp - 14 * 3600 * 24, 46 * 3600 * 24,
                                                          addcart_brand_id_list, addcart_timestamp_list, UI32List)
    middle_addcart_price_list = fetch_list_within_time(context.timestamp - 14 * 3600 * 24, 46 * 3600 * 24,
                                                       addcart_price_list, addcart_timestamp_list, F32List)

    #### 2天-14天
    short_addcart_cat3_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 12 * 3600 * 24,
                                                      addcart_cat3_id_list, addcart_timestamp_list, UI32List)
    short_addcart_brand_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 12 * 3600 * 24,
                                                       addcart_brand_id_list, addcart_timestamp_list, UI32List)
    short_addcart_price_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 12 * 3600 * 24,
                                                    addcart_price_list, addcart_timestamp_list, F32List)
    #### 2天内
    rt_addcart_cat3_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.ct3_id, UI32List)
    rt_addcart_brand_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.brand_id,
                                            UI32List)
    rt_addcart_price_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.real_hand_price,
                                         F32List)

    ### 下单
    #### 30天-90天
    middle_order_cat3_id_list = fetch_list_within_time(context.timestamp - 30 * 3600 * 24, 60 * 3600 * 24,
                                                         order_cat3_id_list, order_timestamp_list, UI32List)
    middle_order_brand_id_list = fetch_list_within_time(context.timestamp - 30 * 3600 * 24, 60 * 3600 * 24,
                                                          order_brand_id_list, order_timestamp_list, UI32List)
    middle_order_price_list = fetch_list_within_time(context.timestamp - 30 * 3600 * 24, 60 * 3600 * 24,
                                                       order_price_list, order_timestamp_list, F32List)

    #### 2天-30天
    short_order_cat3_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                      order_cat3_id_list, order_timestamp_list, UI32List)
    short_order_brand_id_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                         order_brand_id_list, order_timestamp_list, UI32List)
    short_order_price_list = fetch_list_within_time(context.timestamp - 2 * 3600 * 24, 28 * 3600 * 24,
                                                    order_price_list, order_timestamp_list, F32List)
    #### 2天内
    rt_order_cat3_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.ct3_id, UI32List)
    rt_order_brand_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.brand_id,
                                            UI32List)
    rt_order_price_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.real_hand_price,
                                         F32List)

    # 价格序列,注意不要填充

    # 点击价格序列

    short_click_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, short_click_price_list,
                                                                             short_click_cat3_id_list)
    short_click_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                           short_click_price_list,
                                                                                           short_click_cat3_id_list,
                                                                                           short_click_brand_id_list,
                                                                                          )


    middle_click_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, middle_click_price_list,
                                                                              middle_click_cat3_id_list)
    middle_click_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                            middle_click_price_list,
                                                                                            middle_click_cat3_id_list,
                                                                                            middle_click_brand_id_list,
                                                                                        )


    rt_click_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, rt_click_price_list,
                                                                              rt_click_cat3_id_list)
    rt_click_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                            rt_click_price_list,
                                                                                            rt_click_cat3_id_list,
                                                                                            rt_click_brand_id_list,
                                                                                        )

    #加购价格序列
    short_addcart_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, short_addcart_price_list,
                                                                               short_addcart_cat3_id_list)

    short_cart_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                          short_addcart_price_list,
                                                                                          short_addcart_cat3_id_list,
                                                                                          short_addcart_brand_id_list,
                                                                                        )


    middle_addcart_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, middle_addcart_price_list,
                                                                                middle_addcart_cat3_id_list)

    middle_cart_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                           middle_addcart_price_list,
                                                                                           middle_addcart_cat3_id_list,
                                                                                           middle_addcart_brand_id_list,
                                                                                          )


    rt_addcart_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, rt_addcart_price_list,
                                                                                rt_addcart_cat3_id_list)

    rt_cart_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                           rt_addcart_price_list,
                                                                                           rt_addcart_cat3_id_list,
                                                                                           rt_addcart_brand_id_list)


    # 下单
    short_order_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, short_order_price_list,
                                                                               short_order_cat3_id_list,)
    short_order_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                            short_order_price_list,
                                                                                            short_order_cat3_id_list,
                                                                                            short_order_brand_id_list,)


    middle_order_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, middle_order_price_list,
                                                                                middle_order_cat3_id_list)
    middle_order_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                           middle_order_price_list,
                                                                                           middle_order_cat3_id_list,
                                                                                           middle_order_brand_id_list)


    rt_order_same_cat3_price_list = sparse_hard_search_from_cat3_to_price(item.cat3_id, rt_order_price_list,
                                                                            rt_order_cat3_id_list)
    rt_order_same_cat3_brand_price_list = sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
                                                                                            rt_order_price_list,
                                                                                            rt_order_cat3_id_list,
                                                                                            rt_order_brand_id_list
                                                                                    )



    ## 序列价格 平均值、最大值、最小值

    solid_short_order_same_cat3_price_list = get_solid_price_list(short_order_same_cat3_price_list,
                                                                    price_threshold=5)
    solid_short_order_same_cat3_brand_price_list = get_solid_price_list(short_order_same_cat3_brand_price_list,
                                                                       price_threshold=5)

    solid_middle_order_same_cat3_price_list = get_solid_price_list(middle_order_same_cat3_price_list,
                                                                     price_threshold=5)
    solid_middle_order_same_cat3_brand_price_list = get_solid_price_list(middle_order_same_cat3_brand_price_list,
                                                                        price_threshold=5 )

    solid_rt_order_same_cat3_price_list = get_solid_price_list(rt_order_same_cat3_price_list, price_threshold=5,
                                                                 )
    solid_rt_order_same_cat3_brand_price_list = get_solid_price_list(rt_order_same_cat3_brand_price_list,
                                                                    price_threshold=5 )


    solid_short_addcart_same_cat3_price_list = get_solid_price_list(short_addcart_same_cat3_price_list, price_threshold=5 )
    solid_short_cart_same_cat3_brand_price_list = get_solid_price_list(short_cart_same_cat3_brand_price_list,
                                                                       price_threshold=5 )

    solid_middle_addcart_same_cat3_price_list = get_solid_price_list(middle_addcart_same_cat3_price_list,
                                                                     price_threshold=5 )
    solid_middle_cart_same_cat3_brand_price_list = get_solid_price_list(middle_cart_same_cat3_brand_price_list,
                                                                        price_threshold=5 )

    solid_rt_addcart_same_cat3_price_list = get_solid_price_list(rt_addcart_same_cat3_price_list, price_threshold=5 )
    solid_rt_cart_same_cat3_brand_price_list = get_solid_price_list(rt_cart_same_cat3_brand_price_list,
                                                                       price_threshold=5 )



    solid_middle_click_same_cat3_price_list = get_solid_price_list(middle_click_same_cat3_price_list, price_threshold=5 )
    solid_middle_click_same_cat3_brand_price_list = get_solid_price_list(middle_click_same_cat3_brand_price_list,
                                                                         price_threshold=5 )

    solid_short_click_same_cat3_price_list = get_solid_price_list(short_click_same_cat3_price_list, price_threshold=5
                                                                 )
    solid_short_click_same_cat3_brand_price_list = get_solid_price_list(short_click_same_cat3_brand_price_list, price_threshold=5 )

    solid_rt_click_same_cat3_price_list = get_solid_price_list(rt_click_same_cat3_price_list, price_threshold=5,
                                                                )
    solid_rt_click_same_cat3_brand_price_list = get_solid_price_list(rt_click_same_cat3_brand_price_list,
                                                                        price_threshold=5 )

    # 同品类历史统计值
    rt_click_same_cat3_price_min = min_value(solid_rt_click_same_cat3_price_list, goods_now_price)
    rt_click_same_cat3_price_max = max_value(solid_rt_click_same_cat3_price_list, goods_now_price)
    rt_click_same_cat3_price_avg = get_solid_avg_price(solid_rt_click_same_cat3_price_list, goods_now_price)
    rt_click_same_cat3_price_variance = get_solid_variance_price(
        solid_rt_click_same_cat3_price_list, rt_click_same_cat3_price_avg, goods_now_price)

    short_click_same_cat3_price_min = min_value(solid_short_click_same_cat3_price_list, goods_now_price)
    short_click_same_cat3_price_max = max_value(solid_short_click_same_cat3_price_list, goods_now_price)
    short_click_same_cat3_price_avg = get_solid_avg_price(solid_short_click_same_cat3_price_list, goods_now_price)
    short_click_same_cat3_price_variance = get_solid_variance_price(
        solid_short_click_same_cat3_price_list, short_click_same_cat3_price_avg, goods_now_price)

    middle_click_same_cat3_price_min = min_value(solid_middle_click_same_cat3_price_list, goods_now_price)
    middle_click_same_cat3_price_max = max_value(solid_middle_click_same_cat3_price_list, goods_now_price)
    middle_click_same_cat3_price_avg = get_solid_avg_price(solid_middle_click_same_cat3_price_list, goods_now_price)
    middle_click_same_cat3_price_variance = get_solid_variance_price(
        solid_middle_click_same_cat3_price_list, middle_click_same_cat3_price_avg, goods_now_price)

    middle_addcart_same_cat3_price_min = min_value(solid_middle_addcart_same_cat3_price_list, goods_now_price)
    middle_addcart_same_cat3_price_max = max_value(solid_middle_addcart_same_cat3_price_list, goods_now_price)
    middle_addcart_same_cat3_price_avg = get_solid_avg_price(solid_middle_addcart_same_cat3_price_list,
                                                             goods_now_price)
    middle_addcart_same_cat3_price_variance = get_solid_variance_price(
        solid_middle_addcart_same_cat3_price_list, middle_addcart_same_cat3_price_avg, goods_now_price)

    short_addcart_same_cat3_price_min = min_value(solid_short_addcart_same_cat3_price_list, goods_now_price)
    short_addcart_same_cat3_price_max = max_value(solid_short_addcart_same_cat3_price_list, goods_now_price)
    short_addcart_same_cat3_price_avg = get_solid_avg_price(solid_short_addcart_same_cat3_price_list, goods_now_price)
    short_addcart_same_cat3_price_variance = get_solid_variance_price(
        solid_short_addcart_same_cat3_price_list, short_addcart_same_cat3_price_avg, goods_now_price)

    rt_addcart_same_cat3_price_min = min_value(solid_rt_addcart_same_cat3_price_list, goods_now_price)
    rt_addcart_same_cat3_price_max = max_value(solid_rt_addcart_same_cat3_price_list, goods_now_price)
    rt_addcart_same_cat3_price_avg = get_solid_avg_price(solid_rt_addcart_same_cat3_price_list, goods_now_price)
    rt_addcart_same_cat3_price_variance = get_solid_variance_price(
        solid_rt_addcart_same_cat3_price_list, rt_addcart_same_cat3_price_avg, goods_now_price)

    middle_order_same_cat3_price_min = min_value(solid_middle_order_same_cat3_price_list, goods_now_price)
    middle_order_same_cat3_price_max = max_value(solid_middle_order_same_cat3_price_list, goods_now_price)
    middle_order_same_cat3_price_avg = get_solid_avg_price(solid_middle_order_same_cat3_price_list,
                                                             goods_now_price)
    middle_order_same_cat3_price_variance = get_solid_variance_price(
        solid_middle_order_same_cat3_price_list, middle_order_same_cat3_price_avg, goods_now_price)

    short_order_same_cat3_price_min = min_value(solid_short_order_same_cat3_price_list, goods_now_price)
    short_order_same_cat3_price_max = max_value(solid_short_order_same_cat3_price_list, goods_now_price)
    short_order_same_cat3_price_avg = get_solid_avg_price(solid_short_order_same_cat3_price_list, goods_now_price)
    short_order_same_cat3_price_variance = get_solid_variance_price(
        solid_short_order_same_cat3_price_list, short_order_same_cat3_price_avg, goods_now_price)

    rt_order_same_cat3_price_min = min_value(solid_rt_order_same_cat3_price_list, goods_now_price)
    rt_order_same_cat3_price_max = max_value(solid_rt_order_same_cat3_price_list, goods_now_price)
    rt_order_same_cat3_price_avg = get_solid_avg_price(solid_rt_order_same_cat3_price_list, goods_now_price)
    rt_order_same_cat3_price_variance = get_solid_variance_price(
        solid_rt_order_same_cat3_price_list, rt_order_same_cat3_price_avg, goods_now_price)

    # 同品牌品类历史统计值
    rt_click_same_cat3_brand_price_min = min_value(solid_rt_click_same_cat3_brand_price_list, goods_now_price)
    rt_click_same_cat3_brand_price_max = max_value(solid_rt_click_same_cat3_brand_price_list, goods_now_price)
    rt_click_same_cat3_brand_price_avg = get_solid_avg_price(solid_rt_click_same_cat3_brand_price_list,
                                                                goods_now_price)
    rt_click_same_cat3_brand_price_variance = get_solid_variance_price(solid_rt_click_same_cat3_brand_price_list,
                                                                       rt_click_same_cat3_brand_price_avg,
                                                                       goods_now_price)

    short_click_same_cat3_brand_price_min = min_value(solid_short_click_same_cat3_brand_price_list, goods_now_price)
    short_click_same_cat3_brand_price_max = max_value(solid_short_click_same_cat3_brand_price_list, goods_now_price)
    short_click_same_cat3_brand_price_avg = get_solid_avg_price(solid_short_click_same_cat3_brand_price_list, goods_now_price)
    short_click_same_cat3_brand_price_variance = get_solid_variance_price(solid_short_click_same_cat3_brand_price_list,
                                                         short_click_same_cat3_brand_price_avg, goods_now_price)

    middle_click_same_cat3_brand_price_min = min_value(solid_middle_click_same_cat3_brand_price_list, goods_now_price)
    middle_click_same_cat3_brand_price_max = max_value(solid_middle_click_same_cat3_brand_price_list, goods_now_price)
    middle_click_same_cat3_brand_price_avg = get_solid_avg_price(solid_middle_click_same_cat3_brand_price_list, goods_now_price)
    middle_click_same_cat3_brand_price_variance = get_solid_variance_price(solid_middle_click_same_cat3_brand_price_list,
                                        middle_click_same_cat3_brand_price_avg, goods_now_price)

    middle_addcart_same_cat3_brand_price_min = min_value(solid_middle_cart_same_cat3_brand_price_list, goods_now_price)
    middle_addcart_same_cat3_brand_price_max = max_value(solid_middle_cart_same_cat3_brand_price_list, goods_now_price)
    middle_addcart_same_cat3_brand_price_avg = get_solid_avg_price(solid_middle_cart_same_cat3_brand_price_list, goods_now_price)
    middle_addcart_same_cat3_brand_price_variance = get_solid_variance_price(solid_middle_cart_same_cat3_brand_price_list,
                                             middle_addcart_same_cat3_brand_price_avg, goods_now_price)

    short_addcart_same_cat3_brand_price_min = min_value(solid_short_cart_same_cat3_brand_price_list, goods_now_price)
    short_addcart_same_cat3_brand_price_max = max_value(solid_short_cart_same_cat3_brand_price_list, goods_now_price)
    short_addcart_same_cat3_brand_price_avg = get_solid_avg_price(solid_short_cart_same_cat3_brand_price_list, goods_now_price)
    short_addcart_same_cat3_brand_price_variance = get_solid_variance_price(
        solid_short_cart_same_cat3_brand_price_list,short_addcart_same_cat3_brand_price_avg,goods_now_price)

    rt_addcart_same_cat3_brand_price_min = min_value(solid_rt_cart_same_cat3_brand_price_list, goods_now_price)
    rt_addcart_same_cat3_brand_price_max = max_value(solid_rt_cart_same_cat3_brand_price_list, goods_now_price)
    rt_addcart_same_cat3_brand_price_avg = get_solid_avg_price(solid_rt_cart_same_cat3_brand_price_list, goods_now_price)
    rt_addcart_same_cat3_brand_price_variance = get_solid_variance_price(
        solid_rt_cart_same_cat3_brand_price_list, rt_addcart_same_cat3_brand_price_avg, goods_now_price)

    middle_order_same_cat3_brand_price_min = min_value(solid_middle_order_same_cat3_brand_price_list, goods_now_price)
    middle_order_same_cat3_brand_price_max = max_value(solid_middle_order_same_cat3_brand_price_list, goods_now_price)
    middle_order_same_cat3_brand_price_avg = get_solid_avg_price(solid_middle_order_same_cat3_brand_price_list, goods_now_price)
    middle_order_same_cat3_brand_price_variance = get_solid_variance_price(
        solid_middle_order_same_cat3_brand_price_list, middle_order_same_cat3_brand_price_avg, goods_now_price)

    short_order_same_cat3_brand_price_min = min_value(solid_short_order_same_cat3_brand_price_list, goods_now_price)
    short_order_same_cat3_brand_price_max = max_value(solid_short_order_same_cat3_brand_price_list, goods_now_price)
    short_order_same_cat3_brand_price_avg = get_solid_avg_price(solid_short_order_same_cat3_brand_price_list, goods_now_price)
    short_order_same_cat3_brand_price_variance = get_solid_variance_price(
        solid_short_order_same_cat3_brand_price_list, short_order_same_cat3_brand_price_avg, goods_now_price)

    rt_order_same_cat3_brand_price_min = min_value(solid_rt_order_same_cat3_brand_price_list, goods_now_price)
    rt_order_same_cat3_brand_price_max = max_value(solid_rt_order_same_cat3_brand_price_list, goods_now_price)
    rt_order_same_cat3_brand_price_avg = get_solid_avg_price(solid_rt_order_same_cat3_brand_price_list, goods_now_price)
    rt_order_same_cat3_brand_price_variance = get_solid_variance_price(
        solid_rt_order_same_cat3_brand_price_list, rt_order_same_cat3_brand_price_avg, goods_now_price)

    # 历史平均值比价
     # 同cat3同brand
    short_click_same_cat3_brand_price_avg_divided = short_click_same_cat3_brand_price_avg / (goods_now_price + 1) * 1.0
    middle_click_same_cat3_brand_price_avg_divided = middle_click_same_cat3_brand_price_avg / (
                goods_now_price + 1) * 1.0
    rt_click_same_cat3_brand_price_avg_divided = rt_click_same_cat3_brand_price_avg / (goods_now_price + 1) * 1.0
    # long_click_same_cat3_brand_price_avg_divided = (middle_click_same_cat3_brand_price_avg+short_click_same_cat3_brand_price_avg)/2

    short_addcart_same_cat3_brand_price_avg_divided = short_addcart_same_cat3_brand_price_avg / (
                goods_now_price + 1) * 1.0
    middle_addcart_same_cat3_brand_price_avg_divided = middle_addcart_same_cat3_brand_price_avg / (
                goods_now_price + 1) * 1.0
    rt_addcart_same_cat3_brand_price_avg_divided = rt_addcart_same_cat3_brand_price_avg / (
                goods_now_price + 1) * 1.0
    short_order_same_cat3_brand_price_avg_divided = short_order_same_cat3_brand_price_avg / (
            goods_now_price + 1) * 1.0
    middle_order_same_cat3_brand_price_avg_divided = middle_order_same_cat3_brand_price_avg / (
            goods_now_price + 1) * 1.0
    rt_order_same_cat3_brand_price_avg_divided = rt_order_same_cat3_brand_price_avg / (
            goods_now_price + 1) * 1.0
    # 同cat3
    short_click_same_cat3_price_avg_divided = short_click_same_cat3_price_avg / (goods_now_price+1) * 1.0
    middle_click_same_cat3_price_avg_divided = middle_click_same_cat3_price_avg / (goods_now_price+1) * 1.0
    rt_click_same_cat3_price_avg_divided = rt_click_same_cat3_price_avg / (goods_now_price+1) * 1.0

    rt_addcart_same_cat3_price_avg_divided = rt_addcart_same_cat3_price_avg / (goods_now_price+1) * 1.0
    short_addcart_same_cat3_price_avg_divided = short_addcart_same_cat3_price_avg / (goods_now_price+1) * 1.0
    middle_addcart_same_cat3_price_avg_divided = middle_addcart_same_cat3_price_avg / (goods_now_price+1) * 1.0

    rt_order_same_cat3_price_avg_divided = rt_order_same_cat3_price_avg / (goods_now_price+1) * 1.0
    short_order_same_cat3_price_avg_divided = short_order_same_cat3_price_avg / (goods_now_price+1) * 1.0
    middle_order_same_cat3_price_avg_divided = middle_order_same_cat3_price_avg / (goods_now_price+1) * 1.0

    # 当前价格与历史序列min max比价

    # 同品类同品牌
    cat3_brand_price_short_click_status = UI64.variable(0)
    cat3_brand_price_short_click_status = case_when(
        (
            short_click_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_short_click_status.set(0),
        ),
        (
            logical_and(short_click_same_cat3_brand_price_min <= goods_now_price,
                        short_click_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_short_click_status.set(1),
        ),
        (
            short_click_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_short_click_status.set(2),
        ),
        default=lambda: cat3_brand_price_short_click_status.set(-1),
    )

    cat3_brand_price_middle_click_status = UI64.variable(0)
    cat3_brand_price_middle_click_status = case_when(
        (
            middle_click_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_middle_click_status.set(0),
        ),
        (
            logical_and(middle_click_same_cat3_brand_price_min <= goods_now_price,
                        middle_click_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_middle_click_status.set(1),
        ),
        (
            middle_click_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_middle_click_status.set(2),
        ),
        default=lambda: cat3_brand_price_middle_click_status.set(-1),
    )
    cat3_brand_price_rt_click_status = UI64.variable(0)
    cat3_brand_price_rt_click_status = case_when(
        (
            rt_click_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_rt_click_status.set(0),
        ),
        (
            logical_and(rt_click_same_cat3_brand_price_min <= goods_now_price,
                        rt_click_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_rt_click_status.set(1),
        ),
        (
            rt_click_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_rt_click_status.set(2),
        ),
        default=lambda: cat3_brand_price_rt_click_status.set(-1),
    )

    cat3_brand_price_middle_addcart_status = UI64.variable(0)
    cat3_brand_price_middle_addcart_status = case_when(
        (
            middle_cart_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_middle_addcart_status.set(0),
        ),
        (
            logical_and(middle_addcart_same_cat3_brand_price_min <= goods_now_price,
                        middle_addcart_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_middle_addcart_status.set(1),
        ),
        (
            middle_addcart_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_middle_addcart_status.set(2),
        ),
        default=lambda: cat3_brand_price_middle_addcart_status.set(-1),
    )

    cat3_brand_price_short_addcart_status = UI64.variable(0)
    cat3_brand_price_short_addcart_status = case_when(
        (
            short_cart_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_short_addcart_status.set(0),
        ),
        (
            logical_and(short_addcart_same_cat3_brand_price_min <= goods_now_price,
                        short_addcart_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_short_addcart_status.set(1),
        ),
        (
            short_addcart_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_short_addcart_status.set(2),
        ),
        default=lambda: cat3_brand_price_short_addcart_status.set(-1),
    )
    cat3_brand_price_rt_addcart_status = UI64.variable(0)
    cat3_brand_price_rt_addcart_status = case_when(
        (
            rt_cart_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_rt_addcart_status.set(0),
        ),
        (
            logical_and(rt_addcart_same_cat3_brand_price_min <= goods_now_price,
                        rt_addcart_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_rt_addcart_status.set(1),
        ),
        (
            rt_addcart_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_rt_addcart_status.set(2),
        ),
        default=lambda: cat3_brand_price_rt_addcart_status.set(-1),
    )

    cat3_brand_price_middle_order_status = UI64.variable(0)
    cat3_brand_price_middle_order_status = case_when(
        (
            middle_cart_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_middle_order_status.set(0),
        ),
        (
            logical_and(middle_order_same_cat3_brand_price_min <= goods_now_price,
                        middle_order_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_middle_order_status.set(1),
        ),
        (
            middle_order_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_middle_order_status.set(2),
        ),
        default=lambda: cat3_brand_price_middle_order_status.set(-1),
    )

    cat3_brand_price_short_order_status = UI64.variable(0)
    cat3_brand_price_short_order_status = case_when(
        (
            short_cart_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_short_order_status.set(0),
        ),
        (
            logical_and(short_order_same_cat3_brand_price_min <= goods_now_price,
                        short_order_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_short_order_status.set(1),
        ),
        (
            short_order_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_short_order_status.set(2),
        ),
        default=lambda: cat3_brand_price_short_order_status.set(-1),
    )
    cat3_brand_price_rt_order_status = UI64.variable(0)
    cat3_brand_price_rt_order_status = case_when(
        (
            rt_cart_same_cat3_brand_price_list.size() <= 0,
            lambda: cat3_brand_price_rt_order_status.set(0),
        ),
        (
            logical_and(rt_order_same_cat3_brand_price_min <= goods_now_price,
                        rt_order_same_cat3_brand_price_max >= goods_now_price),
            lambda: cat3_brand_price_rt_order_status.set(1),
        ),
        (
            rt_order_same_cat3_brand_price_min > goods_now_price,
            lambda: cat3_brand_price_rt_order_status.set(2),
        ),
        default=lambda: cat3_brand_price_rt_order_status.set(-1),
    )

    # 同品类
    cat3_price_short_click_status = UI64.variable(0)
    cat3_price_short_click_status = case_when(
        (
            short_click_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_short_click_status.set(0),
        ),
        (
            logical_and(short_click_same_cat3_price_min <= goods_now_price,
                        short_click_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_short_click_status.set(1),
        ),
        (
            short_click_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_short_click_status.set(2),
        ),
        default=lambda: cat3_price_short_click_status.set(-1),
    )

    cat3_price_middle_click_status = UI64.variable(0)
    cat3_price_middle_click_status = case_when(
        (
            middle_click_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_middle_click_status.set(0),
        ),
        (
            logical_and(middle_click_same_cat3_price_min <= goods_now_price,
                        middle_click_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_middle_click_status.set(1),
        ),
        (
            middle_click_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_middle_click_status.set(2),
        ),
        default=lambda: cat3_price_middle_click_status.set(-1),
    )
    cat3_price_rt_click_status = UI64.variable(0)
    cat3_price_rt_click_status = case_when(
        (
            rt_click_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_rt_click_status.set(0),
        ),
        (
            logical_and(rt_click_same_cat3_price_min <= goods_now_price,
                        rt_click_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_rt_click_status.set(1),
        ),
        (
            rt_click_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_rt_click_status.set(2),
        ),
        default=lambda: cat3_price_rt_click_status.set(-1),
    )

    cat3_price_middle_addcart_status = UI64.variable(0)
    cat3_price_middle_addcart_status = case_when(
        (
            middle_addcart_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_middle_addcart_status.set(0),
        ),
        (
            logical_and(middle_addcart_same_cat3_price_min <= goods_now_price,
                        middle_addcart_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_middle_addcart_status.set(1),
        ),
        (
            middle_addcart_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_middle_addcart_status.set(2),
        ),
        default=lambda: cat3_price_middle_addcart_status.set(-1),
    )

    cat3_price_short_addcart_status = UI64.variable(0)
    cat3_price_short_addcart_status = case_when(
        (
            short_addcart_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_short_addcart_status.set(0),
        ),
        (
            logical_and(short_addcart_same_cat3_price_min <= goods_now_price,
                        short_addcart_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_short_addcart_status.set(1),
        ),
        (
            short_addcart_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_short_addcart_status.set(2),
        ),
        default=lambda: cat3_price_short_addcart_status.set(-1),
    )
    cat3_price_rt_addcart_status = UI64.variable(0)
    cat3_price_rt_addcart_status = case_when(
        (
            rt_addcart_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_rt_addcart_status.set(0),
        ),
        (
            logical_and(rt_addcart_same_cat3_price_min <= goods_now_price,
                        rt_addcart_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_rt_addcart_status.set(1),
        ),
        (
            rt_addcart_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_rt_addcart_status.set(2),
        ),
        default=lambda: cat3_price_rt_addcart_status.set(-1),
    )

    cat3_price_middle_order_status = UI64.variable(0)
    cat3_price_middle_order_status = case_when(
        (
            middle_order_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_middle_order_status.set(0),
        ),
        (
            logical_and(middle_order_same_cat3_price_min <= goods_now_price,
                        middle_order_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_middle_order_status.set(1),
        ),
        (
            middle_order_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_middle_order_status.set(2),
        ),
        default=lambda: cat3_price_middle_order_status.set(-1),
    )

    cat3_price_short_order_status = UI64.variable(0)
    cat3_price_short_order_status = case_when(
        (
            short_order_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_short_order_status.set(0),
        ),
        (
            logical_and(short_order_same_cat3_price_min <= goods_now_price,
                        short_order_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_short_order_status.set(1),
        ),
        (
            short_order_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_short_order_status.set(2),
        ),
        default=lambda: cat3_price_short_order_status.set(-1),
    )
    cat3_price_rt_order_status = UI64.variable(0)
    cat3_price_rt_order_status = case_when(
        (
            rt_order_same_cat3_price_list.size() <= 0,
            lambda: cat3_price_rt_order_status.set(0),
        ),
        (
            logical_and(rt_order_same_cat3_price_min <= goods_now_price,
                        rt_order_same_cat3_price_max >= goods_now_price),
            lambda: cat3_price_rt_order_status.set(1),
        ),
        (
            rt_order_same_cat3_price_min > goods_now_price,
            lambda: cat3_price_rt_order_status.set(2),
        ),
        default=lambda: cat3_price_rt_order_status.set(-1),
    )

    # 价格段序列
    short_click_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,short_click_same_cat3_price_list)
    middle_click_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                  middle_click_same_cat3_price_list)
    rt_click_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                  rt_click_same_cat3_price_list)

    short_addcart_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                  short_addcart_same_cat3_price_list)
    rt_addcart_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                    rt_addcart_same_cat3_price_list)
    middle_addcart_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                    middle_addcart_same_cat3_price_list)

    short_order_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                    short_order_same_cat3_price_list)
    middle_order_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                     middle_order_same_cat3_price_list)
    rt_order_same_cat3_price_level_list = get_price_level_list(item_price.cat3_price_level,
                                                                   rt_order_same_cat3_price_list)

    short_click_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                                  short_click_same_cat3_price_list)
    middle_click_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                                   middle_click_same_cat3_price_list)
    rt_click_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                               rt_click_same_cat3_price_list)
    short_addcart_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                                    short_addcart_same_cat3_price_list)
    rt_addcart_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                                 rt_addcart_same_cat3_price_list)
    middle_addcart_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                                     middle_addcart_same_cat3_price_list)

    short_order_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                                  short_order_same_cat3_price_list)
    middle_order_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                                   middle_order_same_cat3_price_list)
    rt_order_same_cat3_brand_price_level_list = get_price_level_list(item_price.cat3_brand_price_level,
                                                               rt_order_same_cat3_price_list)



    ## 用户价格段次数
    long_click_same_cat3_price_level_cnt = get_long_price_level_cnt(
        short_click_same_cat3_price_level_list.extend(middle_click_same_cat3_price_level_list),
                                                                    item_price.cat3_price_level)
    rt_click_same_cat3_price_level_cnt = get_long_price_level_cnt(rt_click_same_cat3_price_level_list,
                                                                item_price.cat3_price_level)
    long_addcart_same_cat3_price_level_cnt = get_long_price_level_cnt(
        short_addcart_same_cat3_price_level_list.extend(middle_addcart_same_cat3_price_level_list),
                                                                    item_price.cat3_price_level)
    rt_addcart_same_cat3_price_level_cnt = get_long_price_level_cnt(rt_addcart_same_cat3_price_level_list,
                                                                item_price.cat3_price_level)

    long_order_same_cat3_price_level_cnt = get_long_price_level_cnt(
        short_order_same_cat3_price_level_list.extend(middle_order_same_cat3_price_level_list),
                                                                      item_price.cat3_price_level)
    rt_order_same_cat3_price_level_cnt = get_long_price_level_cnt(rt_order_same_cat3_price_level_list,
                                                                  item_price.cat3_price_level)


    ## 用户是否看过当前商品
    click_item_cnt, addcart_item_cnt= get_clk_add_target_item_cnt(
        fetch_seq(user_rt.user_click_item.item_info, lambda x: x.goods_id, UI64List),
        fetch_seq(user_rt.user_add_cart_item.item_info, lambda x:x.goods_id, UI64List),
        item.goods_id
    )
    #长期
    click_item_cnt_long, addcart_item_cnt_long = get_clk_add_target_item_cnt(
        fetch_seq(user_v2.seq_click_v2, lambda x: x.goods_id, UI64List),
        fetch_seq(user_v2.seq_cart_v2, lambda x: x.goods_id, UI64List),
        item.goods_id
    )

    ## 用户最近一次看到当前商品的价格
    user_item_click_price_list = fetch_seq_in_cond(item.goods_id,  user_rt.user_click_item.item_info,
                                                    lambda x: x.goods_id,
                                                    lambda x: x.real_hand_price,
                                                    F32List)
    user_item_addcart_price_list = fetch_seq_in_cond(item.goods_id, user_rt.user_click_item.item_info,
                                                 lambda x: x.goods_id,
                                                 lambda x: x.real_hand_price,
                                                 F32List)

    target_item_click_price_last = F32.variable(0.0)
    target_item_click_price_last = cond(
        user_item_click_price_list.size()>0,
        cond_true= lambda : target_item_click_price_last.set(user_item_click_price_list[-1]),
        cond_false= lambda : target_item_click_price_last.set(goods_now_price)
    )

    target_item_addcart_price_last = F32.variable(0.0)
    target_item_addcart_price_last= cond(
        user_item_addcart_price_list.size()>0,
        cond_true= lambda : target_item_addcart_price_last.set(user_item_addcart_price_list[-1]),
        cond_false= lambda : target_item_addcart_price_last.set(goods_now_price)
    )
    cur_time = cast(timestamp2str(context.timestamp, "%Y%m%d%H"), I64)
    get_current_price = item_rt.around_12_hour_price.get(cur_time)

    price_divide_bucket=[0.4, 0.6, 0.8, 0.85, 0.9, 0.92, 0.95, 0.98, 1, 1.0000001, 1.02, 1.05, 1.10, 1.15, 1.2]
    variance_bucket=[-500, -300, -100, -50, -30, -20, -10, -5, -1, 0, 1, 5, 10, 20, 30, 50, 100, 200, 500 ]

    price_level_cnt_bucket = [0, 3, 5, 8, 10, 15, 20, 30, 50, 100]
    rt_price_level_cnt_bucket = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20]

    target_show_cnt_bucket = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20]
    user_price_fe={

    ## 原始价格序列
    "sparse_seq_same_cat3_short_click_price": sparse_seq(short_click_same_cat3_price_list,3001,fixed_length=50),
    "sparse_seq_same_cat3_middle_click_price": sparse_seq(middle_click_same_cat3_price_list,3001,fixed_length=50),
    "sparse_seq_same_cat3_rt_click_price": sparse_seq(rt_click_same_cat3_price_list,3001,fixed_length=50),

    "sparse_seq_same_cat3_short_addcart_price": sparse_seq(short_addcart_same_cat3_price_list,3001,fixed_length=50),
    "sparse_seq_same_cat3_middle_addcart_price": sparse_seq(middle_addcart_same_cat3_price_list,3001,fixed_length=50),
    "sparse_seq_same_cat3_rt_addcart_price": sparse_seq(rt_addcart_same_cat3_price_list,3001,fixed_length=50),

    "sparse_seq_same_cat3_short_order_price": sparse_seq(short_order_same_cat3_price_list,3001,fixed_length=50),
    "sparse_seq_same_cat3_middle_order_price": sparse_seq(middle_order_same_cat3_price_list,3001,fixed_length=50),
    "sparse_seq_same_cat3_rt_order_price": sparse_seq(rt_order_same_cat3_price_list,3001,fixed_length=50),

    "sparse_seq_same_cat3_brand_short_click_price": sparse_seq(short_click_same_cat3_brand_price_list,
                                                               3001,fixed_length=50),
    "sparse_seq_same_cat3_brand_rt_click_price": sparse_seq(rt_click_same_cat3_brand_price_list,
                                                                   3001, fixed_length=50),
    "sparse_seq_same_cat3_brand_middle_click_price": sparse_seq(middle_click_same_cat3_brand_price_list,
                                                                   3001, fixed_length=50),

    "sparse_seq_same_cat3_brand_short_addcart_price": sparse_seq(short_cart_same_cat3_brand_price_list,
                                                                   3001, fixed_length=50),
    "sparse_seq_same_cat3_brand_rt_addcart_price": sparse_seq(rt_cart_same_cat3_brand_price_list,
                                                                 3001, fixed_length=50),
    "sparse_seq_same_cat3_brand_middle_addcart_price": sparse_seq(middle_cart_same_cat3_brand_price_list,
                                                                  3001, fixed_length=50),

    "sparse_seq_same_cat3_brand_short_order_price": sparse_seq(short_order_same_cat3_brand_price_list,
                                                                 3001, fixed_length=50),
    "sparse_seq_same_cat3_brand_rt_order_price": sparse_seq(rt_order_same_cat3_brand_price_list,
                                                                 3001, fixed_length=50),
    "sparse_seq_same_cat3_brand_middle_order_price": sparse_seq(middle_order_same_cat3_brand_price_list,
                                                                 3001, fixed_length=50),


    ## 比价序列
    "sparse_seq_same_cat3_short_click_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                               goods_now_price, price_divide_bucket, short_click_cat3_id_list,
                                               short_click_price_list, col_id=3002, fixed_length=50,
                                                                            padding_default=F32.variable(0.0)),
    "sparse_seq_same_cat3_rt_click_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                       goods_now_price, price_divide_bucket, rt_click_cat3_id_list, rt_click_price_list,
                                                        col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_middle_click_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                        goods_now_price,price_divide_bucket,middle_click_cat3_id_list,
                                         middle_click_price_list,col_id=3002,fixed_length=50),

    "sparse_seq_same_cat3_short_addcart_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                         goods_now_price, price_divide_bucket, short_addcart_cat3_id_list,
                                         short_addcart_price_list, col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_rt_addcart_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                         goods_now_price, price_divide_bucket, rt_addcart_cat3_id_list,
                                         rt_addcart_price_list, col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_middle_addcart_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                         goods_now_price, price_divide_bucket, middle_addcart_cat3_id_list,
                                         middle_addcart_price_list, col_id=3002, fixed_length=50),

    "sparse_seq_same_cat3_short_order_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                         goods_now_price, price_divide_bucket, short_order_cat3_id_list,
                                         short_order_price_list, col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_rt_order_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                         goods_now_price, price_divide_bucket, rt_order_cat3_id_list,
                                         rt_order_price_list, col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_middle_order_pricediff": sparse_hard_search_from_cat3_to_pricediff(item.cat3_id,
                                         goods_now_price, price_divide_bucket, middle_order_cat3_id_list,
                                         middle_order_price_list, col_id=3002, fixed_length=50),


    "sparse_seq_same_cat3_brand_short_click_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id,item.brandsn,goods_now_price, price_divide_bucket,
            short_click_cat3_id_list, short_click_brand_id_list,short_click_price_list,
            col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_brand_rt_click_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id,item.brandsn,goods_now_price, price_divide_bucket,
            rt_click_cat3_id_list, rt_click_brand_id_list,rt_click_price_list,
            col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_brand_middle_click_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id, item.brandsn, goods_now_price, price_divide_bucket,
            middle_click_cat3_id_list, middle_click_brand_id_list, middle_click_price_list,
            col_id=3002, fixed_length=50),

    "sparse_seq_same_cat3_brand_rt_addcart_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id, item.brandsn, goods_now_price, price_divide_bucket,
            rt_addcart_cat3_id_list, rt_addcart_brand_id_list, rt_addcart_price_list,
            col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_brand_short_addcart_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id, item.brandsn, goods_now_price, price_divide_bucket,
            short_addcart_cat3_id_list, short_addcart_brand_id_list, short_addcart_price_list,
            col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_brand_middle_addcart_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id, item.brandsn, goods_now_price, price_divide_bucket,
            middle_addcart_cat3_id_list, middle_addcart_brand_id_list, middle_addcart_price_list,
            col_id=3002, fixed_length=50),

    "sparse_seq_same_cat3_brand_rt_order_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id, item.brandsn, goods_now_price, price_divide_bucket,
            rt_order_cat3_id_list, rt_order_brand_id_list, rt_order_price_list,
            col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_brand_short_order_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id, item.brandsn, goods_now_price, price_divide_bucket,
            short_order_cat3_id_list, short_order_brand_id_list, short_order_price_list,
            col_id=3002, fixed_length=50),
    "sparse_seq_same_cat3_brand_middle_order_pricediff": sparse_hard_search_from_cat3_brandid_to_pricediff(
            item.cat3_id, item.brandsn, goods_now_price, price_divide_bucket,
            middle_order_cat3_id_list, middle_order_brand_id_list, middle_order_price_list,
            col_id=3002, fixed_length=50),


    ##当前价格和用户历史min max对比
    "sparse_1801": sparse(cat3_brand_price_short_click_status, col_id=1801),
    "sparse_1802": sparse(cat3_brand_price_middle_click_status, col_id=1802),
    "sparse_1803": sparse(cat3_brand_price_rt_click_status, col_id=1803),

    "sparse_1804": sparse(cat3_brand_price_middle_addcart_status, col_id=1804),
    "sparse_1805": sparse(cat3_brand_price_short_addcart_status, col_id=1805),
    "sparse_1806": sparse(cat3_brand_price_rt_addcart_status, col_id=1806),

    "sparse_1807": sparse(cat3_brand_price_middle_order_status, col_id=1807),
    "sparse_1808": sparse(cat3_brand_price_short_order_status, col_id=1808),
    "sparse_1809": sparse(cat3_brand_price_rt_order_status, col_id=1809),

    "sparse_1810": sparse(cat3_price_middle_click_status, col_id=1810),
    "sparse_1811": sparse(cat3_price_short_click_status, col_id=1811),
    "sparse_1812": sparse(cat3_price_rt_click_status, col_id=1812),

    "sparse_1813": sparse(cat3_price_middle_addcart_status, col_id=1813),
    "sparse_1814": sparse(cat3_price_short_addcart_status, col_id=1814),
    "sparse_1815": sparse(cat3_price_rt_addcart_status, col_id=1815),

    "sparse_1816": sparse(cat3_price_middle_order_status, col_id=1816),
    "sparse_1817": sparse(cat3_price_short_order_status, col_id=1817),
    "sparse_1818": sparse(cat3_price_rt_order_status, col_id=1818),

    ##当前价格和用户历史同cat3同brand的价格avg对比
    "sparse_1819": sparse(segment(middle_click_same_cat3_brand_price_avg_divided, price_divide_bucket), col_id=1819),
    "sparse_1820": sparse(segment(short_click_same_cat3_brand_price_avg_divided, price_divide_bucket), col_id=1820),
    "sparse_1821": sparse(segment(rt_click_same_cat3_brand_price_avg_divided, price_divide_bucket), col_id=1821),

    "sparse_1822": sparse(segment(middle_addcart_same_cat3_brand_price_avg_divided, price_divide_bucket),
                          col_id=1822),
    "sparse_1823": sparse(segment(short_addcart_same_cat3_brand_price_avg_divided, price_divide_bucket), col_id=1823),
    "sparse_1824": sparse(segment(rt_addcart_same_cat3_brand_price_avg_divided, price_divide_bucket), col_id=1824),

    "sparse_1825": sparse(segment(middle_order_same_cat3_brand_price_avg_divided, price_divide_bucket),
                          col_id=1825),
    "sparse_1826": sparse(segment(short_order_same_cat3_brand_price_avg_divided, price_divide_bucket), col_id=1826),
    "sparse_1827": sparse(segment(rt_order_same_cat3_brand_price_avg_divided, price_divide_bucket), col_id=1827),

    # #当前价格和用户历史同cat3的价格avg对比
    "sparse_1841": sparse(segment(middle_click_same_cat3_price_avg_divided, price_divide_bucket),
                          col_id=1841),
    "sparse_1842": sparse(segment(short_click_same_cat3_price_avg_divided, price_divide_bucket), col_id=1842),
    "sparse_1843": sparse(segment(rt_click_same_cat3_price_avg_divided, price_divide_bucket), col_id=1843),

    "sparse_1844": sparse(segment(middle_addcart_same_cat3_price_avg_divided, price_divide_bucket),
                          col_id=1844),
    "sparse_1845": sparse(segment(short_addcart_same_cat3_price_avg_divided, price_divide_bucket),
                          col_id=1845),
    "sparse_1846": sparse(segment(rt_addcart_same_cat3_price_avg_divided, price_divide_bucket), col_id=1846),

    "sparse_1847": sparse(segment(middle_order_same_cat3_price_avg_divided, price_divide_bucket),
                          col_id=1847),
    "sparse_1848": sparse(segment(short_order_same_cat3_price_avg_divided, price_divide_bucket), col_id=1848),
    "sparse_1849": sparse(segment(rt_order_same_cat3_price_avg_divided, price_divide_bucket), col_id=1849),

    ## 用户历史价格方差值
        #同cat3
    "sparse_1828": sparse(item.cat3_id,
                          segment(middle_click_same_cat3_price_variance,variance_bucket, start = -1000000),col_id=1828),
    "sparse_1829": sparse(item.cat3_id,
                              segment(short_click_same_cat3_price_variance, variance_bucket, start = -1000000), col_id=1829),
    "sparse_1830": sparse(item.cat3_id,
                              segment(rt_click_same_cat3_price_variance, variance_bucket, start = -1000000), col_id=1830),

    "sparse_1831": sparse(item.cat3_id,
                          segment(middle_addcart_same_cat3_price_variance,variance_bucket, start = -1000000),col_id=1831),
    "sparse_1832": sparse(item.cat3_id,
                              segment(short_addcart_same_cat3_price_variance, variance_bucket, start = -1000000), col_id=1832),
    "sparse_1833": sparse(item.cat3_id,
                              segment(rt_addcart_same_cat3_price_variance, variance_bucket, start = -1000000), col_id=1833),

    "sparse_1834": sparse(item.cat3_id,
                          segment(middle_order_same_cat3_price_variance,variance_bucket, start = -1000000),col_id=1834),
    "sparse_1835": sparse(item.cat3_id,
                          segment(short_order_same_cat3_price_variance,variance_bucket, start = -1000000),col_id=1835),
    "sparse_1836": sparse(item.cat3_id,
                          segment(rt_order_same_cat3_price_variance,variance_bucket, start = -1000000),col_id=1836),

        # 同cat3同brand
    "sparse_1837": sparse(item.cat3_id,
                          segment(middle_click_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1837),
    "sparse_1838": sparse(item.cat3_id,
                          segment(short_click_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1838),
    "sparse_1839": sparse(item.cat3_id,
                          segment(rt_click_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1839),

    "sparse_1850": sparse(item.cat3_id, item.brandsn,
                              segment(short_addcart_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1850),
    "sparse_1851": sparse(item.cat3_id, item.brandsn,
                              segment(rt_addcart_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1851),
    "sparse_1852": sparse(item.cat3_id, item.brandsn,
                              segment(middle_addcart_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1852),


    "sparse_1853": sparse(item.cat3_id,
                          segment(middle_order_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1853),
    "sparse_1854": sparse(item.cat3_id, item.brandsn,
                          segment(short_order_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1854),
    "sparse_1855": sparse(item.cat3_id, item.brandsn,
                          segment(rt_order_same_cat3_brand_price_variance, variance_bucket, start = -1000000), col_id=1855),


    ## 用户的价格段序列
    "sparse_seq_short_click_same_cat3_price_level_list": sparse_seq(short_click_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_middle_click_same_cat3_price_level_list": sparse_seq(middle_click_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_rt_click_same_cat3_price_level_list": sparse_seq(rt_click_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_short_addcart_same_cat3_price_level_list": sparse_seq(short_addcart_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_middle_addcart_same_cat3_price_level_list": sparse_seq(middle_addcart_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_rt_addcart_same_cat3_price_level_list": sparse_seq(rt_addcart_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_middle_order_same_cat3_price_level_list": sparse_seq(middle_order_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_short_order_same_cat3_price_level_list": sparse_seq(short_order_same_cat3_price_level_list,3003,fixed_length=50),
    "sparse_seq_rt_order_same_cat3_price_level_list": sparse_seq(rt_order_same_cat3_price_level_list,3003,fixed_length=50),

    "sparse_seq_short_click_same_cat3_brand_price_level_list": sparse_seq(short_click_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_middle_click_same_cat3_brand_price_level_list": sparse_seq(middle_click_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_rt_click_same_cat3_brand_price_level_list": sparse_seq(rt_click_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_short_addcart_same_cat3_brand_price_level_list": sparse_seq(short_addcart_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_middle_addcart_same_cat3_brand_price_level_list": sparse_seq(middle_addcart_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_rt_addcart_same_cat3_brand_price_level_list": sparse_seq(rt_addcart_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_short_order_same_cat3_brand_price_level_list": sparse_seq(short_order_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_middle_order_same_cat3_brand_price_level_list": sparse_seq(middle_order_same_cat3_brand_price_level_list,3003,fixed_length=50),
    "sparse_seq_rt_order_same_cat3_brand_price_level_list": sparse_seq(rt_order_same_cat3_brand_price_level_list,3003,fixed_length=50),


    # 用户同cat3下的价格段次数统计
    "sparse_seq_long_click_same_cat3_price_level_cnt": sparse_seq(long_click_same_cat3_price_level_cnt,3004,fixed_length=50,
                                                                  field_func=lambda x:segment(x, price_level_cnt_bucket)),
    "sparse_seq_rt_click_same_cat3_price_level_cnt": sparse_seq(rt_click_same_cat3_price_level_cnt, 3004,
                                          fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),

    "sparse_seq_long_addcart_same_cat3_price_level_cnt": sparse_seq(long_addcart_same_cat3_price_level_cnt,3004,
                                           fixed_length=50, field_func=lambda x:segment(x, price_level_cnt_bucket)),
    "sparse_seq_rt_addcart_same_cat3_price_level_cnt": sparse_seq(rt_addcart_same_cat3_price_level_cnt, 3004,
                                          fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),
    "sparse_seq_long_order_same_cat3_price_level_cnt": sparse_seq(long_order_same_cat3_price_level_cnt,3004,fixed_length=50,
                                                                  field_func=lambda x:segment(x, price_level_cnt_bucket)),
    "sparse_seq_rt_order_same_cat3_price_level_cnt": sparse_seq(rt_order_same_cat3_price_level_cnt, 3004,
                                          fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),




    ## 用户是否看过当前商品
    "sparse_1856": sparse(segment(click_item_cnt, target_show_cnt_bucket), col_id=1856),
    "sparse_1857": sparse(segment(addcart_item_cnt, target_show_cnt_bucket), col_id=1857),

    "sparse_1858": sparse(segment(goods_now_price / target_item_click_price_last, price_divide_bucket),
                          segment(click_item_cnt, target_show_cnt_bucket),
                          col_id=1858),
    "sparse_1859": sparse(segment(goods_now_price / target_item_addcart_price_last, price_divide_bucket),
                              segment(addcart_item_cnt, target_show_cnt_bucket),
                              col_id=1859),





    # "cat3_brand_price_short_click_status": cat3_price_rt_click_status,
    # "cat3_brand_price_middle_click_status": cat3_price_middle_click_status,
    # "cat3_brand_price_rt_click_status": cat3_brand_price_rt_click_status,
    # "cat3_brand_price_middle_addcart_status": cat3_brand_price_middle_addcart_status,
    # "cat3_brand_price_middle_order_status": cat3_brand_price_middle_order_status,
    # "cat3_price_middle_click_status": cat3_price_middle_click_status,
    #
    #
    # "middle_click_price_variance":middle_click_same_cat3_price_variance,
    # "middle_add_price_variance":middle_addcart_same_cat3_price_variance,
    # "middle_order_price_variance":middle_order_same_cat3_price_variance,
    #
    #
    # "middle_click_same_cat3_price_avg":middle_click_same_cat3_price_avg,
    # "middle_add_same_cat3_price_avg":middle_addcart_same_cat3_price_avg,
    # "middle_order_same_cat3_price_avg":middle_order_same_cat3_price_avg,



    # "middle_click_same_cat3_price_level_list":cast(middle_click_same_cat3_price_level_list,UI64List),
    # "short_click_same_cat3_brand_price_level_list":cast(short_click_same_cat3_brand_price_level_list,UI64List),
    # "rt_order_same_cat3_price_level_list":cast(rt_order_same_cat3_price_level_list,UI64List),
    # "long_click_same_cat3_price_level_cnt":cast(long_click_same_cat3_price_level_cnt,UI64List),
    # "rt_click_same_cat3_price_level_cnt":cast(rt_click_same_cat3_price_level_cnt,UI64List),
    # "click_item_cnt":cast(click_item_cnt,UI64),
    #
    # # 原始序列（去除退货）
    # "order_price_list":order_price_list,
    # "click_price_list":click_price_list,
    # "click_cat3_list":cast(click_cat3_id_list,UI64List),
    # "click_brand_list":cast(click_brand_id_list,UI64List),

    # 卡时间抽取序列
    # "click_middle_price_seq_same_cat3": sparse_hard_search_from_cat3_to_price(item.cat3_id, middle_click_price_list,
    #                                                                           middle_click_cat3_id_list,50),
    # # "short_click_same_cat3_price_list": short_click_same_cat3_price_list,
    # "rt_clkck_same_cat3_price_list": rt_click_same_cat3_price_list,
    # "rt_add_same_cat3_price_list": rt_addcart_same_cat3_price_list,
    # "rt_order_same_cat3_price_list": rt_order_same_cat3_price_list,
    # # "add_middle_price_seq_same_cat3": middle_addcart_same_cat3_price_list,
    # # "order_middle_price_seq_same_cat3": middle_order_same_cat3_price_list,
    # "click_middle_price_same_cat3_brand": sparse_hard_search_from_cat3_brandid_to_price(item.cat3_id, item.brandsn,
    #                                                                                         middle_click_price_list,
    #                                                                                         middle_click_cat3_id_list,
    #                                                                                         middle_click_brand_id_list,
    #                                                                                     50
    #                                                                                     ),
    # # "click_short_price_same_cat3_brand": short_click_same_cat3_brand_price_list,
    # "add_middle_price_same_cat3_brand": middle_cart_same_cat3_brand_price_list,
    # "order_short_price_same_cat3_brand": short_order_same_cat3_brand_price_list,


    # # 卡时间的pricediff
    # "middle_click_same_cat3_brand_pricediff":sparse_hard_search_from_cat3_brandid_to_pricediff_test(
    #         item.cat3_id, item.brandsn, get_current_price, price_divide_bucket,
    #         middle_click_cat3_id_list, middle_click_brand_id_list, middle_click_price_list,
    #        3002,50),
    # "middle_click_same_cat3_pricediff": sparse_hard_search_from_cat3_to_pricediff_test(item.cat3_id,
    #                                     get_current_price,price_divide_bucket,middle_click_cat3_id_list,
    #                                      middle_click_price_list,3002,50),
    #
    # "rt_click_same_cat3_pricediff": sparse_hard_search_from_cat3_to_pricediff_test(item.cat3_id,
    #                                                                                    get_current_price,
    #                                                                                    price_divide_bucket,
    #                                                                                    rt_click_cat3_id_list,
    #                                                                                    rt_click_price_list,
    #                                                                                   3002, 50
    #                                                                                   ),
    # "rt_add_same_cat3_pricediff": sparse_hard_search_from_cat3_to_pricediff_test(item.cat3_id,
    #                                                                                    get_current_price,
    #                                                                                    price_divide_bucket,
    #                                                                                    rt_addcart_cat3_id_list,
    #                                                                                    rt_addcart_price_list,
    #                                                                                   3002, 50
    #                                                                                 ),
    #
    # "hard_search_from_cat3_to_pricediff":hard_search_from_cat3_to_pricediff(item.cat3_id,
    #                                                                                    get_current_price,
    #                                                                         middle_addcart_cat3_id_list,
    #                                                                                    middle_addcart_price_list,
    #                                                                         3002,50),
    #
    # "hard_search_from_cat3_brandid_to_pricediff":hard_search_from_cat3_brandid_to_pricediff(
    #     item.cat3_id, item.brandsn, get_current_price,
    #     middle_click_cat3_id_list, middle_click_brand_id_list, middle_click_price_list,3002,50
    # ),
    #
    # "target_item_click_price_last": cast(target_item_click_price_last,F32),
    # "click_item_cnt_long":cast(click_item_cnt_long,UI64),
    # "add_item_cnt_long":cast(addcart_item_cnt_long,UI64),


    }
    item_price_level = get_pirce_level(goods_now_price, item_price.cat3_price_level)
    user_price_level_list_fe,user_query_price_fe= create_user_price_level_hardsearch_list(
            item_price_level,
            click_cat3_id_list, click_brand_id_list, click_spu_id_list, click_goods_id_list, click_timestamp_list,
            click_price_list,
            addcart_cat3_id_list, addcart_brand_id_list, addcart_spu_id_list, addcart_goods_id_list,
            addcart_timestamp_list, addcart_price_list,
            order_cat3_id_list, order_brand_id_list, order_spu_id_list, order_goods_id_list, order_timestamp_list,
            order_price_list,
            user_rt, item, item_price, context,
            qp, query_price
    )
    return user_price_fe,user_price_level_list_fe,user_query_price_fe

def create_query_price_fe(query_price: QueryPriceSchema, item: ItemSchema, item_price: ItemHistoryPriceSchema, context: ContextSchema):

    query_price_level_list = fetch_seq(query_price.level_info, lambda x: x.level, UI32List)
    query_price_level_cat_list = fetch_seq(query_price.level_info, lambda x: x.cat_id, UI32List)
    query_price_level_imp_list = fetch_seq(query_price.level_info, lambda x: x.imp_cnt, UI64List)
    query_price_level_clk_list = fetch_seq(query_price.level_info, lambda x: x.clk_cnt, UI64List)
    query_price_level_add_list = fetch_seq(query_price.level_info, lambda x: x.add_cnt, UI64List)
    query_price_level_order_list = fetch_seq(query_price.level_info, lambda x: x.order_cnt, UI64List)

    query_cat2_price_level_list = fetch_seq(query_price.cat2_level_info, lambda x: x.level, UI32List)
    query_price_level_cat2_list = fetch_seq(query_price.cat2_level_info, lambda x: x.cat_id, UI32List)
    query_cat2_price_level_imp_list = fetch_seq(query_price.cat2_level_info, lambda x: x.imp_cnt, UI64List)
    query_cat2_price_level_clk_list = fetch_seq(query_price.cat2_level_info, lambda x: x.clk_cnt, UI64List)
    query_cat2_price_level_add_list = fetch_seq(query_price.cat2_level_info, lambda x: x.add_cnt, UI64List)
    query_cat2_price_level_order_list = fetch_seq(query_price.cat2_level_info, lambda x: x.order_cnt, UI64List)


    query_cat2_price_level = get_query_cat2_price_level(query_price.cat2_level)

    now_time = context.timestamp

    # 当前商品价格
    goods_now_price =  item_price.around_48_hour_price.get(
        cast(timestamp2str(now_time, "%Y%m%d%H"),UI32),  item.goods_price_info.arrival_price
    )

    query_item_price_level = get_pirce_level(goods_now_price, query_price.level)

    item_cat_level = query_price.cat2_level.get(item.cat2_id).level

    query_cat2_item_price_level = get_pirce_level(goods_now_price, item_cat_level)

    cut_off_bucket=[0.4, 0.6, 0.8, 0.85, 0.9, 0.92, 0.95, 0.98, 1, 1.0000001, 1.02, 1.05, 1.10, 1.15, 1.2]
    query_price_fe={
        # "query_price_q": query_price.processed_query,

        "sparse_seq_query_price_level": sparse_seq(query_price.level, 3005, fixed_length=50),
        "sparse_seq_query_cat2_price_level": sparse_seq(query_cat2_price_level, 3007, fixed_length=50),

        "sparse_seq_query_price_level_ctr": get_query_price_rate_sparse(query_price_level_list,
                    query_price_level_cat_list, query_price_level_clk_list, query_price_level_imp_list,
                                                                        cut_off_bucket,
                                                                        col_id= 3014, fixed_length=50) ,
        "sparse_seq_query_price_level_car": get_query_price_rate_sparse(query_price_level_list,
                                                                        query_price_level_cat_list,
                                                                        query_price_level_add_list,
                                                                        query_price_level_clk_list, cut_off_bucket,
                                                                        col_id=3015, fixed_length=50),
        "sparse_seq_query_price_level_cvr": get_query_price_rate_sparse(query_price_level_list,
                                                                        query_price_level_cat_list,
                                                                        query_price_level_order_list,
                                                                        query_price_level_add_list, cut_off_bucket,
                                                                        col_id=3016, fixed_length=50),

        "sparse_seq_query_cat2_price_level_ctr": get_query_price_rate_sparse(query_cat2_price_level_list,
                                                                        query_price_level_cat2_list,
                                                                        query_cat2_price_level_clk_list,
                                                                        query_cat2_price_level_imp_list,
                                                                        cut_off_bucket,
                                                                        col_id=3014, fixed_length=50),
        "sparse_seq_query_cat2_price_level_car": get_query_price_rate_sparse(query_cat2_price_level_list,
                                                                        query_price_level_cat2_list,
                                                                        query_cat2_price_level_add_list,
                                                                        query_cat2_price_level_clk_list, cut_off_bucket,
                                                                        col_id=3015, fixed_length=50),
        "sparse_seq_query_cat2_price_level_cvr": get_query_price_rate_sparse(query_cat2_price_level_list,
                                                                        query_price_level_cat2_list,
                                                                        query_cat2_price_level_order_list,
                                                                        query_cat2_price_level_add_list, cut_off_bucket,
                                                                        col_id=3016, fixed_length=50),

        "sparse_1901": sparse(query_cat2_item_price_level, col_id=1901),
        "sparse_1902": sparse(query_item_price_level, col_id=1902),

    }
    return query_price_fe


def create_user_query_price_fe(
        long_click_price_list,long_add_price_list,long_order_price_list,
        long_click_cat3_id_list, long_add_cat3_id_list, long_order_cat3_id_list,
        rt_click_price_list, rt_add_price_list, rt_order_price_list,
        rt_click_cat3_id_list, rt_add_cat3_id_list, rt_order_cat3_id_list,
        qp:QueryProcessInfoSchema,query_price: QueryPriceSchema):
    query_cat3 = qp.query_process_result.cat3

    # hardsearch 同cat3的价格序列
    rt_click_same_cat3_price_list = sparse_hard_search_from_cat3_list_to_price(query_cat3, rt_click_price_list,
                                                                          rt_click_cat3_id_list)
    rt_add_same_cat3_price_list = sparse_hard_search_from_cat3_list_to_price(query_cat3, rt_add_price_list,
                                                                               rt_add_cat3_id_list)
    rt_order_same_cat3_price_list = sparse_hard_search_from_cat3_list_to_price(query_cat3, rt_order_price_list,
                                                                                rt_order_cat3_id_list)


    long_click_same_cat3_price_list = sparse_hard_search_from_cat3_list_to_price(query_cat3, long_click_price_list,
                                                                               long_click_cat3_id_list)
    long_add_same_cat3_price_list = sparse_hard_search_from_cat3_list_to_price(query_cat3, long_add_price_list,
                                                                                long_add_cat3_id_list)
    long_order_same_cat3_price_list = sparse_hard_search_from_cat3_list_to_price(query_cat3, long_order_price_list,
                                                                                  long_order_cat3_id_list)

    # 用户行为序列中的同cat3商品在当前query下处于什么水位
    rt_click_same_cat3_price_level = get_price_level_list(query_price.level, rt_click_same_cat3_price_list)
    rt_add_same_cat3_price_level = get_price_level_list(query_price.level, rt_add_same_cat3_price_list)
    rt_order_same_cat3_price_level = get_price_level_list(query_price.level, rt_order_same_cat3_price_list)
    long_click_same_cat3_price_level = get_price_level_list(query_price.level, long_click_same_cat3_price_list)
    long_add_same_cat3_price_level = get_price_level_list(query_price.level, long_add_same_cat3_price_list)
    long_order_same_cat3_price_level = get_price_level_list(query_price.level, long_order_same_cat3_price_list)

    user_query_price_fe={
        "sparse_seq_rt_click_query_same_cat3_price_level":sparse_seq(
            rt_click_same_cat3_price_level[:50], col_id=3013, fixed_length=50
        ),
        "sparse_seq_rt_add_query_same_cat3_price_level": sparse_seq(
            rt_add_same_cat3_price_level[:50], col_id=3013, fixed_length=50
        ),
        "sparse_seq_rt_order_query_same_cat3_price_level": sparse_seq(
            rt_order_same_cat3_price_level[:50], col_id=3013, fixed_length=50
        ),
        "sparse_seq_long_click_query_same_cat3_price_level": sparse_seq(
            long_click_same_cat3_price_level[:50], col_id=3013, fixed_length=50
        ),
        "sparse_seq_long_add_query_same_cat3_price_level": sparse_seq(
            long_add_same_cat3_price_level[:50], col_id=3013, fixed_length=50
        ),
        "sparse_seq_long_order_query_same_cat3_price_level": sparse_seq(
            long_order_same_cat3_price_level[:50], col_id=3013, fixed_length=50
        ),

    }
    return user_query_price_fe





def create_pirce_features(user: UserSchema, user_v2: UserSchema, user_rt: UserRTSchema, item: ItemSchema, item_rt: ItemRTSchema,
                              item_price: ItemHistoryPriceSchema, query_price: QueryPriceSchema, context: ContextSchema, qp:QueryProcessInfoSchema,
                          fe: FeatureExtract):

    item_price_fe = create_item_price_fe(item, item_rt, item_price, context)
    user_price_fe,user_price_level_list_fe,user_query_price_level_fe = create_user_price_fe(user, user_v2, user_rt, item, item_rt,
                                                                  item_price, context,qp, query_price)
    query_price_fe = create_query_price_fe(query_price, item, item_price, context)
    features={
        **item_price_fe,
        **user_price_fe,
        **user_price_level_list_fe,
        **user_query_price_level_fe,
        **query_price_fe
    }

    fe.save_by_dict(features)
    return fe
