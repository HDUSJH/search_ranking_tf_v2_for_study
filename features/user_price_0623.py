import os
import sys
from fepie.frontend.api import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.save import FeatureExtract
from typing import Callable, Type, Union
from fepie.frontend.ast.entity import PBMapField, PBRepeatedPrimitiveField, PBRepeatedNestedField
#
from schema.ItemEntitySearch import ItemSchema
from schema.UserEntity import UserSchema
from schema.context import ContextSchema
from schema.ItemRT import ItemRTSchema
from schema.userRT import UserRTSchema
from schema.QueryPrice import QueryPriceSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.query_process_info import QueryProcessInfoSchema
from schema.QueryAvgPrice import QueryAvgPriceSchema
from features.price_utils import *
from custom_ops.seq_ops import *


def get_raw_seq_with_1year(
    seq_1: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    reject_goods_set: Union[Set, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    timestamp_after: Union[PrimitiveVar, str, int, float],
    timestamp_before: Union[PrimitiveVar, str, int, float],
    field_func1: Callable,
    field_func2: Callable,
    field_func3: Callable,
    res_type: Type,
) -> List:
    res = res_type.variable()
    res: res_type = loop(seq_1,
            lambda i: i < seq_1.size(),
            lambda i:cond(logical_and(
                                logical_not(reject_goods_set.contain(field_func1(seq_1[i]))),
                                field_func3(seq_1[i]) < timestamp_after,
                                field_func3(seq_1[i]) > timestamp_before
                                     ),
                  cond_true = lambda: res.append(field_func2(seq_1[i])),),
    )
    return res

def get_mma(
        seq_1:Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
        quantile: Union[PrimitiveVar, str, int, float]):
    price_max = max_value(seq_1, F32.variable(0.0))
    price_min = min_value(seq_1, F32.variable(0.0))
    price_mean = mean(seq_1)
    return price_max,price_min,price_mean

def filter_(
    list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    res_type: Type,
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
)-> List:
    res = res_type.variable(size=fixed_length)
    res: res_type=loop(
            list,
            lambda i: i< list.size(),
            lambda i: cond(list[i]>0,
                    cond_true = lambda: res.append(list[i]),
                      ),)
    if fixed_length != -1:
        padding_default = res_type.variable(0.0)
        res = res.padding(padding_default)
    return res
def norm_ratio(
    list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    res_type: Type,
    fenmu: int = 100
)-> List:
    res = res_type.variable()
    res: res_type=loop(
            list,
            lambda i: i< list.size(),
            lambda i: cond(list[i]>0,
                    cond_true = lambda: res.append(list[i]/fenmu),
                      ),)
    return res
def fetch_list_within_time(context_time: Union[PrimitiveVar, str, int, float],duration: Union[PrimitiveVar, str, int, float],
                           list_1: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
                           list_2: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],res_type: Type
) -> Set:
    ## 根据 duration（单位：秒）来卡序列长度，返回序列的元素做hash
    res = res_type.variable(size=-1)
    res: res_type = loop(list_1,lambda i: logical_and(i < list_1.size(), list_2[i]+duration >= context_time),
        lambda i: cond(list_2[i]<context_time, cond_true = lambda: res.append(list_1[i])),
    )
    return res

def create_user_price0617(user: UserSchema,user_10061: UserSchema,user_rt: UserRTSchema,context: ContextSchema,feedback: QueryFeedbackSchema,qp: QueryProcessInfoSchema,query_price: QueryPriceSchema,query_avg_price: QueryAvgPriceSchema,fe: FeatureExtract):
    # 1.合并实时和长期序列,并筛选
    ts_now = context.timestamp * 1000
    # click_merged_seq = combine_rt_and_long_seq(user_rt.user_click_item.item_info, user_10061.seq_click_v2, ts_now, 200)
    # add_merged_seq = combine_rt_and_long_seq(user_rt.user_add_cart_item.item_info, user_10061.seq_cart_v2, ts_now, 200)
    # order_merged_seq = combine_rt_and_long_seq(user_rt.user_order_item.item_info, user_10061.seq_order_v2, ts_now, 200)
    # like_merged_seq = combine_rt_and_long_seq(user_rt.user_like_item.item_info, user_10061.seq_collect_v2, ts_now, 200)
    # switch_color_seq = combine_rt_and_long_seq(user_rt.user_switch_color,user_10061.seq_switch_color, ts_now, 200)
    # click_answer_seq = combine_rt_and_long_seq(user_rt.user_click_question_answer,user_10061.seq_click_question_answer, ts_now, 200)
    # click_large_pic_seq = combine_rt_and_long_seq(user_rt.user_click_large_pic,user_10061.seq_click_large_pic, ts_now, 200)
    # click_comment_seq = combine_rt_and_long_seq(user_rt.user_click_comment, user_10061.seq_click_comment, ts_now, 200)
    # click_service_seq = combine_rt_and_long_seq(user_rt.user_click_customer_service, user_10061.seq_click_customer_service, ts_now, 200)
    # find_similar_seq = combine_rt_and_long_seq(user_rt.user_find_similar, user_10061.seq_find_similar, ts_now, 200)
    click_merged_seq_all = combine_rt_and_long_seq(user_rt.user_click_item.item_info, user_10061.seq_click_v2, ts_now, 1500)
    add_merged_seq_all = combine_rt_and_long_seq(user_rt.user_add_cart_item.item_info, user_10061.seq_cart_v2, ts_now, 1500)
    order_merged_seq_all = combine_rt_and_long_seq(user_rt.user_order_item.item_info, user_10061.seq_order_v2, ts_now, 1500)
    like_merged_seq_all = combine_rt_and_long_seq(user_rt.user_like_item.item_info, user_10061.seq_collect_v2, ts_now, 1500)
    switch_color_seq_all = combine_rt_and_long_seq(user_rt.user_switch_color,user_10061.seq_switch_color, ts_now, 1500)
    click_answer_seq_all = combine_rt_and_long_seq(user_rt.user_click_question_answer,user_10061.seq_click_question_answer, ts_now, 1500)
    click_large_pic_seq_all = combine_rt_and_long_seq(user_rt.user_click_large_pic,user_10061.seq_click_large_pic, ts_now, 1500)
    click_comment_seq_all = combine_rt_and_long_seq(user_rt.user_click_comment, user_10061.seq_click_comment, ts_now, 1500)
    click_service_seq_all = combine_rt_and_long_seq(user_rt.user_click_customer_service, user_10061.seq_click_customer_service, ts_now, 1500)
    find_similar_seq_all = combine_rt_and_long_seq(user_rt.user_find_similar, user_10061.seq_find_similar, ts_now, 1500)
    click_merged_seq = click_merged_seq_all[:200]
    add_merged_seq = add_merged_seq_all[:200]
    order_merged_seq = order_merged_seq_all[:200]
    like_merged_seq = like_merged_seq_all[:200]
    switch_color_seq = switch_color_seq_all[:200]
    click_answer_seq = click_answer_seq_all[:200]
    click_large_pic_seq = click_large_pic_seq_all[:200]
    click_comment_seq = click_comment_seq_all[:200]
    click_service_seq = click_service_seq_all[:200]
    find_similar_seq = find_similar_seq_all[:200]
    # 2.获取各种side info序列
    click_ct2_list,click_ct3_list,click_brand_list,click_ts_gap_list,click_od_list,click_page_id_list,click_price_list = get_seq_side_info(click_merged_seq,ts_now)
    add_ct2_list,add_ct3_list,add_brand_list,add_ts_gap_list,add_od_list,add_page_id_list,add_price_list = get_seq_side_info(add_merged_seq,ts_now)
    order_ct2_list,order_ct3_list,order_brand_list,order_ts_gap_list,order_od_list,order_page_id_list,order_price_list = get_seq_side_info(order_merged_seq,ts_now)
    like_ct2_list,like_ct3_list,like_brand_list,like_ts_gap_list,like_od_list,like_page_id_list,like_price_list = get_seq_side_info(like_merged_seq,ts_now)
    switch_ct2_list,switch_ct3_list,switch_brand_list,switch_ts_gap_list,switch_od_list,switch_page_id_list,switch_price_list = get_seq_side_info(switch_color_seq,ts_now)
    clicka_ct2_list,clicka_ct3_list,clicka_brand_list,clicka_ts_gap_list,clicka_od_list,clicka_page_id_list,clicka_price_list = get_seq_side_info(click_answer_seq,ts_now)
    clickl_ct2_list,clickl_ct3_list,clickl_brand_list,clickl_ts_gap_list,clickl_od_list,clickl_page_id_list,clickl_price_list = get_seq_side_info(click_large_pic_seq,ts_now)
    clickc_ct2_list,clickc_ct3_list,clickc_brand_list,clickc_ts_gap_list,clickc_od_list,clickc_page_id_list,clickc_price_list = get_seq_side_info(click_comment_seq,ts_now)
    clicks_ct2_list,clicks_ct3_list,clicks_brand_list,clicks_ts_gap_list,clicks_od_list,clicks_page_id_list,clicks_price_list = get_seq_side_info(click_service_seq,ts_now)
    find_ct2_list,find_ct3_list,find_brand_list,find_ts_gap_list,find_od_list,find_page_id_list,find_price_list = get_seq_side_info(find_similar_seq,ts_now)
    # price_list转化
    click_price_list_ratio, add_price_list_ratio, order_price_list_ratio, like_price_list_ratio, switch_price_list_ratio, clicka_price_list_ratio, clickl_price_list_ratio, clickc_price_list_ratio, clicks_price_list_ratio, find_price_list_ratio = \
        get_price_query_quantile_50_bucket(query_avg_price,click_price_list,add_price_list,order_price_list,like_price_list,switch_price_list,clicka_price_list,clickl_price_list,clickc_price_list,clicks_price_list,find_price_list)
    click_price_list_quantile, add_price_list_quantile, order_price_list_quantile, like_price_list_quantile, switch_price_list_quantile, clicka_price_list_quantile, clickl_price_list_quantile, clickc_price_list_quantile, clicks_price_list_quantile, find_price_list_quantile = \
        get_price_query_quantile_bucket(query_avg_price,click_price_list,add_price_list,order_price_list,like_price_list,switch_price_list,clicka_price_list,clickl_price_list,clickc_price_list,clicks_price_list,find_price_list)

    # 3.hardsearch后获取的子序列
    qp_cat2_int32 = qp.query_proc_intent.cate2
    qp_cat3_int32_list = qp.query_process_result.cat3
    qp_brand_int64_list = qp.query_process_result.confident_brandsns
    qf_cat3_int32 = feedback.v3_max_score_cat3_id
    qf_cat2_int32 = feedback.v6_max_score_cat2_id
    qf_brand_int32 = feedback.max_score_brandsn
    # 子序列
    same_ct2_click_ct2_list,same_ct2_click_ct3_list,same_ct2_click_brand_list,same_ct2_click_ts_gap_list,same_ct2_click_od_list,same_ct2_click_page_id_list,same_ct2_click_price_list = get_hardsearch_seq_from_ct2(click_merged_seq,qp_cat2_int32)
    same_ct2_add_ct2_list,same_ct2_add_ct3_list,same_ct2_add_brand_list,same_ct2_add_ts_gap_list,same_ct2_add_od_list,same_ct2_add_page_id_list,same_ct2_add_price_list = get_hardsearch_seq_from_ct2(add_merged_seq,qp_cat2_int32)
    same_ct2_order_ct2_list,same_ct2_order_ct3_list,same_ct2_order_brand_list,same_ct2_order_ts_gap_list,same_ct2_order_od_list,same_ct2_order_page_id_list,same_ct2_order_price_list = get_hardsearch_seq_from_ct2(order_merged_seq,qp_cat2_int32)
    same_ct2_like_ct2_list,same_ct2_like_ct3_list,same_ct2_like_brand_list,same_ct2_like_ts_gap_list,same_ct2_like_od_list,same_ct2_like_page_id_list,same_ct2_like_price_list = get_hardsearch_seq_from_ct2(like_merged_seq,qp_cat2_int32)
    same_ct2_switch_ct2_list,same_ct2_switch_ct3_list,same_ct2_switch_brand_list,same_ct2_switch_ts_gap_list,same_ct2_switch_od_list,same_ct2_switch_page_id_list,same_ct2_switch_price_list = get_hardsearch_seq_from_ct2(switch_color_seq,qp_cat2_int32)
    same_ct2_clicka_ct2_list,same_ct2_clicka_ct3_list,same_ct2_clicka_brand_list,same_ct2_clicka_ts_gap_list,same_ct2_clicka_od_list,same_ct2_clicka_page_id_list,same_ct2_clicka_price_list = get_hardsearch_seq_from_ct2(click_answer_seq,qp_cat2_int32)
    same_ct2_clickl_ct2_list,same_ct2_clickl_ct3_list,same_ct2_clickl_brand_list,same_ct2_clickl_ts_gap_list,same_ct2_clickl_od_list,same_ct2_clickl_page_id_list,same_ct2_clickl_price_list = get_hardsearch_seq_from_ct2(click_large_pic_seq,qp_cat2_int32)
    same_ct2_clickc_ct2_list,same_ct2_clickc_ct3_list,same_ct2_clickc_brand_list,same_ct2_clickc_ts_gap_list,same_ct2_clickc_od_list,same_ct2_clickc_page_id_list,same_ct2_clickc_price_list = get_hardsearch_seq_from_ct2(click_comment_seq,qp_cat2_int32)
    same_ct2_clicks_ct2_list,same_ct2_clicks_ct3_list,same_ct2_clicks_brand_list,same_ct2_clicks_ts_gap_list,same_ct2_clicks_od_list,same_ct2_clicks_page_id_list,same_ct2_clicks_price_list = get_hardsearch_seq_from_ct2(click_service_seq,qp_cat2_int32)
    same_ct2_find_ct2_list,same_ct2_find_ct3_list,same_ct2_find_brand_list,same_ct2_find_ts_gap_list,same_ct2_find_od_list,same_ct2_find_page_id_list,same_ct2_find_price_list = get_hardsearch_seq_from_ct2(find_similar_seq,qp_cat2_int32)
    same_ct2_click_price_list_ratio, same_ct2_add_price_list_ratio, same_ct2_order_price_list_ratio, same_ct2_like_price_list_ratio, same_ct2_switch_price_list_ratio, same_ct2_clicka_price_list_ratio, same_ct2_clickl_price_list_ratio, same_ct2_clickc_price_list_ratio, same_ct2_clicks_price_list_ratio, same_ct2_find_price_list_ratio = \
        get_price_query_quantile_50_bucket(query_avg_price, same_ct2_click_price_list, same_ct2_add_price_list, same_ct2_order_price_list,same_ct2_like_price_list, same_ct2_switch_price_list, same_ct2_clicka_price_list, same_ct2_clickl_price_list,same_ct2_clickc_price_list, same_ct2_clicks_price_list, find_price_list)
    same_ct2_click_price_list_quantile, same_ct2_add_price_list_quantile, same_ct2_order_price_list_quantile, same_ct2_like_price_list_quantile, same_ct2_switch_price_list_quantile, same_ct2_clicka_price_list_quantile, same_ct2_clickl_price_list_quantile, same_ct2_clickc_price_list_quantile, same_ct2_clicks_price_list_quantile, same_ct2_find_price_list_quantile = \
        get_price_query_quantile_bucket(query_avg_price, same_ct2_click_price_list, same_ct2_add_price_list, same_ct2_order_price_list,same_ct2_like_price_list, same_ct2_switch_price_list, same_ct2_clicka_price_list, same_ct2_clickl_price_list,same_ct2_clickc_price_list, same_ct2_clicks_price_list, same_ct2_find_price_list)
    same_qfct2_click_ct2_list,same_qfct2_click_ct3_list,same_qfct2_click_brand_list,same_qfct2_click_ts_gap_list,same_qfct2_click_od_list,same_qfct2_click_page_id_list,same_qfct2_click_price_list = get_hardsearch_seq_from_ct2(click_merged_seq,qf_cat2_int32)
    same_qfct2_add_ct2_list,same_qfct2_add_ct3_list,same_qfct2_add_brand_list,same_qfct2_add_ts_gap_list,same_qfct2_add_od_list,same_qfct2_add_page_id_list,same_qfct2_add_price_list = get_hardsearch_seq_from_ct2(add_merged_seq,qf_cat2_int32)
    same_qfct2_order_ct2_list,same_qfct2_order_ct3_list,same_qfct2_order_brand_list,same_qfct2_order_ts_gap_list,same_qfct2_order_od_list,same_qfct2_order_page_id_list,same_qfct2_order_price_list = get_hardsearch_seq_from_ct2(order_merged_seq,qf_cat2_int32)
    same_qfct2_like_ct2_list,same_qfct2_like_ct3_list,same_qfct2_like_brand_list,same_qfct2_like_ts_gap_list,same_qfct2_like_od_list,same_qfct2_like_page_id_list,same_qfct2_like_price_list = get_hardsearch_seq_from_ct2(like_merged_seq,qf_cat2_int32)
    same_qfct2_switch_ct2_list,same_qfct2_switch_ct3_list,same_qfct2_switch_brand_list,same_qfct2_switch_ts_gap_list,same_qfct2_switch_od_list,same_qfct2_switch_page_id_list,same_qfct2_switch_price_list = get_hardsearch_seq_from_ct2(switch_color_seq,qf_cat2_int32)
    same_qfct2_clicka_ct2_list,same_qfct2_clicka_ct3_list,same_qfct2_clicka_brand_list,same_qfct2_clicka_ts_gap_list,same_qfct2_clicka_od_list,same_qfct2_clicka_page_id_list,same_qfct2_clicka_price_list = get_hardsearch_seq_from_ct2(click_answer_seq,qf_cat2_int32)
    same_qfct2_clickl_ct2_list,same_qfct2_clickl_ct3_list,same_qfct2_clickl_brand_list,same_qfct2_clickl_ts_gap_list,same_qfct2_clickl_od_list,same_qfct2_clickl_page_id_list,same_qfct2_clickl_price_list = get_hardsearch_seq_from_ct2(click_large_pic_seq,qf_cat2_int32)
    same_qfct2_clickc_ct2_list,same_qfct2_clickc_ct3_list,same_qfct2_clickc_brand_list,same_qfct2_clickc_ts_gap_list,same_qfct2_clickc_od_list,same_qfct2_clickc_page_id_list,same_qfct2_clickc_price_list = get_hardsearch_seq_from_ct2(click_comment_seq,qf_cat2_int32)
    same_qfct2_clicks_ct2_list,same_qfct2_clicks_ct3_list,same_qfct2_clicks_brand_list,same_qfct2_clicks_ts_gap_list,same_qfct2_clicks_od_list,same_qfct2_clicks_page_id_list,same_qfct2_clicks_price_list = get_hardsearch_seq_from_ct2(click_service_seq,qf_cat2_int32)
    same_qfct2_find_ct2_list,same_qfct2_find_ct3_list,same_qfct2_find_brand_list,same_qfct2_find_ts_gap_list,same_qfct2_find_od_list,same_qfct2_find_page_id_list,same_qfct2_find_price_list = get_hardsearch_seq_from_ct2(find_similar_seq,qf_cat2_int32)
    same_qfct2_click_price_list_ratio, same_qfct2_add_price_list_ratio, same_qfct2_order_price_list_ratio, same_qfct2_like_price_list_ratio, same_qfct2_switch_price_list_ratio, same_qfct2_clicka_price_list_ratio, same_qfct2_clickl_price_list_ratio, same_qfct2_clickc_price_list_ratio, same_qfct2_clicks_price_list_ratio, same_qfct2_find_price_list_ratio = \
        get_price_query_quantile_50_bucket(query_avg_price, same_qfct2_click_price_list, same_qfct2_add_price_list,same_qfct2_order_price_list, same_qfct2_like_price_list,same_qfct2_switch_price_list, same_qfct2_clicka_price_list,same_qfct2_clickl_price_list, same_qfct2_clickc_price_list,same_qfct2_clicks_price_list, find_price_list)
    same_qfct2_click_price_list_quantile, same_qfct2_add_price_list_quantile, same_qfct2_order_price_list_quantile, same_qfct2_like_price_list_quantile, same_qfct2_switch_price_list_quantile, same_qfct2_clicka_price_list_quantile, same_qfct2_clickl_price_list_quantile, same_qfct2_clickc_price_list_quantile, same_qfct2_clicks_price_list_quantile, same_qfct2_find_price_list_quantile = \
        get_price_query_quantile_bucket(query_avg_price, same_qfct2_click_price_list, same_qfct2_add_price_list,same_qfct2_order_price_list, same_qfct2_like_price_list,same_qfct2_switch_price_list, same_qfct2_clicka_price_list,same_qfct2_clickl_price_list, same_qfct2_clickc_price_list,same_qfct2_clicks_price_list, same_qfct2_find_price_list)
    same_qfbrand_click_ct2_list,same_qfbrand_click_ct3_list,same_qfbrand_click_brand_list,same_qfbrand_click_ts_gap_list,same_qfbrand_click_od_list,same_qfbrand_click_page_id_list,same_qfbrand_click_price_list = get_hardsearch_seq_from_qfbrand(click_merged_seq,qf_brand_int32)
    same_qfbrand_add_ct2_list,same_qfbrand_add_ct3_list,same_qfbrand_add_brand_list,same_qfbrand_add_ts_gap_list,same_qfbrand_add_od_list,same_qfbrand_add_page_id_list,same_qfbrand_add_price_list = get_hardsearch_seq_from_qfbrand(add_merged_seq,qf_brand_int32)
    same_qfbrand_order_ct2_list,same_qfbrand_order_ct3_list,same_qfbrand_order_brand_list,same_qfbrand_order_ts_gap_list,same_qfbrand_order_od_list,same_qfbrand_order_page_id_list,same_qfbrand_order_price_list = get_hardsearch_seq_from_qfbrand(order_merged_seq,qf_brand_int32)
    same_qfbrand_like_ct2_list,same_qfbrand_like_ct3_list,same_qfbrand_like_brand_list,same_qfbrand_like_ts_gap_list,same_qfbrand_like_od_list,same_qfbrand_like_page_id_list,same_qfbrand_like_price_list = get_hardsearch_seq_from_qfbrand(like_merged_seq,qf_brand_int32)
    same_qfbrand_switch_ct2_list,same_qfbrand_switch_ct3_list,same_qfbrand_switch_brand_list,same_qfbrand_switch_ts_gap_list,same_qfbrand_switch_od_list,same_qfbrand_switch_page_id_list,same_qfbrand_switch_price_list = get_hardsearch_seq_from_qfbrand(switch_color_seq,qf_brand_int32)
    same_qfbrand_clicka_ct2_list,same_qfbrand_clicka_ct3_list,same_qfbrand_clicka_brand_list,same_qfbrand_clicka_ts_gap_list,same_qfbrand_clicka_od_list,same_qfbrand_clicka_page_id_list,same_qfbrand_clicka_price_list = get_hardsearch_seq_from_qfbrand(click_answer_seq,qf_brand_int32)
    same_qfbrand_clickl_ct2_list,same_qfbrand_clickl_ct3_list,same_qfbrand_clickl_brand_list,same_qfbrand_clickl_ts_gap_list,same_qfbrand_clickl_od_list,same_qfbrand_clickl_page_id_list,same_qfbrand_clickl_price_list = get_hardsearch_seq_from_qfbrand(click_large_pic_seq,qf_brand_int32)
    same_qfbrand_clickc_ct2_list,same_qfbrand_clickc_ct3_list,same_qfbrand_clickc_brand_list,same_qfbrand_clickc_ts_gap_list,same_qfbrand_clickc_od_list,same_qfbrand_clickc_page_id_list,same_qfbrand_clickc_price_list = get_hardsearch_seq_from_qfbrand(click_comment_seq,qf_brand_int32)
    same_qfbrand_clicks_ct2_list,same_qfbrand_clicks_ct3_list,same_qfbrand_clicks_brand_list,same_qfbrand_clicks_ts_gap_list,same_qfbrand_clicks_od_list,same_qfbrand_clicks_page_id_list,same_qfbrand_clicks_price_list = get_hardsearch_seq_from_qfbrand(click_service_seq,qf_brand_int32)
    same_qfbrand_find_ct2_list,same_qfbrand_find_ct3_list,same_qfbrand_find_brand_list,same_qfbrand_find_ts_gap_list,same_qfbrand_find_od_list,same_qfbrand_find_page_id_list,same_qfbrand_find_price_list = get_hardsearch_seq_from_qfbrand(find_similar_seq,qf_brand_int32)
    same_qfbrand_click_price_list_ratio, same_qfbrand_add_price_list_ratio, same_qfbrand_order_price_list_ratio, same_qfbrand_like_price_list_ratio, same_qfbrand_switch_price_list_ratio, same_qfbrand_clicka_price_list_ratio, same_qfbrand_clickl_price_list_ratio, same_qfbrand_clickc_price_list_ratio, same_qfbrand_clicks_price_list_ratio, same_qfbrand_find_price_list_ratio = \
        get_price_query_quantile_50_bucket(query_avg_price, same_qfbrand_click_price_list, same_qfbrand_add_price_list,same_qfbrand_order_price_list, same_qfbrand_like_price_list,same_qfbrand_switch_price_list, same_qfbrand_clicka_price_list,same_qfbrand_clickl_price_list, same_qfbrand_clickc_price_list,same_qfbrand_clicks_price_list, find_price_list)
    same_qfbrand_click_price_list_quantile, same_qfbrand_add_price_list_quantile, same_qfbrand_order_price_list_quantile, same_qfbrand_like_price_list_quantile, same_qfbrand_switch_price_list_quantile, same_qfbrand_clicka_price_list_quantile, same_qfbrand_clickl_price_list_quantile, same_qfbrand_clickc_price_list_quantile, same_qfbrand_clicks_price_list_quantile, same_qfbrand_find_price_list_quantile = \
        get_price_query_quantile_bucket(query_avg_price, same_qfbrand_click_price_list, same_qfbrand_add_price_list,same_qfbrand_order_price_list, same_qfbrand_like_price_list,same_qfbrand_switch_price_list, same_qfbrand_clicka_price_list,same_qfbrand_clickl_price_list, same_qfbrand_clickc_price_list,same_qfbrand_clicks_price_list, same_qfbrand_find_price_list)
    same_brand_click_ct2_list,same_brand_click_ct3_list,same_brand_click_brand_list,same_brand_click_ts_gap_list,same_brand_click_od_list,same_brand_click_page_id_list,same_brand_click_price_list = get_hardsearch_seq_from_brandlist(click_merged_seq,qp_brand_int64_list)
    same_brand_add_ct2_list,same_brand_add_ct3_list,same_brand_add_brand_list,same_brand_add_ts_gap_list,same_brand_add_od_list,same_brand_add_page_id_list,same_brand_add_price_list = get_hardsearch_seq_from_brandlist(add_merged_seq,qp_brand_int64_list)
    same_brand_order_ct2_list,same_brand_order_ct3_list,same_brand_order_brand_list,same_brand_order_ts_gap_list,same_brand_order_od_list,same_brand_order_page_id_list,same_brand_order_price_list = get_hardsearch_seq_from_brandlist(order_merged_seq,qp_brand_int64_list)
    same_brand_like_ct2_list,same_brand_like_ct3_list,same_brand_like_brand_list,same_brand_like_ts_gap_list,same_brand_like_od_list,same_brand_like_page_id_list,same_brand_like_price_list = get_hardsearch_seq_from_brandlist(like_merged_seq,qp_brand_int64_list)
    same_brand_switch_ct2_list,same_brand_switch_ct3_list,same_brand_switch_brand_list,same_brand_switch_ts_gap_list,same_brand_switch_od_list,same_brand_switch_page_id_list,same_brand_switch_price_list = get_hardsearch_seq_from_brandlist(switch_color_seq,qp_brand_int64_list)
    same_brand_clicka_ct2_list,same_brand_clicka_ct3_list,same_brand_clicka_brand_list,same_brand_clicka_ts_gap_list,same_brand_clicka_od_list,same_brand_clicka_page_id_list,same_brand_clicka_price_list = get_hardsearch_seq_from_brandlist(click_answer_seq,qp_brand_int64_list)
    same_brand_clickl_ct2_list,same_brand_clickl_ct3_list,same_brand_clickl_brand_list,same_brand_clickl_ts_gap_list,same_brand_clickl_od_list,same_brand_clickl_page_id_list,same_brand_clickl_price_list = get_hardsearch_seq_from_brandlist(click_large_pic_seq,qp_brand_int64_list)
    same_brand_clickc_ct2_list,same_brand_clickc_ct3_list,same_brand_clickc_brand_list,same_brand_clickc_ts_gap_list,same_brand_clickc_od_list,same_brand_clickc_page_id_list,same_brand_clickc_price_list = get_hardsearch_seq_from_brandlist(click_comment_seq,qp_brand_int64_list)
    same_brand_clicks_ct2_list,same_brand_clicks_ct3_list,same_brand_clicks_brand_list,same_brand_clicks_ts_gap_list,same_brand_clicks_od_list,same_brand_clicks_page_id_list,same_brand_clicks_price_list = get_hardsearch_seq_from_brandlist(click_service_seq,qp_brand_int64_list)
    same_brand_find_ct2_list,same_brand_find_ct3_list,same_brand_find_brand_list,same_brand_find_ts_gap_list,same_brand_find_od_list,same_brand_find_page_id_list,same_brand_find_price_list = get_hardsearch_seq_from_brandlist(find_similar_seq,qp_brand_int64_list)
    same_brand_click_price_list_ratio, same_brand_add_price_list_ratio, same_brand_order_price_list_ratio, same_brand_like_price_list_ratio, same_brand_switch_price_list_ratio, same_brand_clicka_price_list_ratio, same_brand_clickl_price_list_ratio, same_brand_clickc_price_list_ratio, same_brand_clicks_price_list_ratio, same_brand_find_price_list_ratio = \
        get_price_query_quantile_50_bucket(query_avg_price, same_brand_click_price_list, same_brand_add_price_list,same_brand_order_price_list, same_brand_like_price_list,same_brand_switch_price_list, same_brand_clicka_price_list,same_brand_clickl_price_list, same_brand_clickc_price_list,same_brand_clicks_price_list, find_price_list)
    same_brand_click_price_list_quantile, same_brand_add_price_list_quantile, same_brand_order_price_list_quantile, same_brand_like_price_list_quantile, same_brand_switch_price_list_quantile, same_brand_clicka_price_list_quantile, same_brand_clickl_price_list_quantile, same_brand_clickc_price_list_quantile, same_brand_clicks_price_list_quantile, same_brand_find_price_list_quantile = \
        get_price_query_quantile_bucket(query_avg_price, same_brand_click_price_list, same_brand_add_price_list,same_brand_order_price_list, same_brand_like_price_list,same_brand_switch_price_list, same_brand_clicka_price_list,same_brand_clickl_price_list, same_brand_clickc_price_list,same_brand_clicks_price_list, same_brand_find_price_list)
    same_ct3_click_ct2_list,same_ct3_click_ct3_list,same_ct3_click_brand_list,same_ct3_click_ts_gap_list,same_ct3_click_od_list,same_ct3_click_page_id_list,same_ct3_click_price_list = get_hardsearch_seq_from_ct3list(click_merged_seq,qp_cat3_int32_list)
    same_ct3_add_ct2_list,same_ct3_add_ct3_list,same_ct3_add_brand_list,same_ct3_add_ts_gap_list,same_ct3_add_od_list,same_ct3_add_page_id_list,same_ct3_add_price_list = get_hardsearch_seq_from_ct3list(add_merged_seq,qp_cat3_int32_list)
    same_ct3_order_ct2_list,same_ct3_order_ct3_list,same_ct3_order_brand_list,same_ct3_order_ts_gap_list,same_ct3_order_od_list,same_ct3_order_page_id_list,same_ct3_order_price_list = get_hardsearch_seq_from_ct3list(order_merged_seq,qp_cat3_int32_list)
    same_ct3_like_ct2_list,same_ct3_like_ct3_list,same_ct3_like_brand_list,same_ct3_like_ts_gap_list,same_ct3_like_od_list,same_ct3_like_page_id_list,same_ct3_like_price_list = get_hardsearch_seq_from_ct3list(like_merged_seq,qp_cat3_int32_list)
    same_ct3_switch_ct2_list,same_ct3_switch_ct3_list,same_ct3_switch_brand_list,same_ct3_switch_ts_gap_list,same_ct3_switch_od_list,same_ct3_switch_page_id_list,same_ct3_switch_price_list = get_hardsearch_seq_from_ct3list(switch_color_seq,qp_cat3_int32_list)
    same_ct3_clicka_ct2_list,same_ct3_clicka_ct3_list,same_ct3_clicka_brand_list,same_ct3_clicka_ts_gap_list,same_ct3_clicka_od_list,same_ct3_clicka_page_id_list,same_ct3_clicka_price_list = get_hardsearch_seq_from_ct3list(click_answer_seq,qp_cat3_int32_list)
    same_ct3_clickl_ct2_list,same_ct3_clickl_ct3_list,same_ct3_clickl_brand_list,same_ct3_clickl_ts_gap_list,same_ct3_clickl_od_list,same_ct3_clickl_page_id_list,same_ct3_clickl_price_list = get_hardsearch_seq_from_ct3list(click_large_pic_seq,qp_cat3_int32_list)
    same_ct3_clickc_ct2_list,same_ct3_clickc_ct3_list,same_ct3_clickc_brand_list,same_ct3_clickc_ts_gap_list,same_ct3_clickc_od_list,same_ct3_clickc_page_id_list,same_ct3_clickc_price_list = get_hardsearch_seq_from_ct3list(click_comment_seq,qp_cat3_int32_list)
    same_ct3_clicks_ct2_list,same_ct3_clicks_ct3_list,same_ct3_clicks_brand_list,same_ct3_clicks_ts_gap_list,same_ct3_clicks_od_list,same_ct3_clicks_page_id_list,same_ct3_clicks_price_list = get_hardsearch_seq_from_ct3list(click_service_seq,qp_cat3_int32_list)
    same_ct3_find_ct2_list,same_ct3_find_ct3_list,same_ct3_find_brand_list,same_ct3_find_ts_gap_list,same_ct3_find_od_list,same_ct3_find_page_id_list,same_ct3_find_price_list = get_hardsearch_seq_from_ct3list(find_similar_seq,qp_cat3_int32_list)
    same_ct3_click_price_list_ratio, same_ct3_add_price_list_ratio, same_ct3_order_price_list_ratio, same_ct3_like_price_list_ratio, same_ct3_switch_price_list_ratio, same_ct3_clicka_price_list_ratio, same_ct3_clickl_price_list_ratio, same_ct3_clickc_price_list_ratio, same_ct3_clicks_price_list_ratio, same_ct3_find_price_list_ratio = \
        get_price_query_quantile_50_bucket(query_avg_price, same_ct3_click_price_list, same_ct3_add_price_list,same_ct3_order_price_list, same_ct3_like_price_list,same_ct3_switch_price_list, same_ct3_clicka_price_list,same_ct3_clickl_price_list, same_ct3_clickc_price_list,same_ct3_clicks_price_list, find_price_list)
    same_ct3_click_price_list_quantile, same_ct3_add_price_list_quantile, same_ct3_order_price_list_quantile, same_ct3_like_price_list_quantile, same_ct3_switch_price_list_quantile, same_ct3_clicka_price_list_quantile, same_ct3_clickl_price_list_quantile, same_ct3_clickc_price_list_quantile, same_ct3_clicks_price_list_quantile, same_ct3_find_price_list_quantile = \
        get_price_query_quantile_bucket(query_avg_price, same_ct3_click_price_list, same_ct3_add_price_list,same_ct3_order_price_list, same_ct3_like_price_list, same_ct3_switch_price_list,same_ct3_clicka_price_list, same_ct3_clickl_price_list,same_ct3_clickc_price_list, same_ct3_clicks_price_list,same_ct3_find_price_list)
    same_qfct3_click_ct2_list,same_qfct3_click_ct3_list,same_qfct3_click_brand_list,same_qfct3_click_ts_gap_list,same_qfct3_click_od_list,same_qfct3_click_page_id_list,same_qfct3_click_price_list = get_hardsearch_seq_from_qfct3(click_merged_seq,qf_cat3_int32)
    same_qfct3_add_ct2_list,same_qfct3_add_ct3_list,same_qfct3_add_brand_list,same_qfct3_add_ts_gap_list,same_qfct3_add_od_list,same_qfct3_add_page_id_list,same_qfct3_add_price_list = get_hardsearch_seq_from_qfct3(add_merged_seq,qf_cat3_int32)
    same_qfct3_order_ct2_list,same_qfct3_order_ct3_list,same_qfct3_order_brand_list,same_qfct3_order_ts_gap_list,same_qfct3_order_od_list,same_qfct3_order_page_id_list,same_qfct3_order_price_list = get_hardsearch_seq_from_qfct3(order_merged_seq,qf_cat3_int32)
    same_qfct3_like_ct2_list,same_qfct3_like_ct3_list,same_qfct3_like_brand_list,same_qfct3_like_ts_gap_list,same_qfct3_like_od_list,same_qfct3_like_page_id_list,same_qfct3_like_price_list = get_hardsearch_seq_from_qfct3(like_merged_seq,qf_cat3_int32)
    same_qfct3_switch_ct2_list,same_qfct3_switch_ct3_list,same_qfct3_switch_brand_list,same_qfct3_switch_ts_gap_list,same_qfct3_switch_od_list,same_qfct3_switch_page_id_list,same_qfct3_switch_price_list = get_hardsearch_seq_from_qfct3(switch_color_seq,qf_cat3_int32)
    same_qfct3_clicka_ct2_list,same_qfct3_clicka_ct3_list,same_qfct3_clicka_brand_list,same_qfct3_clicka_ts_gap_list,same_qfct3_clicka_od_list,same_qfct3_clicka_page_id_list,same_qfct3_clicka_price_list = get_hardsearch_seq_from_qfct3(click_answer_seq,qf_cat3_int32)
    same_qfct3_clickl_ct2_list,same_qfct3_clickl_ct3_list,same_qfct3_clickl_brand_list,same_qfct3_clickl_ts_gap_list,same_qfct3_clickl_od_list,same_qfct3_clickl_page_id_list,same_qfct3_clickl_price_list = get_hardsearch_seq_from_qfct3(click_large_pic_seq,qf_cat3_int32)
    same_qfct3_clickc_ct2_list,same_qfct3_clickc_ct3_list,same_qfct3_clickc_brand_list,same_qfct3_clickc_ts_gap_list,same_qfct3_clickc_od_list,same_qfct3_clickc_page_id_list,same_qfct3_clickc_price_list = get_hardsearch_seq_from_qfct3(click_comment_seq,qf_cat3_int32)
    same_qfct3_clicks_ct2_list,same_qfct3_clicks_ct3_list,same_qfct3_clicks_brand_list,same_qfct3_clicks_ts_gap_list,same_qfct3_clicks_od_list,same_qfct3_clicks_page_id_list,same_qfct3_clicks_price_list = get_hardsearch_seq_from_qfct3(click_service_seq,qf_cat3_int32)
    same_qfct3_find_ct2_list,same_qfct3_find_ct3_list,same_qfct3_find_brand_list,same_qfct3_find_ts_gap_list,same_qfct3_find_od_list,same_qfct3_find_page_id_list,same_qfct3_find_price_list = get_hardsearch_seq_from_qfct3(find_similar_seq,qf_cat3_int32)
    same_qfct3_click_price_list_ratio, same_qfct3_add_price_list_ratio, same_qfct3_order_price_list_ratio, same_qfct3_like_price_list_ratio, same_qfct3_switch_price_list_ratio, same_qfct3_clicka_price_list_ratio, same_qfct3_clickl_price_list_ratio, same_qfct3_clickc_price_list_ratio, same_qfct3_clicks_price_list_ratio, same_qfct3_find_price_list_ratio = \
        get_price_query_quantile_50_bucket(query_avg_price, same_qfct3_click_price_list, same_qfct3_add_price_list,same_qfct3_order_price_list, same_qfct3_like_price_list,same_qfct3_switch_price_list, same_qfct3_clicka_price_list,same_qfct3_clickl_price_list, same_qfct3_clickc_price_list,same_qfct3_clicks_price_list, find_price_list)
    same_qfct3_click_price_list_quantile, same_qfct3_add_price_list_quantile, same_qfct3_order_price_list_quantile, same_qfct3_like_price_list_quantile, same_qfct3_switch_price_list_quantile, same_qfct3_clicka_price_list_quantile, same_qfct3_clickl_price_list_quantile, same_qfct3_clickc_price_list_quantile, same_qfct3_clicks_price_list_quantile, same_qfct3_find_price_list_quantile = \
        get_price_query_quantile_bucket(query_avg_price, same_qfct3_click_price_list, same_qfct3_add_price_list,same_qfct3_order_price_list, same_qfct3_like_price_list,same_qfct3_switch_price_list, same_qfct3_clicka_price_list,same_qfct3_clickl_price_list, same_qfct3_clickc_price_list,same_qfct3_clicks_price_list, same_qfct3_find_price_list)

    # 4.求价格序列的统计值
    click_ct2_list_all, click_ct3_list_all, click_brand_list_all, click_ts_gap_list_all, click_od_list_all, click_page_id_list_all, click_price_list_all = get_seq_side_info(click_merged_seq, ts_now)
    add_ct2_list_all, add_ct3_list_all, add_brand_list_all, add_ts_gap_list_all, add_od_list_all, add_page_id_list_all, add_price_list_all = get_seq_side_info(add_merged_seq, ts_now)
    order_ct2_list_all, order_ct3_list_all, order_brand_list_all, order_ts_gap_list_all, order_od_list_all, order_page_id_list_all, order_price_list_all = get_seq_side_info(order_merged_seq, ts_now)
    like_ct2_list_all, like_ct3_list_all, like_brand_list_all, like_ts_gap_list_all, like_od_list_all, like_page_id_list_all, like_price_list_all = get_seq_side_info(like_merged_seq, ts_now)
    switch_ct2_list_all, switch_ct3_list_all, switch_brand_list_all, switch_ts_gap_list_all, switch_od_list_all, switch_page_id_list_all, switch_price_list_all = get_seq_side_info(switch_color_seq, ts_now)
    clicka_ct2_list_all, clicka_ct3_list_all, clicka_brand_list_all, clicka_ts_gap_list_all, clicka_od_list_all, clicka_page_id_list_all, clicka_price_list_all = get_seq_side_info(click_answer_seq, ts_now)
    clickl_ct2_list_all, clickl_ct3_list_all, clickl_brand_list_all, clickl_ts_gap_list_all, clickl_od_list_all, clickl_page_id_list_all, clickl_price_list_all = get_seq_side_info(click_large_pic_seq, ts_now)
    clickc_ct2_list_all, clickc_ct3_list_all, clickc_brand_list_all, clickc_ts_gap_list_all, clickc_od_list_all, clickc_page_id_list_all, clickc_price_list_all = get_seq_side_info(click_comment_seq, ts_now)
    clicks_ct2_list_all, clicks_ct3_list_all, clicks_brand_list_all, clicks_ts_gap_list_all, clicks_od_list_all, clicks_page_id_list_all, clicks_price_list_all = get_seq_side_info(click_service_seq, ts_now)
    find_ct2_list_all, find_ct3_list_all, find_brand_list_all, find_ts_gap_list_all, find_od_list_all, find_page_id_list_all, find_price_list_all = get_seq_side_info(find_similar_seq, ts_now)

    click_price_list_all_max,click_price_list_all_min,click_price_list_all_avg = get_max_min_avg_in_bucket(click_price_list_all)
    add_price_list_all_max,add_price_list_all_min,add_price_list_all_avg = get_max_min_avg_in_bucket(add_price_list_all)
    order_price_list_all_max,order_price_list_all_min,order_price_list_all_avg = get_max_min_avg_in_bucket(order_price_list_all)
    like_price_list_all_max,like_price_list_all_min,like_price_list_all_avg = get_max_min_avg_in_bucket(like_price_list_all)
    switch_price_list_all_max,switch_price_list_all_min,switch_price_list_all_avg = get_max_min_avg_in_bucket(switch_price_list_all)
    clicka_price_list_all_max,clicka_price_list_all_min,clicka_price_list_all_avg = get_max_min_avg_in_bucket(clicka_price_list_all)
    clickl_price_list_all_max,clickl_price_list_all_min,clickl_price_list_all_avg = get_max_min_avg_in_bucket(clickl_price_list_all)
    clickc_price_list_all_max,clickc_price_list_all_min,clickc_price_list_all_avg = get_max_min_avg_in_bucket(clickc_price_list_all)
    clicks_price_list_all_max,clicks_price_list_all_min,clicks_price_list_all_avg = get_max_min_avg_in_bucket(clicks_price_list_all)
    find_price_list_all_max,find_price_list_all_min,find_price_list_all_avg = get_max_min_avg_in_bucket(find_price_list_all)


    user_price_fe = {

        "up0617_sparse_seq_click_ct2_list": sparse_seq(click_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_click_ct3_list": sparse_seq(click_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_click_brand_list": sparse_seq(click_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_click_ts_gap_list": sparse_seq(click_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_click_od_list": sparse_seq(click_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_click_page_id_list": sparse_seq(click_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_click_price_list_ratio": click_price_list_ratio,
        "up0617_sparse_seq_click_price_list_quantile":click_price_list_quantile,

        "up0617_sparse_seq_add_ct2_list": sparse_seq(add_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_add_ct3_list": sparse_seq(add_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_add_brand_list": sparse_seq(add_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_add_ts_gap_list": sparse_seq(add_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_add_od_list": sparse_seq(add_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_add_page_id_list": sparse_seq(add_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_add_price_list_ratio": add_price_list_ratio,
        "up0617_sparse_seq_add_price_list_quantile": add_price_list_quantile,

        "up0617_sparse_seq_order_ct2_list": sparse_seq(order_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_order_ct3_list": sparse_seq(order_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_order_brand_list": sparse_seq(order_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_order_ts_gap_list": sparse_seq(order_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_order_od_list": sparse_seq(order_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_order_page_id_list": sparse_seq(order_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_order_price_list_ratio": order_price_list_ratio,
        "up0617_sparse_seq_order_price_list_quantile": order_price_list_quantile,

        "up0617_sparse_seq_like_ct2_list": sparse_seq(like_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_like_ct3_list": sparse_seq(like_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_like_brand_list": sparse_seq(like_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_like_ts_gap_list": sparse_seq(like_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_like_od_list": sparse_seq(like_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_like_page_id_list": sparse_seq(like_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_like_price_list_ratio": like_price_list_ratio,
        "up0617_sparse_seq_like_price_list_quantile": like_price_list_quantile,

        "up0617_sparse_seq_switch_ct2_list": sparse_seq(switch_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_switch_ct3_list": sparse_seq(switch_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_switch_brand_list": sparse_seq(switch_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_switch_ts_gap_list": sparse_seq(switch_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_switch_od_list": sparse_seq(switch_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_switch_page_id_list": sparse_seq(switch_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_switch_price_list_ratio": switch_price_list_ratio,
        "up0617_sparse_seq_switch_price_list_quantile": switch_price_list_quantile,

        "up0617_sparse_seq_clicka_ct2_list": sparse_seq(clicka_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_clicka_ct3_list": sparse_seq(clicka_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_clicka_brand_list": sparse_seq(clicka_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_clicka_ts_gap_list": sparse_seq(clicka_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_clicka_od_list": sparse_seq(clicka_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_clicka_page_id_list": sparse_seq(clicka_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_clicka_price_list_ratio": clicka_price_list_ratio,
        "up0617_sparse_seq_clicka_price_list_quantile": clicka_price_list_quantile,

        "up0617_sparse_seq_clickl_ct2_list": sparse_seq(clickl_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_clickl_ct3_list": sparse_seq(clickl_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_clickl_brand_list": sparse_seq(clickl_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_clickl_ts_gap_list": sparse_seq(clickl_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_clickl_od_list": sparse_seq(clickl_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_clickl_page_id_list": sparse_seq(clickl_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_clickl_price_list_ratio": clickl_price_list_ratio,
        "up0617_sparse_seq_clickl_price_list_quantile": clickl_price_list_quantile,

        "up0617_sparse_seq_clickc_ct2_list": sparse_seq(clickc_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_clickc_ct3_list": sparse_seq(clickc_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_clickc_brand_list": sparse_seq(clickc_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_clickc_ts_gap_list": sparse_seq(clickc_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_clickc_od_list": sparse_seq(clickc_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_clickc_page_id_list": sparse_seq(clickc_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_clickc_price_list_ratio": clickc_price_list_ratio,
        "up0617_sparse_seq_clickc_price_list_quantile": clickc_price_list_quantile,

        "up0617_sparse_seq_clicks_ct2_list": sparse_seq(clicks_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_clicks_ct3_list": sparse_seq(clicks_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_clicks_brand_list": sparse_seq(clicks_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_clicks_ts_gap_list": sparse_seq(clicks_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_clicks_od_list": sparse_seq(clicks_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_clicks_page_id_list": sparse_seq(clicks_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_clicks_price_list_ratio": clicks_price_list_ratio,
        "up0617_sparse_seq_clicks_price_list_quantile": clicks_price_list_quantile,

        "up0617_sparse_seq_find_ct2_list": sparse_seq(find_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_find_ct3_list": sparse_seq(find_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_find_brand_list": sparse_seq(find_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_find_ts_gap_list": sparse_seq(find_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_find_od_list": sparse_seq(find_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_find_page_id_list": sparse_seq(find_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_find_price_list_ratio": find_price_list_ratio,
        "up0617_sparse_seq_find_price_list_quantile": find_price_list_quantile,

        "up0617_sparse_seq_same_ct2_click_ct2_list": sparse_seq(same_ct2_click_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_click_ct3_list": sparse_seq(same_ct2_click_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_click_brand_list": sparse_seq(same_ct2_click_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_click_ts_gap_list": sparse_seq(same_ct2_click_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_click_od_list": sparse_seq(same_ct2_click_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_click_page_id_list": sparse_seq(same_ct2_click_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct2_click_price_list_ratio": same_ct2_click_price_list_ratio,
        "up0617_sparse_seq_same_ct2_click_price_list_quantile": same_ct2_click_price_list_quantile,

        "up0617_sparse_seq_same_ct3_click_ct2_list": sparse_seq(same_ct3_click_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_click_ct3_list": sparse_seq(same_ct3_click_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_click_brand_list": sparse_seq(same_ct3_click_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_click_ts_gap_list": sparse_seq(same_ct3_click_ts_gap_list, 703, fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_click_od_list": sparse_seq(same_ct3_click_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_click_page_id_list": sparse_seq(same_ct3_click_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct3_click_price_list_ratio": same_ct3_click_price_list_ratio,
        "up0617_sparse_seq_same_ct3_click_price_list_quantile": same_ct3_click_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_click_ct2_list": sparse_seq(same_qfct3_click_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_click_ct3_list": sparse_seq(same_qfct3_click_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_click_brand_list": sparse_seq(same_qfct3_click_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_click_ts_gap_list": sparse_seq(same_qfct3_click_ts_gap_list, 703,fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_click_od_list": sparse_seq(same_qfct3_click_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_click_page_id_list": sparse_seq(same_qfct3_click_page_id_list, 705,fixed_length=200),
        "up0617_sparse_seq_same_qfct3_click_price_list_ratio": same_qfct3_click_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_click_price_list_quantile": same_qfct3_click_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_click_ct2_list": sparse_seq(same_qfct2_click_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_click_ct3_list": sparse_seq(same_qfct2_click_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_click_brand_list": sparse_seq(same_qfct2_click_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_click_ts_gap_list": sparse_seq(same_qfct2_click_ts_gap_list, 703,fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_click_od_list": sparse_seq(same_qfct2_click_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_click_page_id_list": sparse_seq(same_qfct2_click_page_id_list, 705,fixed_length=200),
        "up0617_sparse_seq_same_qfct2_click_price_list_ratio": same_qfct2_click_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_click_price_list_quantile": same_qfct2_click_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_click_ct2_list": sparse_seq(same_qfbrand_click_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_click_ct3_list": sparse_seq(same_qfbrand_click_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_click_brand_list": sparse_seq(same_qfbrand_click_brand_list, 702,fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_click_ts_gap_list": sparse_seq(same_qfbrand_click_ts_gap_list, 703,fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_click_od_list": sparse_seq(same_qfbrand_click_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_click_page_id_list": sparse_seq(same_qfbrand_click_page_id_list, 705,fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_click_price_list_ratio": same_qfbrand_click_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_click_price_list_quantile": same_qfbrand_click_price_list_quantile,

        "up0617_sparse_seq_same_brand_click_ct2_list": sparse_seq(same_brand_click_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_click_ct3_list": sparse_seq(same_brand_click_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_click_brand_list": sparse_seq(same_brand_click_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_brand_click_ts_gap_list": sparse_seq(same_brand_click_ts_gap_list, 703,fixed_length=200, field_func=lambda x:segment(x,ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_click_od_list": sparse_seq(same_brand_click_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_click_page_id_list": sparse_seq(same_brand_click_page_id_list, 705,fixed_length=200),
        "up0617_sparse_seq_same_brand_click_price_list_ratio": same_brand_click_price_list_ratio,
        "up0617_sparse_seq_same_brand_click_price_list_quantile": same_brand_click_price_list_quantile,

        "up0617_sparse_seq_same_ct2_add_ct2_list": sparse_seq(same_ct2_add_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_add_ct3_list": sparse_seq(same_ct2_add_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_add_brand_list": sparse_seq(same_ct2_add_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_add_ts_gap_list": sparse_seq(same_ct2_add_ts_gap_list, 703, fixed_length=200,
                                                                 field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_add_od_list": sparse_seq(same_ct2_add_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_add_page_id_list": sparse_seq(same_ct2_add_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct2_add_price_list_ratio": same_ct2_add_price_list_ratio,
        "up0617_sparse_seq_same_ct2_add_price_list_quantile": same_ct2_add_price_list_quantile,

        "up0617_sparse_seq_same_ct3_add_ct2_list": sparse_seq(same_ct3_add_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_add_ct3_list": sparse_seq(same_ct3_add_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_add_brand_list": sparse_seq(same_ct3_add_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_add_ts_gap_list": sparse_seq(same_ct3_add_ts_gap_list, 703, fixed_length=200,
                                                                 field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_add_od_list": sparse_seq(same_ct3_add_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_add_page_id_list": sparse_seq(same_ct3_add_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct3_add_price_list_ratio": same_ct3_add_price_list_ratio,
        "up0617_sparse_seq_same_ct3_add_price_list_quantile": same_ct3_add_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_add_ct2_list": sparse_seq(same_qfct3_add_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_add_ct3_list": sparse_seq(same_qfct3_add_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_add_brand_list": sparse_seq(same_qfct3_add_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_add_ts_gap_list": sparse_seq(same_qfct3_add_ts_gap_list, 703, fixed_length=200,
                                                                   field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_add_od_list": sparse_seq(same_qfct3_add_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_add_page_id_list": sparse_seq(same_qfct3_add_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_add_price_list_ratio": same_qfct3_add_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_add_price_list_quantile": same_qfct3_add_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_add_ct2_list": sparse_seq(same_qfct2_add_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_add_ct3_list": sparse_seq(same_qfct2_add_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_add_brand_list": sparse_seq(same_qfct2_add_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_add_ts_gap_list": sparse_seq(same_qfct2_add_ts_gap_list, 703, fixed_length=200,
                                                                   field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_add_od_list": sparse_seq(same_qfct2_add_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_add_page_id_list": sparse_seq(same_qfct2_add_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_add_price_list_ratio": same_qfct2_add_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_add_price_list_quantile": same_qfct2_add_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_add_ct2_list": sparse_seq(same_qfbrand_add_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_add_ct3_list": sparse_seq(same_qfbrand_add_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_add_brand_list": sparse_seq(same_qfbrand_add_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_add_ts_gap_list": sparse_seq(same_qfbrand_add_ts_gap_list, 703,
                                                                     fixed_length=200,
                                                                     field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_add_od_list": sparse_seq(same_qfbrand_add_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_add_page_id_list": sparse_seq(same_qfbrand_add_page_id_list, 705,
                                                                      fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_add_price_list_ratio": same_qfbrand_add_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_add_price_list_quantile": same_qfbrand_add_price_list_quantile,

        "up0617_sparse_seq_same_brand_add_ct2_list": sparse_seq(same_brand_add_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_add_ct3_list": sparse_seq(same_brand_add_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_add_brand_list": sparse_seq(same_brand_add_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_brand_add_ts_gap_list": sparse_seq(same_brand_add_ts_gap_list, 703, fixed_length=200,
                                                                   field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_add_od_list": sparse_seq(same_brand_add_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_add_page_id_list": sparse_seq(same_brand_add_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_brand_add_price_list_ratio": same_brand_add_price_list_ratio,
        "up0617_sparse_seq_same_brand_add_price_list_quantile": same_brand_add_price_list_quantile,

        "up0617_sparse_seq_same_ct2_order_ct2_list": sparse_seq(same_ct2_order_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_order_ct3_list": sparse_seq(same_ct2_order_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_order_brand_list": sparse_seq(same_ct2_order_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_order_ts_gap_list": sparse_seq(same_ct2_order_ts_gap_list, 703, fixed_length=200,
                                                                   field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_order_od_list": sparse_seq(same_ct2_order_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_order_page_id_list": sparse_seq(same_ct2_order_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct2_order_price_list_ratio": same_ct2_order_price_list_ratio,
        "up0617_sparse_seq_same_ct2_order_price_list_quantile": same_ct2_order_price_list_quantile,

        "up0617_sparse_seq_same_ct3_order_ct2_list": sparse_seq(same_ct3_order_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_order_ct3_list": sparse_seq(same_ct3_order_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_order_brand_list": sparse_seq(same_ct3_order_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_order_ts_gap_list": sparse_seq(same_ct3_order_ts_gap_list, 703, fixed_length=200,
                                                                   field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_order_od_list": sparse_seq(same_ct3_order_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_order_page_id_list": sparse_seq(same_ct3_order_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct3_order_price_list_ratio": same_ct3_order_price_list_ratio,
        "up0617_sparse_seq_same_ct3_order_price_list_quantile": same_ct3_order_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_order_ct2_list": sparse_seq(same_qfct3_order_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_order_ct3_list": sparse_seq(same_qfct3_order_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_order_brand_list": sparse_seq(same_qfct3_order_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_order_ts_gap_list": sparse_seq(same_qfct3_order_ts_gap_list, 703,
                                                                     fixed_length=200,
                                                                     field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_order_od_list": sparse_seq(same_qfct3_order_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_order_page_id_list": sparse_seq(same_qfct3_order_page_id_list, 705,
                                                                      fixed_length=200),
        "up0617_sparse_seq_same_qfct3_order_price_list_ratio": same_qfct3_order_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_order_price_list_quantile": same_qfct3_order_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_order_ct2_list": sparse_seq(same_qfct2_order_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_order_ct3_list": sparse_seq(same_qfct2_order_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_order_brand_list": sparse_seq(same_qfct2_order_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_order_ts_gap_list": sparse_seq(same_qfct2_order_ts_gap_list, 703,
                                                                     fixed_length=200,
                                                                     field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_order_od_list": sparse_seq(same_qfct2_order_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_order_page_id_list": sparse_seq(same_qfct2_order_page_id_list, 705,
                                                                      fixed_length=200),
        "up0617_sparse_seq_same_qfct2_order_price_list_ratio": same_qfct2_order_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_order_price_list_quantile": same_qfct2_order_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_order_ct2_list": sparse_seq(same_qfbrand_order_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_order_ct3_list": sparse_seq(same_qfbrand_order_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_order_brand_list": sparse_seq(same_qfbrand_order_brand_list, 702,
                                                                      fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_order_ts_gap_list": sparse_seq(same_qfbrand_order_ts_gap_list, 703,
                                                                       fixed_length=200, field_func=lambda x: segment(x,
                                                                                                                      ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_order_od_list": sparse_seq(same_qfbrand_order_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_order_page_id_list": sparse_seq(same_qfbrand_order_page_id_list, 705,
                                                                        fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_order_price_list_ratio": same_qfbrand_order_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_order_price_list_quantile": same_qfbrand_order_price_list_quantile,

        "up0617_sparse_seq_same_brand_order_ct2_list": sparse_seq(same_brand_order_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_order_ct3_list": sparse_seq(same_brand_order_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_order_brand_list": sparse_seq(same_brand_order_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_brand_order_ts_gap_list": sparse_seq(same_brand_order_ts_gap_list, 703,
                                                                     fixed_length=200,
                                                                     field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_order_od_list": sparse_seq(same_brand_order_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_order_page_id_list": sparse_seq(same_brand_order_page_id_list, 705,
                                                                      fixed_length=200),
        "up0617_sparse_seq_same_brand_order_price_list_ratio": same_brand_order_price_list_ratio,
        "up0617_sparse_seq_same_brand_order_price_list_quantile": same_brand_order_price_list_quantile,

        "up0617_sparse_seq_same_ct2_like_ct2_list": sparse_seq(same_ct2_like_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_like_ct3_list": sparse_seq(same_ct2_like_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_like_brand_list": sparse_seq(same_ct2_like_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_like_ts_gap_list": sparse_seq(same_ct2_like_ts_gap_list, 703, fixed_length=200,
                                                                  field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_like_od_list": sparse_seq(same_ct2_like_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_like_page_id_list": sparse_seq(same_ct2_like_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct2_like_price_list_ratio": same_ct2_like_price_list_ratio,
        "up0617_sparse_seq_same_ct2_like_price_list_quantile": same_ct2_like_price_list_quantile,

        "up0617_sparse_seq_same_ct3_like_ct2_list": sparse_seq(same_ct3_like_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_like_ct3_list": sparse_seq(same_ct3_like_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_like_brand_list": sparse_seq(same_ct3_like_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_like_ts_gap_list": sparse_seq(same_ct3_like_ts_gap_list, 703, fixed_length=200,
                                                                  field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_like_od_list": sparse_seq(same_ct3_like_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_like_page_id_list": sparse_seq(same_ct3_like_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct3_like_price_list_ratio": same_ct3_like_price_list_ratio,
        "up0617_sparse_seq_same_ct3_like_price_list_quantile": same_ct3_like_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_like_ct2_list": sparse_seq(same_qfct3_like_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_like_ct3_list": sparse_seq(same_qfct3_like_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_like_brand_list": sparse_seq(same_qfct3_like_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_like_ts_gap_list": sparse_seq(same_qfct3_like_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_like_od_list": sparse_seq(same_qfct3_like_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_like_page_id_list": sparse_seq(same_qfct3_like_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct3_like_price_list_ratio": same_qfct3_like_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_like_price_list_quantile": same_qfct3_like_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_like_ct2_list": sparse_seq(same_qfct2_like_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_like_ct3_list": sparse_seq(same_qfct2_like_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_like_brand_list": sparse_seq(same_qfct2_like_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_like_ts_gap_list": sparse_seq(same_qfct2_like_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_like_od_list": sparse_seq(same_qfct2_like_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_like_page_id_list": sparse_seq(same_qfct2_like_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct2_like_price_list_ratio": same_qfct2_like_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_like_price_list_quantile": same_qfct2_like_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_like_ct2_list": sparse_seq(same_qfbrand_like_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_like_ct3_list": sparse_seq(same_qfbrand_like_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_like_brand_list": sparse_seq(same_qfbrand_like_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_like_ts_gap_list": sparse_seq(same_qfbrand_like_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_like_od_list": sparse_seq(same_qfbrand_like_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_like_page_id_list": sparse_seq(same_qfbrand_like_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_like_price_list_ratio": same_qfbrand_like_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_like_price_list_quantile": same_qfbrand_like_price_list_quantile,

        "up0617_sparse_seq_same_brand_like_ct2_list": sparse_seq(same_brand_like_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_like_ct3_list": sparse_seq(same_brand_like_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_like_brand_list": sparse_seq(same_brand_like_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_brand_like_ts_gap_list": sparse_seq(same_brand_like_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_like_od_list": sparse_seq(same_brand_like_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_like_page_id_list": sparse_seq(same_brand_like_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_brand_like_price_list_ratio": same_brand_like_price_list_ratio,
        "up0617_sparse_seq_same_brand_like_price_list_quantile": same_brand_like_price_list_quantile,

        "up0617_sparse_seq_same_ct2_switch_ct2_list": sparse_seq(same_ct2_switch_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_switch_ct3_list": sparse_seq(same_ct2_switch_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_switch_brand_list": sparse_seq(same_ct2_switch_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_switch_ts_gap_list": sparse_seq(same_ct2_switch_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_switch_od_list": sparse_seq(same_ct2_switch_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_switch_page_id_list": sparse_seq(same_ct2_switch_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct2_switch_price_list_ratio": same_ct2_switch_price_list_ratio,
        "up0617_sparse_seq_same_ct2_switch_price_list_quantile": same_ct2_switch_price_list_quantile,

        "up0617_sparse_seq_same_ct3_switch_ct2_list": sparse_seq(same_ct3_switch_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_switch_ct3_list": sparse_seq(same_ct3_switch_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_switch_brand_list": sparse_seq(same_ct3_switch_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_switch_ts_gap_list": sparse_seq(same_ct3_switch_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_switch_od_list": sparse_seq(same_ct3_switch_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_switch_page_id_list": sparse_seq(same_ct3_switch_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct3_switch_price_list_ratio": same_ct3_switch_price_list_ratio,
        "up0617_sparse_seq_same_ct3_switch_price_list_quantile": same_ct3_switch_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_switch_ct2_list": sparse_seq(same_qfct3_switch_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_switch_ct3_list": sparse_seq(same_qfct3_switch_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_switch_brand_list": sparse_seq(same_qfct3_switch_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct3_switch_ts_gap_list": sparse_seq(same_qfct3_switch_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_switch_od_list": sparse_seq(same_qfct3_switch_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_switch_page_id_list": sparse_seq(same_qfct3_switch_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct3_switch_price_list_ratio": same_qfct3_switch_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_switch_price_list_quantile": same_qfct3_switch_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_switch_ct2_list": sparse_seq(same_qfct2_switch_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_switch_ct3_list": sparse_seq(same_qfct2_switch_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_switch_brand_list": sparse_seq(same_qfct2_switch_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct2_switch_ts_gap_list": sparse_seq(same_qfct2_switch_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_switch_od_list": sparse_seq(same_qfct2_switch_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_switch_page_id_list": sparse_seq(same_qfct2_switch_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct2_switch_price_list_ratio": same_qfct2_switch_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_switch_price_list_quantile": same_qfct2_switch_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_switch_ct2_list": sparse_seq(same_qfbrand_switch_ct2_list, 700,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_switch_ct3_list": sparse_seq(same_qfbrand_switch_ct3_list, 701,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_switch_brand_list": sparse_seq(same_qfbrand_switch_brand_list, 702,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_switch_ts_gap_list": sparse_seq(same_qfbrand_switch_ts_gap_list, 703,
                                                                        fixed_length=200,
                                                                        field_func=lambda x: segment(x,
                                                                                                     ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_switch_od_list": sparse_seq(same_qfbrand_switch_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_switch_page_id_list": sparse_seq(same_qfbrand_switch_page_id_list, 705,
                                                                         fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_switch_price_list_ratio": same_qfbrand_switch_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_switch_price_list_quantile": same_qfbrand_switch_price_list_quantile,

        "up0617_sparse_seq_same_brand_switch_ct2_list": sparse_seq(same_brand_switch_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_switch_ct3_list": sparse_seq(same_brand_switch_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_switch_brand_list": sparse_seq(same_brand_switch_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_brand_switch_ts_gap_list": sparse_seq(same_brand_switch_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_switch_od_list": sparse_seq(same_brand_switch_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_switch_page_id_list": sparse_seq(same_brand_switch_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_brand_switch_price_list_ratio": same_brand_switch_price_list_ratio,
        "up0617_sparse_seq_same_brand_switch_price_list_quantile": same_brand_switch_price_list_quantile,

        "up0617_sparse_seq_same_ct2_clicka_ct2_list": sparse_seq(same_ct2_clicka_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicka_ct3_list": sparse_seq(same_ct2_clicka_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicka_brand_list": sparse_seq(same_ct2_clicka_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicka_ts_gap_list": sparse_seq(same_ct2_clicka_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_clicka_od_list": sparse_seq(same_ct2_clicka_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicka_page_id_list": sparse_seq(same_ct2_clicka_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicka_price_list_ratio": same_ct2_clicka_price_list_ratio,
        "up0617_sparse_seq_same_ct2_clicka_price_list_quantile": same_ct2_clicka_price_list_quantile,

        "up0617_sparse_seq_same_ct3_clicka_ct2_list": sparse_seq(same_ct3_clicka_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicka_ct3_list": sparse_seq(same_ct3_clicka_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicka_brand_list": sparse_seq(same_ct3_clicka_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicka_ts_gap_list": sparse_seq(same_ct3_clicka_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_clicka_od_list": sparse_seq(same_ct3_clicka_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicka_page_id_list": sparse_seq(same_ct3_clicka_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicka_price_list_ratio": same_ct3_clicka_price_list_ratio,
        "up0617_sparse_seq_same_ct3_clicka_price_list_quantile": same_ct3_clicka_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_clicka_ct2_list": sparse_seq(same_qfct3_clicka_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicka_ct3_list": sparse_seq(same_qfct3_clicka_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicka_brand_list": sparse_seq(same_qfct3_clicka_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicka_ts_gap_list": sparse_seq(same_qfct3_clicka_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_clicka_od_list": sparse_seq(same_qfct3_clicka_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicka_page_id_list": sparse_seq(same_qfct3_clicka_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicka_price_list_ratio": same_qfct3_clicka_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_clicka_price_list_quantile": same_qfct3_clicka_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_clicka_ct2_list": sparse_seq(same_qfct2_clicka_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicka_ct3_list": sparse_seq(same_qfct2_clicka_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicka_brand_list": sparse_seq(same_qfct2_clicka_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicka_ts_gap_list": sparse_seq(same_qfct2_clicka_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_clicka_od_list": sparse_seq(same_qfct2_clicka_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicka_page_id_list": sparse_seq(same_qfct2_clicka_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicka_price_list_ratio": same_qfct2_clicka_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_clicka_price_list_quantile": same_qfct2_clicka_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_clicka_ct2_list": sparse_seq(same_qfbrand_clicka_ct2_list, 700,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicka_ct3_list": sparse_seq(same_qfbrand_clicka_ct3_list, 701,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicka_brand_list": sparse_seq(same_qfbrand_clicka_brand_list, 702,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicka_ts_gap_list": sparse_seq(same_qfbrand_clicka_ts_gap_list, 703,
                                                                        fixed_length=200,
                                                                        field_func=lambda x: segment(x,
                                                                                                     ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_clicka_od_list": sparse_seq(same_qfbrand_clicka_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicka_page_id_list": sparse_seq(same_qfbrand_clicka_page_id_list, 705,
                                                                         fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicka_price_list_ratio": same_qfbrand_clicka_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_clicka_price_list_quantile": same_qfbrand_clicka_price_list_quantile,

        "up0617_sparse_seq_same_brand_clicka_ct2_list": sparse_seq(same_brand_clicka_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_clicka_ct3_list": sparse_seq(same_brand_clicka_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_clicka_brand_list": sparse_seq(same_brand_clicka_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_brand_clicka_ts_gap_list": sparse_seq(same_brand_clicka_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_clicka_od_list": sparse_seq(same_brand_clicka_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_clicka_page_id_list": sparse_seq(same_brand_clicka_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_brand_clicka_price_list_ratio": same_brand_clicka_price_list_ratio,
        "up0617_sparse_seq_same_brand_clicka_price_list_quantile": same_brand_clicka_price_list_quantile,

        "up0617_sparse_seq_same_ct2_clickl_ct2_list": sparse_seq(same_ct2_clickl_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickl_ct3_list": sparse_seq(same_ct2_clickl_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickl_brand_list": sparse_seq(same_ct2_clickl_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickl_ts_gap_list": sparse_seq(same_ct2_clickl_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_clickl_od_list": sparse_seq(same_ct2_clickl_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickl_page_id_list": sparse_seq(same_ct2_clickl_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickl_price_list_ratio": same_ct2_clickl_price_list_ratio,
        "up0617_sparse_seq_same_ct2_clickl_price_list_quantile": same_ct2_clickl_price_list_quantile,

        "up0617_sparse_seq_same_ct3_clickl_ct2_list": sparse_seq(same_ct3_clickl_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickl_ct3_list": sparse_seq(same_ct3_clickl_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickl_brand_list": sparse_seq(same_ct3_clickl_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickl_ts_gap_list": sparse_seq(same_ct3_clickl_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_clickl_od_list": sparse_seq(same_ct3_clickl_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickl_page_id_list": sparse_seq(same_ct3_clickl_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickl_price_list_ratio": same_ct3_clickl_price_list_ratio,
        "up0617_sparse_seq_same_ct3_clickl_price_list_quantile": same_ct3_clickl_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_clickl_ct2_list": sparse_seq(same_qfct3_clickl_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickl_ct3_list": sparse_seq(same_qfct3_clickl_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickl_brand_list": sparse_seq(same_qfct3_clickl_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickl_ts_gap_list": sparse_seq(same_qfct3_clickl_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_clickl_od_list": sparse_seq(same_qfct3_clickl_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickl_page_id_list": sparse_seq(same_qfct3_clickl_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickl_price_list_ratio": same_qfct3_clickl_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_clickl_price_list_quantile": same_qfct3_clickl_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_clickl_ct2_list": sparse_seq(same_qfct2_clickl_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickl_ct3_list": sparse_seq(same_qfct2_clickl_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickl_brand_list": sparse_seq(same_qfct2_clickl_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickl_ts_gap_list": sparse_seq(same_qfct2_clickl_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_clickl_od_list": sparse_seq(same_qfct2_clickl_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickl_page_id_list": sparse_seq(same_qfct2_clickl_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickl_price_list_ratio": same_qfct2_clickl_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_clickl_price_list_quantile": same_qfct2_clickl_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_clickl_ct2_list": sparse_seq(same_qfbrand_clickl_ct2_list, 700,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickl_ct3_list": sparse_seq(same_qfbrand_clickl_ct3_list, 701,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickl_brand_list": sparse_seq(same_qfbrand_clickl_brand_list, 702,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickl_ts_gap_list": sparse_seq(same_qfbrand_clickl_ts_gap_list, 703,
                                                                        fixed_length=200,
                                                                        field_func=lambda x: segment(x,
                                                                                                     ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_clickl_od_list": sparse_seq(same_qfbrand_clickl_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickl_page_id_list": sparse_seq(same_qfbrand_clickl_page_id_list, 705,
                                                                         fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickl_price_list_ratio": same_qfbrand_clickl_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_clickl_price_list_quantile": same_qfbrand_clickl_price_list_quantile,

        "up0617_sparse_seq_same_brand_clickl_ct2_list": sparse_seq(same_brand_clickl_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_clickl_ct3_list": sparse_seq(same_brand_clickl_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_clickl_brand_list": sparse_seq(same_brand_clickl_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_brand_clickl_ts_gap_list": sparse_seq(same_brand_clickl_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_clickl_od_list": sparse_seq(same_brand_clickl_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_clickl_page_id_list": sparse_seq(same_brand_clickl_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_brand_clickl_price_list_ratio": same_brand_clickl_price_list_ratio,
        "up0617_sparse_seq_same_brand_clickl_price_list_quantile": same_brand_clickl_price_list_quantile,

        "up0617_sparse_seq_same_ct2_clickc_ct2_list": sparse_seq(same_ct2_clickc_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickc_ct3_list": sparse_seq(same_ct2_clickc_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickc_brand_list": sparse_seq(same_ct2_clickc_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickc_ts_gap_list": sparse_seq(same_ct2_clickc_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_clickc_od_list": sparse_seq(same_ct2_clickc_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickc_page_id_list": sparse_seq(same_ct2_clickc_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct2_clickc_price_list_ratio": same_ct2_clickc_price_list_ratio,
        "up0617_sparse_seq_same_ct2_clickc_price_list_quantile": same_ct2_clickc_price_list_quantile,

        "up0617_sparse_seq_same_ct3_clickc_ct2_list": sparse_seq(same_ct3_clickc_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickc_ct3_list": sparse_seq(same_ct3_clickc_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickc_brand_list": sparse_seq(same_ct3_clickc_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickc_ts_gap_list": sparse_seq(same_ct3_clickc_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_clickc_od_list": sparse_seq(same_ct3_clickc_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickc_page_id_list": sparse_seq(same_ct3_clickc_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct3_clickc_price_list_ratio": same_ct3_clickc_price_list_ratio,
        "up0617_sparse_seq_same_ct3_clickc_price_list_quantile": same_ct3_clickc_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_clickc_ct2_list": sparse_seq(same_qfct3_clickc_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickc_ct3_list": sparse_seq(same_qfct3_clickc_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickc_brand_list": sparse_seq(same_qfct3_clickc_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickc_ts_gap_list": sparse_seq(same_qfct3_clickc_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_clickc_od_list": sparse_seq(same_qfct3_clickc_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickc_page_id_list": sparse_seq(same_qfct3_clickc_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clickc_price_list_ratio": same_qfct3_clickc_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_clickc_price_list_quantile": same_qfct3_clickc_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_clickc_ct2_list": sparse_seq(same_qfct2_clickc_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickc_ct3_list": sparse_seq(same_qfct2_clickc_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickc_brand_list": sparse_seq(same_qfct2_clickc_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickc_ts_gap_list": sparse_seq(same_qfct2_clickc_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_clickc_od_list": sparse_seq(same_qfct2_clickc_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickc_page_id_list": sparse_seq(same_qfct2_clickc_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clickc_price_list_ratio": same_qfct2_clickc_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_clickc_price_list_quantile": same_qfct2_clickc_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_clickc_ct2_list": sparse_seq(same_qfbrand_clickc_ct2_list, 700,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickc_ct3_list": sparse_seq(same_qfbrand_clickc_ct3_list, 701,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickc_brand_list": sparse_seq(same_qfbrand_clickc_brand_list, 702,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickc_ts_gap_list": sparse_seq(same_qfbrand_clickc_ts_gap_list, 703,
                                                                        fixed_length=200,
                                                                        field_func=lambda x: segment(x,
                                                                                                     ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_clickc_od_list": sparse_seq(same_qfbrand_clickc_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickc_page_id_list": sparse_seq(same_qfbrand_clickc_page_id_list, 705,
                                                                         fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clickc_price_list_ratio": same_qfbrand_clickc_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_clickc_price_list_quantile": same_qfbrand_clickc_price_list_quantile,

        "up0617_sparse_seq_same_brand_clickc_ct2_list": sparse_seq(same_brand_clickc_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_clickc_ct3_list": sparse_seq(same_brand_clickc_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_clickc_brand_list": sparse_seq(same_brand_clickc_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_brand_clickc_ts_gap_list": sparse_seq(same_brand_clickc_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_clickc_od_list": sparse_seq(same_brand_clickc_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_clickc_page_id_list": sparse_seq(same_brand_clickc_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_brand_clickc_price_list_ratio": same_brand_clickc_price_list_ratio,
        "up0617_sparse_seq_same_brand_clickc_price_list_quantile": same_brand_clickc_price_list_quantile,

        "up0617_sparse_seq_same_ct2_clicks_ct2_list": sparse_seq(same_ct2_clicks_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicks_ct3_list": sparse_seq(same_ct2_clicks_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicks_brand_list": sparse_seq(same_ct2_clicks_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicks_ts_gap_list": sparse_seq(same_ct2_clicks_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_clicks_od_list": sparse_seq(same_ct2_clicks_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicks_page_id_list": sparse_seq(same_ct2_clicks_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct2_clicks_price_list_ratio": same_ct2_clicks_price_list_ratio,
        "up0617_sparse_seq_same_ct2_clicks_price_list_quantile": same_ct2_clicks_price_list_quantile,

        "up0617_sparse_seq_same_ct3_clicks_ct2_list": sparse_seq(same_ct3_clicks_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicks_ct3_list": sparse_seq(same_ct3_clicks_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicks_brand_list": sparse_seq(same_ct3_clicks_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicks_ts_gap_list": sparse_seq(same_ct3_clicks_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_clicks_od_list": sparse_seq(same_ct3_clicks_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicks_page_id_list": sparse_seq(same_ct3_clicks_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_ct3_clicks_price_list_ratio": same_ct3_clicks_price_list_ratio,
        "up0617_sparse_seq_same_ct3_clicks_price_list_quantile": same_ct3_clicks_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_clicks_ct2_list": sparse_seq(same_qfct3_clicks_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicks_ct3_list": sparse_seq(same_qfct3_clicks_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicks_brand_list": sparse_seq(same_qfct3_clicks_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicks_ts_gap_list": sparse_seq(same_qfct3_clicks_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_clicks_od_list": sparse_seq(same_qfct3_clicks_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicks_page_id_list": sparse_seq(same_qfct3_clicks_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct3_clicks_price_list_ratio": same_qfct3_clicks_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_clicks_price_list_quantile": same_qfct3_clicks_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_clicks_ct2_list": sparse_seq(same_qfct2_clicks_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicks_ct3_list": sparse_seq(same_qfct2_clicks_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicks_brand_list": sparse_seq(same_qfct2_clicks_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicks_ts_gap_list": sparse_seq(same_qfct2_clicks_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_clicks_od_list": sparse_seq(same_qfct2_clicks_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicks_page_id_list": sparse_seq(same_qfct2_clicks_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfct2_clicks_price_list_ratio": same_qfct2_clicks_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_clicks_price_list_quantile": same_qfct2_clicks_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_clicks_ct2_list": sparse_seq(same_qfbrand_clicks_ct2_list, 700,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicks_ct3_list": sparse_seq(same_qfbrand_clicks_ct3_list, 701,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicks_brand_list": sparse_seq(same_qfbrand_clicks_brand_list, 702,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicks_ts_gap_list": sparse_seq(same_qfbrand_clicks_ts_gap_list, 703,
                                                                        fixed_length=200,
                                                                        field_func=lambda x: segment(x,
                                                                                                     ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_clicks_od_list": sparse_seq(same_qfbrand_clicks_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicks_page_id_list": sparse_seq(same_qfbrand_clicks_page_id_list, 705,
                                                                         fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_clicks_price_list_ratio": same_qfbrand_clicks_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_clicks_price_list_quantile": same_qfbrand_clicks_price_list_quantile,

        "up0617_sparse_seq_same_brand_clicks_ct2_list": sparse_seq(same_brand_clicks_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_clicks_ct3_list": sparse_seq(same_brand_clicks_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_clicks_brand_list": sparse_seq(same_brand_clicks_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_brand_clicks_ts_gap_list": sparse_seq(same_brand_clicks_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_clicks_od_list": sparse_seq(same_brand_clicks_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_clicks_page_id_list": sparse_seq(same_brand_clicks_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_brand_clicks_price_list_ratio": same_brand_clicks_price_list_ratio,
        "up0617_sparse_seq_same_brand_clicks_price_list_quantile": same_brand_clicks_price_list_quantile,

        "up0617_sparse_seq_same_ct2_find_ct2_list": sparse_seq(same_ct2_find_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct2_find_ct3_list": sparse_seq(same_ct2_find_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct2_find_brand_list": sparse_seq(same_ct2_find_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct2_find_ts_gap_list": sparse_seq(same_ct2_find_ts_gap_list, 703, fixed_length=200,
                                                                  field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct2_find_od_list": sparse_seq(same_ct2_find_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct2_find_page_id_list": sparse_seq(same_ct2_find_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct2_find_price_list_ratio": same_ct2_find_price_list_ratio,
        "up0617_sparse_seq_same_ct2_find_price_list_quantile": same_ct2_find_price_list_quantile,

        "up0617_sparse_seq_same_ct3_find_ct2_list": sparse_seq(same_ct3_find_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_ct3_find_ct3_list": sparse_seq(same_ct3_find_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_ct3_find_brand_list": sparse_seq(same_ct3_find_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_ct3_find_ts_gap_list": sparse_seq(same_ct3_find_ts_gap_list, 703, fixed_length=200,
                                                                  field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_ct3_find_od_list": sparse_seq(same_ct3_find_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_ct3_find_page_id_list": sparse_seq(same_ct3_find_page_id_list, 705, fixed_length=200),
        "up0617_sparse_seq_same_ct3_find_price_list_ratio": same_ct3_find_price_list_ratio,
        "up0617_sparse_seq_same_ct3_find_price_list_quantile": same_ct3_find_price_list_quantile,

        "up0617_sparse_seq_same_qfct3_find_ct2_list": sparse_seq(same_qfct3_find_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_find_ct3_list": sparse_seq(same_qfct3_find_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_find_brand_list": sparse_seq(same_qfct3_find_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_find_ts_gap_list": sparse_seq(same_qfct3_find_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct3_find_od_list": sparse_seq(same_qfct3_find_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct3_find_page_id_list": sparse_seq(same_qfct3_find_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct3_find_price_list_ratio": same_qfct3_find_price_list_ratio,
        "up0617_sparse_seq_same_qfct3_find_price_list_quantile": same_qfct3_find_price_list_quantile,

        "up0617_sparse_seq_same_qfct2_find_ct2_list": sparse_seq(same_qfct2_find_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_find_ct3_list": sparse_seq(same_qfct2_find_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_find_brand_list": sparse_seq(same_qfct2_find_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_find_ts_gap_list": sparse_seq(same_qfct2_find_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfct2_find_od_list": sparse_seq(same_qfct2_find_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfct2_find_page_id_list": sparse_seq(same_qfct2_find_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfct2_find_price_list_ratio": same_qfct2_find_price_list_ratio,
        "up0617_sparse_seq_same_qfct2_find_price_list_quantile": same_qfct2_find_price_list_quantile,

        "up0617_sparse_seq_same_qfbrand_find_ct2_list": sparse_seq(same_qfbrand_find_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_find_ct3_list": sparse_seq(same_qfbrand_find_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_find_brand_list": sparse_seq(same_qfbrand_find_brand_list, 702,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_find_ts_gap_list": sparse_seq(same_qfbrand_find_ts_gap_list, 703,
                                                                      fixed_length=200,
                                                                      field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_qfbrand_find_od_list": sparse_seq(same_qfbrand_find_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_find_page_id_list": sparse_seq(same_qfbrand_find_page_id_list, 705,
                                                                       fixed_length=200),
        "up0617_sparse_seq_same_qfbrand_find_price_list_ratio": same_qfbrand_find_price_list_ratio,
        "up0617_sparse_seq_same_qfbrand_find_price_list_quantile": same_qfbrand_find_price_list_quantile,

        "up0617_sparse_seq_same_brand_find_ct2_list": sparse_seq(same_brand_find_ct2_list, 700, fixed_length=200),
        "up0617_sparse_seq_same_brand_find_ct3_list": sparse_seq(same_brand_find_ct3_list, 701, fixed_length=200),
        "up0617_sparse_seq_same_brand_find_brand_list": sparse_seq(same_brand_find_brand_list, 702, fixed_length=200),
        "up0617_sparse_seq_same_brand_find_ts_gap_list": sparse_seq(same_brand_find_ts_gap_list, 703, fixed_length=200,
                                                                    field_func=lambda x: segment(x, ts_gap_buckects)),
        "up0617_sparse_seq_same_brand_find_od_list": sparse_seq(same_brand_find_od_list, 704, fixed_length=200),
        "up0617_sparse_seq_same_brand_find_page_id_list": sparse_seq(same_brand_find_page_id_list, 705,
                                                                     fixed_length=200),
        "up0617_sparse_seq_same_brand_find_price_list_ratio": same_brand_find_price_list_ratio,
        "up0617_sparse_seq_same_brand_find_price_list_quantile": same_brand_find_price_list_quantile,

    }









