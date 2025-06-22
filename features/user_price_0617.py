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

def get_raw_seq_withou_return_goods_v4(
    seq_1: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    reject_goods_set: Union[Set, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    timestamp: Union[PrimitiveVar, str, int, float],
    field_func1: Callable,
    field_func2: Callable,
    field_func3: Callable,
    res_type: Type,
) -> List:
    res = res_type.variable()
    res: res_type = loop(seq_1,
            lambda i: i < seq_1.size(),
            lambda i:cond(logical_and(logical_not(reject_goods_set.contain(field_func1(seq_1[i]))), field_func3(seq_1[i]) < timestamp),
                  cond_true = lambda: res.append(field_func2(seq_1[i])),),
    )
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


def create_user_price0617(user: UserSchema,user_10061: UserSchema,user_rt: UserRTSchema,context: ContextSchema,feedback: QueryFeedbackSchema,
                             qp: QueryProcessInfoSchema,query_price: QueryPriceSchema,query_avg_price: QueryAvgPriceSchema,fe: FeatureExtract):
    now_time = context.timestamp
    # reject_goods_set = fetch_set(user.seq_return, lambda x: x.goods_id, UI64Set)
    reject_goods_set = Set()
    #
    rt_click_timestamp_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.timestamp, F32List)
    rt_like_timestamp_list = fetch_seq(user_rt.user_like_item.item_info, lambda x: x.timestamp, F32List)
    rt_add_timestamp_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.timestamp, F32List)
    rt_order_timestamp_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.timestamp, F32List)
    rt_adclick_timestamp_list = fetch_seq(user_rt.user_ad_click_items.item_info, lambda x: x.timestamp, F32List)
    rt_clickbrand_timestamp_list = fetch_seq(user_rt.userClickBrandItem.item_info, lambda x: x.timestamp, F32List)
    rt_out_timestamp_list = fetch_seq(user_rt.user_outside_click_items.item_info, lambda x: x.timestamp, F32List)
    rt_clickc_timestamp_list = fetch_seq(user_rt.user_click_comment.item_info, lambda x: x.timestamp, F32List)
    rt_clickqa_timestamp_list = fetch_seq(user_rt.user_click_question_answer.item_info, lambda x: x.timestamp, F32List)
    rt_clickl_timestamp_list = fetch_seq(user_rt.user_click_large_pic.item_info, lambda x: x.timestamp, F32List)
    rt_find_timestamp_list = fetch_seq(user_rt.user_find_similar.item_info, lambda x: x.timestamp, F32List)
    rt_switch_timestamp_list = fetch_seq(user_rt.user_switch_color.item_info, lambda x: x.timestamp, F32List)
    rt_clickcs_timestamp_list = fetch_seq(user_rt.user_click_customer_service.item_info, lambda x: x.timestamp, F32List)
    last_rt_click_timestamp = rt_click_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_like_timestamp = rt_like_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_add_timestamp = rt_add_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_order_timestamp = rt_order_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_adclick_timestamp = rt_adclick_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_clickbrand_timestamp = rt_clickbrand_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_out_timestamp = rt_out_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_clickc_timestamp = rt_clickc_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_clickqa_timestamp = rt_clickqa_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_clickl_timestamp = rt_clickl_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_find_timestamp = rt_find_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_switch_timestamp = rt_switch_timestamp_list.get_by_index(-1, 9999999999)
    last_rt_clickcs_timestamp = rt_clickcs_timestamp_list.get_by_index(-1, 9999999999)

    # 实时价格序列
    rt_click_price_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.price, F32List)
    rt_like_price_list = fetch_seq(user_rt.user_like_item.item_info, lambda x: x.price, F32List)
    rt_add_price_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.price, F32List)
    rt_order_price_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.price, F32List)
    rt_adclick_price_list = fetch_seq(user_rt.user_ad_click_items.item_info, lambda x: x.price, F32List)
    rt_clickbrand_price_list = fetch_seq(user_rt.userClickBrandItem.item_info, lambda x: x.price, F32List)
    rt_out_price_list = fetch_seq(user_rt.user_outside_click_items.item_info, lambda x: x.price, F32List)
    rt_clickc_price_list = fetch_seq(user_rt.user_click_comment.item_info, lambda x: x.price, F32List)
    rt_clickqa_price_list = fetch_seq(user_rt.user_click_question_answer.item_info, lambda x: x.price, F32List)
    rt_clickl_price_list = fetch_seq(user_rt.user_click_large_pic.item_info, lambda x: x.price, F32List)
    rt_find_price_list = fetch_seq(user_rt.user_find_similar.item_info, lambda x: x.price, F32List)
    rt_switch_price_list = fetch_seq(user_rt.user_switch_color.item_info, lambda x: x.price, F32List)
    rt_clickcs_price_list = fetch_seq(user_rt.user_click_customer_service.item_info, lambda x: x.price, F32List)
    #
    rt_click_cat3_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.cat3_id, UI32List)
    rt_like_cat3_id_list = fetch_seq(user_rt.user_like_item.item_info, lambda x: x.cat3_id, UI32List)
    rt_add_cat3_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.cat3_id, UI32List)
    rt_order_cat3_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.cat3_id, UI32List)
    rt_adclick_cat3_id_list = fetch_seq(user_rt.user_ad_click_items.item_info, lambda x: x.cat3_id, UI32List)
    rt_clickbrand_cat3_id_list = fetch_seq(user_rt.userClickBrandItem.item_info, lambda x: x.cat3_id, UI32List)
    rt_out_cat3_id_list = fetch_seq(user_rt.user_outside_click_items.item_info, lambda x: x.cat3_id, UI32List)
    rt_clickc_cat3_id_list = fetch_seq(user_rt.user_click_comment.item_info, lambda x: x.cat3_id, UI32List)
    rt_clickqa_cat3_id_list = fetch_seq(user_rt.user_click_question_answer.item_info, lambda x: x.cat3_id, UI32List)
    rt_clickl_cat3_id_list = fetch_seq(user_rt.user_click_large_pic.item_info, lambda x: x.cat3_id, UI32List)
    rt_find_cat3_id_list = fetch_seq(user_rt.user_find_similar.item_info, lambda x: x.cat3_id, UI32List)
    rt_switch_cat3_id_list = fetch_seq(user_rt.user_switch_color.item_info, lambda x: x.cat3_id, UI32List)
    rt_clickcs_cat3_id_list = fetch_seq(user_rt.user_click_customer_service.item_info, lambda x: x.cat3_id, UI32List)
    #
    rt_click_cat2_id_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.cat2_id, UI32List)
    rt_like_cat2_id_list = fetch_seq(user_rt.user_like_item.item_info, lambda x: x.cat2_id, UI32List)
    rt_add_cat2_id_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.cat2_id, UI32List)
    rt_order_cat2_id_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.cat2_id, UI32List)
    rt_adclick_cat2_id_list = fetch_seq(user_rt.user_ad_click_items.item_info, lambda x: x.cat2_id, UI32List)
    rt_clickbrand_cat2_id_list = fetch_seq(user_rt.userClickBrandItem.item_info, lambda x: x.cat2_id, UI32List)
    rt_out_cat2_id_list = fetch_seq(user_rt.user_outside_click_items.item_info, lambda x: x.cat2_id, UI32List)
    rt_clickc_cat2_id_list = fetch_seq(user_rt.user_click_comment.item_info, lambda x: x.cat2_id, UI32List)
    rt_clickqa_cat2_id_list = fetch_seq(user_rt.user_click_question_answer.item_info, lambda x: x.cat2_id, UI32List)
    rt_clickl_cat2_id_list = fetch_seq(user_rt.user_click_large_pic.item_info, lambda x: x.cat2_id, UI32List)
    rt_find_cat2_id_list = fetch_seq(user_rt.user_find_similar.item_info, lambda x: x.cat2_id, UI32List)
    rt_switch_cat2_id_list = fetch_seq(user_rt.user_switch_color.item_info, lambda x: x.cat2_id, UI32List)
    rt_clickcs_cat2_id_list = fetch_seq(user_rt.user_click_customer_service.item_info, lambda x: x.cat2_id, UI32List)
    #
    rt_click_brand_sn_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.brand_sn, UI32List)
    rt_like_brand_sn_list = fetch_seq(user_rt.user_like_item.item_info, lambda x: x.brand_sn, UI32List)
    rt_add_brand_sn_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.brand_sn, UI32List)
    rt_order_brand_sn_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.brand_sn, UI32List)
    rt_adclick_brand_sn_list = fetch_seq(user_rt.user_ad_click_items.item_info, lambda x: x.brand_sn, UI32List)
    rt_clickbrand_brand_sn_list = fetch_seq(user_rt.userClickBrandItem.item_info, lambda x: x.brand_sn, UI32List)
    rt_out_brand_sn_list = fetch_seq(user_rt.user_outside_click_items.item_info, lambda x: x.brand_sn, UI32List)
    rt_clickc_brand_sn_list = fetch_seq(user_rt.user_click_comment.item_info, lambda x: x.brand_sn, UI32List)
    rt_clickqa_brand_sn_list = fetch_seq(user_rt.user_click_question_answer.item_info, lambda x: x.brand_sn, UI32List)
    rt_clickl_brand_sn_list = fetch_seq(user_rt.user_click_large_pic.item_info, lambda x: x.brand_sn, UI32List)
    rt_find_brand_sn_list = fetch_seq(user_rt.user_find_similar.item_info, lambda x: x.brand_sn, UI32List)
    rt_switch_brand_sn_list = fetch_seq(user_rt.user_switch_color.item_info, lambda x: x.brand_sn, UI32List)
    rt_clickcs_brand_sn_list = fetch_seq(user_rt.user_click_customer_service.item_info, lambda x: x.brand_sn, UI32List)

    # 长期价格序列
    long_click_price_list = fetch_seq(user_10061.seq_click_v2.item_info,lambda x: x.price, F32List)
    long_add_price_list = fetch_seq(user_10061.seq_cart_v2.item_info,lambda x: x.price, F32List)
    long_order_price_list = fetch_seq(user_10061.seq_order_v2.item_info,lambda x: x.price, F32List)
    long_collectg_price_list = fetch_seq(user_10061.seq_collect_v2.item_info,lambda x: x.price, F32List)
    long_collectb_price_list = fetch_seq(user_10061.seq_collect_brandsn_v2.item_info,lambda x: x.price, F32List)
    long_switch_price_list = fetch_seq(user_10061.seq_switch_color.item_info,lambda x: x.price, F32List)
    long_clickc_price_list = fetch_seq(user_10061.seq_click_comment.item_info,lambda x: x.price, F32List)
    long_clickqa_price_list = fetch_seq(user_10061.seq_click_question_answer.item_info,lambda x: x.price, F32List)
    long_clickcs_price_list = fetch_seq(user_10061.seq_click_customer_service.item_info,lambda x: x.price, F32List)
    long_clickl_price_list = fetch_seq(user_10061.seq_click_large_pic.item_info,lambda x: x.price, F32List)
    long_clickp_price_list = fetch_seq(user_10061.seq_positive_comment.item_info,lambda x: x.price, F32List)
    long_clickn_price_list = fetch_seq(user_10061.seq_negative_comment.item_info,lambda x: x.price, F32List)
    long_find_price_list = fetch_seq(user_10061.seq_find_similar.item_info,lambda x: x.price, F32List)
    # 长期cat3_id
    long_click_cat3_id_list = fetch_seq(user_10061.seq_click_v2.item_info,lambda x: x.cat3_id, UI32List)
    long_add_cat3_id_list = fetch_seq(user_10061.seq_cart_v2.item_info,lambda x: x.cat3_id, UI32List)
    long_order_cat3_id_list = fetch_seq(user_10061.seq_order_v2.item_info,lambda x: x.cat3_id, UI32List)
    long_collectg_cat3_id_list = fetch_seq(user_10061.seq_collect_v2.item_info,lambda x: x.cat3_id, UI32List)
    long_collectb_cat3_id_list = fetch_seq(user_10061.seq_collect_brandsn_v2.item_info,lambda x: x.cat3_id, UI32List)
    long_switch_cat3_id_list = fetch_seq(user_10061.seq_switch_color.item_info,lambda x: x.cat3_id, UI32List)
    long_clickc_cat3_id_list = fetch_seq(user_10061.seq_click_comment.item_info,lambda x: x.cat3_id, UI32List)
    long_clickqa_cat3_id_list = fetch_seq(user_10061.seq_click_question_answer.item_info,lambda x: x.cat3_id, UI32List)
    long_clickcs_cat3_id_list = fetch_seq(user_10061.seq_click_customer_service.item_info,lambda x: x.cat3_id, UI32List)
    long_clickl_cat3_id_list = fetch_seq(user_10061.seq_click_large_pic.item_info,lambda x: x.cat3_id, UI32List)
    long_clickp_cat3_id_list = fetch_seq(user_10061.seq_positive_comment.item_info,lambda x: x.cat3_id, UI32List)
    long_clickn_cat3_id_list = fetch_seq(user_10061.seq_negative_comment.item_info,lambda x: x.cat3_id, UI32List)
    long_find_cat3_id_list = fetch_seq(user_10061.seq_find_similar.item_info,lambda x: x.cat3_id, UI32List)
    # 长期cat2_id
    long_click_cat2_id_list = fetch_seq(user_10061.seq_click_v2.item_info,lambda x: x.cat2_id, UI32List)
    long_add_cat2_id_list = fetch_seq(user_10061.seq_cart_v2.item_info,lambda x: x.cat2_id, UI32List)
    long_order_cat2_id_list = fetch_seq(user_10061.seq_order_v2.item_info,lambda x: x.cat2_id, UI32List)
    long_collectg_cat2_id_list = fetch_seq(user_10061.seq_collect_v2.item_info,lambda x: x.cat2_id, UI32List)
    long_collectb_cat2_id_list = fetch_seq(user_10061.seq_collect_brandsn_v2.item_info,lambda x: x.cat2_id, UI32List)
    long_switch_cat2_id_list = fetch_seq(user_10061.seq_switch_color.item_info,lambda x: x.cat2_id, UI32List)
    long_clickc_cat2_id_list = fetch_seq(user_10061.seq_click_comment.item_info,lambda x: x.cat2_id, UI32List)
    long_clickqa_cat2_id_list = fetch_seq(user_10061.seq_click_question_answer.item_info,lambda x: x.cat2_id, UI32List)
    long_clickcs_cat2_id_list = fetch_seq(user_10061.seq_click_customer_service.item_info,lambda x: x.cat2_id, UI32List)
    long_clickl_cat2_id_list = fetch_seq(user_10061.seq_click_large_pic.item_info,lambda x: x.cat2_id, UI32List)
    long_clickp_cat2_id_list = fetch_seq(user_10061.seq_positive_comment.item_info,lambda x: x.cat2_id, UI32List)
    long_clickn_cat2_id_list = fetch_seq(user_10061.seq_negative_comment.item_info,lambda x: x.cat2_id, UI32List)
    long_find_cat2_id_list = fetch_seq(user_10061.seq_find_similar.item_info,lambda x: x.cat2_id, UI32List)
    # 长期brand_sn
    long_click_brand_sn_list = fetch_seq(user_10061.seq_click_v2.item_info,lambda x: x.brand_sn, UI32List)
    long_add_brand_sn_list = fetch_seq(user_10061.seq_cart_v2.item_info,lambda x: x.brand_sn, UI32List)
    long_order_brand_sn_list = fetch_seq(user_10061.seq_order_v2.item_info,lambda x: x.brand_sn, UI32List)
    long_collectg_brand_sn_list = fetch_seq(user_10061.seq_collect_v2.item_info,lambda x: x.brand_sn, UI32List)
    long_collectb_brand_sn_list = fetch_seq(user_10061.seq_collect_brandsn_v2.item_info,lambda x: x.brand_sn, UI32List)
    long_switch_brand_sn_list = fetch_seq(user_10061.seq_switch_color.item_info,lambda x: x.brand_sn, UI32List)
    long_clickc_brand_sn_list = fetch_seq(user_10061.seq_click_comment.item_info,lambda x: x.brand_sn, UI32List)
    long_clickqa_brand_sn_list = fetch_seq(user_10061.seq_click_question_answer.item_info,lambda x: x.brand_sn, UI32List)
    long_clickcs_brand_sn_list = fetch_seq(user_10061.seq_click_customer_service.item_info,lambda x: x.brand_sn, UI32List)
    long_clickl_brand_sn_list = fetch_seq(user_10061.seq_click_large_pic.item_info,lambda x: x.brand_sn, UI32List)
    long_clickp_brand_sn_list = fetch_seq(user_10061.seq_positive_comment.item_info,lambda x: x.brand_sn, UI32List)
    long_clickn_brand_sn_list = fetch_seq(user_10061.seq_negative_comment.item_info,lambda x: x.brand_sn, UI32List)
    long_find_brand_sn_list = fetch_seq(user_10061.seq_find_similar.item_info,lambda x: x.brand_sn, UI32List)

    # query的触发key
    qp_cat2_int32 = qp.query_proc_intent.cate2
    qp_cat3_int32_list = qp.query_process_result.cat3
    qp_brand_int64_list = qp.query_process_result.confident_brandsns
    qf_cat3_int32 = feedback.v3_max_score_cat3_id
    qf_cat2_int32 = feedback.v6_max_score_cat2_id
    qf_brand_int32 = feedback.max_score_brandsn

    # qp_cat2_int32 hard_search
    long_click_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_click_price_list,long_click_cat2_id_list)
    long_add_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_add_price_list,long_add_cat2_id_list)
    long_order_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_order_price_list,long_order_cat2_id_list)
    long_collectg_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_collectg_price_list,long_collectg_cat2_id_list)
    long_collectb_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_collectb_price_list,long_collectb_cat2_id_list)
    long_switch_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_switch_price_list,long_switch_cat2_id_list)
    long_clickc_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_clickc_price_list,long_clickc_cat2_id_list)
    long_clickqa_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_clickqa_price_list,long_clickqa_cat2_id_list)
    long_clickcs_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_clickcs_price_list,long_clickcs_cat2_id_list)
    long_clickl_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_clickl_price_list,long_clickl_cat2_id_list)
    long_clickp_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_clickp_price_list,long_clickp_cat2_id_list)
    long_clickn_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_clickn_price_list,long_clickn_cat2_id_list)
    long_find_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,long_find_price_list,long_find_cat2_id_list)
    long_click_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_click_price_list,long_click_cat2_id_list)
    long_add_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_add_price_list,long_add_cat2_id_list)
    long_order_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_order_price_list,long_order_cat2_id_list)
    long_collectg_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_collectg_price_list,long_collectg_cat2_id_list)
    long_collectb_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_collectb_price_list,long_collectb_cat2_id_list)
    long_switch_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_switch_price_list,long_switch_cat2_id_list)
    long_clickc_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_clickc_price_list,long_clickc_cat2_id_list)
    long_clickqa_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_clickqa_price_list,long_clickqa_cat2_id_list)
    long_clickcs_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_clickcs_price_list,long_clickcs_cat2_id_list)
    long_clickl_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_clickl_price_list,long_clickl_cat2_id_list)
    long_clickp_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_clickp_price_list,long_clickp_cat2_id_list)
    long_clickn_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_clickn_price_list,long_clickn_cat2_id_list)
    long_find_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,long_find_price_list,long_find_cat2_id_list)
    long_click_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_click_price_list,long_click_cat3_id_list)
    long_add_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_add_price_list,long_add_cat3_id_list)
    long_order_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_order_price_list,long_order_cat3_id_list)
    long_collectg_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_collectg_price_list,long_collectg_cat3_id_list)
    long_collectb_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_collectb_price_list,long_collectb_cat3_id_list)
    long_switch_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_switch_price_list,long_switch_cat3_id_list)
    long_clickc_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_clickc_price_list,long_clickc_cat3_id_list)
    long_clickqa_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_clickqa_price_list,long_clickqa_cat3_id_list)
    long_clickcs_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_clickcs_price_list,long_clickcs_cat3_id_list)
    long_clickl_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_clickl_price_list,long_clickl_cat3_id_list)
    long_clickp_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_clickp_price_list,long_clickp_cat3_id_list)
    long_clickn_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_clickn_price_list,long_clickn_cat3_id_list)
    long_find_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,long_find_price_list,long_find_cat3_id_list)
    # qp_cat3_int32_list hard_search
    long_click_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_click_price_list,long_click_cat3_id_list)
    long_add_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_add_price_list,long_add_cat3_id_list)
    long_order_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_order_price_list,long_order_cat3_id_list)
    long_collectg_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_collectg_price_list,long_collectg_cat3_id_list)
    long_collectb_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_collectb_price_list,long_collectb_cat3_id_list)
    long_switch_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_switch_price_list,long_switch_cat3_id_list)
    long_clickc_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_clickc_price_list,long_clickc_cat3_id_list)
    long_clickqa_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_clickqa_price_list,long_clickqa_cat3_id_list)
    long_clickcs_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_clickcs_price_list,long_clickcs_cat3_id_list)
    long_clickl_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_clickl_price_list,long_clickl_cat3_id_list)
    long_clickp_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_clickp_price_list,long_clickp_cat3_id_list)
    long_clickn_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_clickn_price_list,long_clickn_cat3_id_list)
    long_find_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,long_find_price_list,long_find_cat3_id_list)
    # qp_brand_int64_list hard_search
    long_click_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_click_price_list,long_click_brand_sn_list)
    long_add_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_add_price_list,long_add_brand_sn_list)
    long_order_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_order_price_list,long_order_brand_sn_list)
    long_collectg_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_collectg_price_list,long_collectg_brand_sn_list)
    long_collectb_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_collectb_price_list,long_collectb_brand_sn_list)
    long_switch_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_switch_price_list,long_switch_brand_sn_list)
    long_clickc_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_clickc_price_list,long_clickc_brand_sn_list)
    long_clickqa_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_clickqa_price_list,long_clickqa_brand_sn_list)
    long_clickcs_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_clickcs_price_list,long_clickcs_brand_sn_list)
    long_clickl_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_clickl_price_list,long_clickl_brand_sn_list)
    long_clickp_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_clickp_price_list,long_clickp_brand_sn_list)
    long_clickn_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_clickn_price_list,long_clickn_brand_sn_list)
    long_find_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,long_find_price_list,long_find_brand_sn_list)
    long_click_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_click_price_list,long_click_brand_sn_list)
    long_add_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_add_price_list,long_add_brand_sn_list)
    long_order_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_order_price_list,long_order_brand_sn_list)
    long_collectg_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_collectg_price_list,long_collectg_brand_sn_list)
    long_collectb_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_collectb_price_list,long_collectb_brand_sn_list)
    long_switch_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_switch_price_list,long_switch_brand_sn_list)
    long_clickc_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_clickc_price_list,long_clickc_brand_sn_list)
    long_clickqa_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_clickqa_price_list,long_clickqa_brand_sn_list)
    long_clickcs_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_clickcs_price_list,long_clickcs_brand_sn_list)
    long_clickl_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_clickl_price_list,long_clickl_brand_sn_list)
    long_clickp_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_clickp_price_list,long_clickp_brand_sn_list)
    long_clickn_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_clickn_price_list,long_clickn_brand_sn_list)
    long_find_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,long_find_price_list,long_find_brand_sn_list)

    # rt hard_search
    rt_click_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_click_price_list,rt_click_cat2_id_list)
    rt_add_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_add_price_list,rt_add_cat2_id_list)
    rt_order_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_order_price_list,rt_order_cat2_id_list)
    rt_switch_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_switch_price_list,rt_switch_cat2_id_list)
    rt_clickc_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_clickc_price_list,rt_clickc_cat2_id_list)
    rt_clickqa_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_clickqa_price_list,rt_clickqa_cat2_id_list)
    rt_clickcs_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_clickcs_price_list,rt_clickcs_cat2_id_list)
    rt_clickl_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_clickl_price_list,rt_clickl_cat2_id_list)
    rt_find_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_find_price_list,rt_find_cat2_id_list)
    rt_like_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_like_price_list,rt_like_cat2_id_list)
    rt_adclick_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_adclick_price_list,rt_adclick_cat2_id_list)
    rt_clickbrand_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_clickbrand_price_list,rt_clickbrand_cat2_id_list)
    rt_out_same_cat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qp_cat2_int32,rt_out_price_list,rt_out_cat2_id_list)
    #
    rt_click_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_click_price_list,rt_click_cat2_id_list)
    rt_add_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_add_price_list,rt_add_cat2_id_list)
    rt_order_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_order_price_list,rt_order_cat2_id_list)
    rt_switch_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_switch_price_list,rt_switch_cat2_id_list)
    rt_clickc_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_clickc_price_list,rt_clickc_cat2_id_list)
    rt_clickqa_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_clickqa_price_list,rt_clickqa_cat2_id_list)
    rt_clickcs_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_clickcs_price_list,rt_clickcs_cat2_id_list)
    rt_clickl_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_clickl_price_list,rt_clickl_cat2_id_list)
    rt_find_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_find_price_list,rt_find_cat2_id_list)
    rt_like_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_like_price_list,rt_like_cat2_id_list)
    rt_adclick_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_adclick_price_list,rt_adclick_cat2_id_list)
    rt_clickbrand_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_clickbrand_price_list,rt_clickbrand_cat2_id_list)
    rt_out_same_qfcat2_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat2_int32,rt_out_price_list,rt_out_cat2_id_list)
    #
    rt_click_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_click_price_list,rt_click_cat3_id_list)
    rt_add_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_add_price_list,rt_add_cat3_id_list)
    rt_order_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_order_price_list,rt_order_cat3_id_list)
    rt_switch_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_switch_price_list,rt_switch_cat3_id_list)
    rt_clickc_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_clickc_price_list,rt_clickc_cat3_id_list)
    rt_clickqa_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_clickqa_price_list,rt_clickqa_cat3_id_list)
    rt_clickcs_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_clickcs_price_list,rt_clickcs_cat3_id_list)
    rt_clickl_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_clickl_price_list,rt_clickl_cat3_id_list)
    rt_find_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_find_price_list,rt_find_cat3_id_list)
    rt_like_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_like_price_list,rt_like_cat3_id_list)
    rt_adclick_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_adclick_price_list,rt_adclick_cat3_id_list)
    rt_clickbrand_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_clickbrand_price_list,rt_clickbrand_cat3_id_list)
    rt_out_same_qfcat3_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_cat3_int32,rt_out_price_list,rt_out_cat3_id_list)
    #
    rt_click_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_click_price_list,rt_click_brand_sn_list)
    rt_add_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_add_price_list,rt_add_brand_sn_list)
    rt_order_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_order_price_list,rt_order_brand_sn_list)
    rt_switch_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_switch_price_list,rt_switch_brand_sn_list)
    rt_clickc_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_clickc_price_list,rt_clickc_brand_sn_list)
    rt_clickqa_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_clickqa_price_list,rt_clickqa_brand_sn_list)
    rt_clickcs_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_clickcs_price_list,rt_clickcs_brand_sn_list)
    rt_clickl_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_clickl_price_list,rt_clickl_brand_sn_list)
    rt_find_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_find_price_list,rt_find_brand_sn_list)
    rt_like_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_like_price_list,rt_like_brand_sn_list)
    rt_adclick_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_adclick_price_list,rt_adclick_brand_sn_list)
    rt_clickbrand_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_clickbrand_price_list,rt_clickbrand_brand_sn_list)
    rt_out_same_qfbrand_price_list = sparse_hard_search_from_sideinfo_key_to_price(qf_brand_int32,rt_out_price_list,rt_out_brand_sn_list)
    #
    rt_click_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_click_price_list,rt_click_cat3_id_list)
    rt_add_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_add_price_list,rt_add_cat3_id_list)
    rt_order_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_order_price_list,rt_order_cat3_id_list)
    rt_switch_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_switch_price_list,rt_switch_cat3_id_list)
    rt_clickc_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_clickc_price_list,rt_clickc_cat3_id_list)
    rt_clickqa_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_clickqa_price_list,rt_clickqa_cat3_id_list)
    rt_clickcs_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_clickcs_price_list,rt_clickcs_cat3_id_list)
    rt_clickl_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_clickl_price_list,rt_clickl_cat3_id_list)
    rt_find_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_find_price_list,rt_find_cat3_id_list)
    rt_like_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_like_price_list,rt_like_cat3_id_list)
    rt_adclick_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_adclick_price_list,rt_adclick_cat3_id_list)
    rt_clickbrand_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_clickbrand_price_list,rt_clickbrand_cat3_id_list)
    rt_out_same_cat3_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_cat3_int32_list,rt_out_price_list,rt_out_cat3_id_list)
    #
    rt_click_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_click_price_list,rt_click_brand_sn_list)
    rt_add_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_add_price_list,rt_add_brand_sn_list)
    rt_order_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_order_price_list,rt_order_brand_sn_list)
    rt_switch_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_switch_price_list,rt_switch_brand_sn_list)
    rt_clickc_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_clickc_price_list,rt_clickc_brand_sn_list)
    rt_clickqa_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_clickqa_price_list,rt_clickqa_brand_sn_list)
    rt_clickcs_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_clickcs_price_list,rt_clickcs_brand_sn_list)
    rt_clickl_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_clickl_price_list,rt_clickl_brand_sn_list)
    rt_find_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_find_price_list,rt_find_brand_sn_list)
    rt_like_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_like_price_list,rt_like_brand_sn_list)
    rt_adclick_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_adclick_price_list,rt_adclick_brand_sn_list)
    rt_clickbrand_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_clickbrand_price_list,rt_clickbrand_brand_sn_list)
    rt_out_same_brand_price_list = sparse_hard_search_from_sideinfo_list_to_price(qp_brand_int64_list,rt_out_price_list,rt_out_brand_sn_list)

    # 合并实时和长期序列为一个序列
    all_click_same_cat2 = rt_click_same_cat2_price_list.extend(long_click_same_cat2_price_list)
    all_add_same_cat2 = rt_add_same_cat2_price_list.extend(long_add_same_cat2_price_list)
    all_order_same_cat2 = rt_order_same_cat2_price_list.extend(long_order_same_cat2_price_list)
    all_like_same_cat2 = rt_like_same_cat2_price_list.extend(long_collectg_same_cat2_price_list)
    all_collectb_same_cat2 = long_collectb_same_cat2_price_list
    all_switch_same_cat2 = rt_switch_same_cat2_price_list.extend(long_switch_same_cat2_price_list)
    all_clickc_same_cat2 = rt_clickc_same_cat2_price_list.extend(long_clickc_same_cat2_price_list)
    all_clickqa_same_cat2 = rt_clickqa_same_cat2_price_list.extend(long_clickqa_same_cat2_price_list)
    all_clickcs_same_cat2 = rt_clickcs_same_cat2_price_list.extend(long_clickcs_same_cat2_price_list)
    all_clickl_same_cat2 = rt_clickl_same_cat2_price_list.extend(long_clickl_same_cat2_price_list)
    all_clickp_same_cat2 = long_clickp_same_cat2_price_list
    all_clickn_same_cat2 = long_clickn_same_cat2_price_list
    all_find_same_cat2 = rt_find_same_cat2_price_list.extend(long_find_same_cat2_price_list)
    all_adclick_same_cat2 = rt_adclick_same_cat2_price_list
    all_clickbrand_same_cat2 = rt_clickbrand_same_cat2_price_list
    all_out_same_cat2 = rt_out_same_cat2_price_list
    #
    all_click_same_cat3 = rt_click_same_cat3_price_list.extend(long_click_same_cat3_price_list)
    all_add_same_cat3 = rt_add_same_cat3_price_list.extend(long_add_same_cat3_price_list)
    all_order_same_cat3 = rt_order_same_cat3_price_list.extend(long_order_same_cat3_price_list)
    all_like_same_cat3 = rt_like_same_cat3_price_list.extend(long_collectg_same_cat3_price_list)
    all_collectb_same_cat3 = long_collectb_same_cat3_price_list
    all_switch_same_cat3 = rt_switch_same_cat3_price_list.extend(long_switch_same_cat3_price_list)
    all_clickc_same_cat3 = rt_clickc_same_cat3_price_list.extend(long_clickc_same_cat3_price_list)
    all_clickqa_same_cat3 = rt_clickqa_same_cat3_price_list.extend(long_clickqa_same_cat3_price_list)
    all_clickcs_same_cat3 = rt_clickcs_same_cat3_price_list.extend(long_clickcs_same_cat3_price_list)
    all_clickl_same_cat3 = rt_clickl_same_cat3_price_list.extend(long_clickl_same_cat3_price_list)
    all_clickp_same_cat3 = long_clickp_same_cat3_price_list
    all_clickn_same_cat3 = long_clickn_same_cat3_price_list
    all_find_same_cat3 = rt_find_same_cat3_price_list.extend(long_find_same_cat3_price_list)
    all_adclick_same_cat3 = rt_adclick_same_cat3_price_list
    all_clickbrand_same_cat3 = rt_clickbrand_same_cat3_price_list
    all_out_same_cat3 = rt_out_same_cat3_price_list
    #
    all_click_same_qfcat2 = rt_click_same_qfcat2_price_list.extend(long_click_same_qfcat2_price_list)
    all_add_same_qfcat2 = rt_add_same_qfcat2_price_list.extend(long_add_same_qfcat2_price_list)
    all_order_same_qfcat2 = rt_order_same_qfcat2_price_list.extend(long_order_same_qfcat2_price_list)
    all_like_same_qfcat2 = rt_like_same_qfcat2_price_list.extend(long_collectg_same_qfcat2_price_list)
    all_collectb_same_qfcat2 = long_collectb_same_qfcat2_price_list
    all_switch_same_qfcat2 = rt_switch_same_qfcat2_price_list.extend(long_switch_same_qfcat2_price_list)
    all_clickc_same_qfcat2 = rt_clickc_same_qfcat2_price_list.extend(long_clickc_same_qfcat2_price_list)
    all_clickqa_same_qfcat2 = rt_clickqa_same_qfcat2_price_list.extend(long_clickqa_same_qfcat2_price_list)
    all_clickcs_same_qfcat2 = rt_clickcs_same_qfcat2_price_list.extend(long_clickcs_same_qfcat2_price_list)
    all_clickl_same_qfcat2 = rt_clickl_same_qfcat2_price_list.extend(long_clickl_same_qfcat2_price_list)
    all_clickp_same_qfcat2 = long_clickp_same_qfcat2_price_list
    all_clickn_same_qfcat2 = long_clickn_same_qfcat2_price_list
    all_find_same_qfcat2 = rt_find_same_qfcat2_price_list.extend(long_find_same_qfcat2_price_list)
    all_adclick_same_qfcat2 = rt_adclick_same_qfcat2_price_list
    all_clickbrand_same_qfcat2 = rt_clickbrand_same_qfcat2_price_list
    all_out_same_qfcat2 = rt_out_same_qfcat2_price_list
    #
    all_click_same_qfcat3 = rt_click_same_qfcat3_price_list.extend(long_click_same_qfcat3_price_list)
    all_add_same_qfcat3 = rt_add_same_qfcat3_price_list.extend(long_add_same_qfcat3_price_list)
    all_order_same_qfcat3 = rt_order_same_qfcat3_price_list.extend(long_order_same_qfcat3_price_list)
    all_like_same_qfcat3 = rt_like_same_qfcat3_price_list.extend(long_collectg_same_qfcat3_price_list)
    all_collectb_same_qfcat3 = long_collectb_same_qfcat3_price_list
    all_switch_same_qfcat3 = rt_switch_same_qfcat3_price_list.extend(long_switch_same_qfcat3_price_list)
    all_clickc_same_qfcat3 = rt_clickc_same_qfcat3_price_list.extend(long_clickc_same_qfcat3_price_list)
    all_clickqa_same_qfcat3 = rt_clickqa_same_qfcat3_price_list.extend(long_clickqa_same_qfcat3_price_list)
    all_clickcs_same_qfcat3 = rt_clickcs_same_qfcat3_price_list.extend(long_clickcs_same_qfcat3_price_list)
    all_clickl_same_qfcat3 = rt_clickl_same_qfcat3_price_list.extend(long_clickl_same_qfcat3_price_list)
    all_clickp_same_qfcat3 = long_clickp_same_qfcat3_price_list
    all_clickn_same_qfcat3 = long_clickn_same_qfcat3_price_list
    all_find_same_qfcat3 = rt_find_same_qfcat3_price_list.extend(long_find_same_qfcat3_price_list)
    all_adclick_same_qfcat3 = rt_adclick_same_qfcat3_price_list
    all_clickbrand_same_qfcat3 = rt_clickbrand_same_qfcat3_price_list
    all_out_same_qfcat3 = rt_out_same_qfcat3_price_list
    #
    all_click_same_qfbrand = rt_click_same_qfbrand_price_list.extend(long_click_same_qfbrand_price_list)
    all_add_same_qfbrand = rt_add_same_qfbrand_price_list.extend(long_add_same_qfbrand_price_list)
    all_order_same_qfbrand = rt_order_same_qfbrand_price_list.extend(long_order_same_qfbrand_price_list)
    all_like_same_qfbrand = rt_like_same_qfbrand_price_list.extend(long_collectg_same_qfbrand_price_list)
    all_collectb_same_qfbrand = long_collectb_same_qfbrand_price_list
    all_switch_same_qfbrand = rt_switch_same_qfbrand_price_list.extend(long_switch_same_qfbrand_price_list)
    all_clickc_same_qfbrand = rt_clickc_same_qfbrand_price_list.extend(long_clickc_same_qfbrand_price_list)
    all_clickqa_same_qfbrand = rt_clickqa_same_qfbrand_price_list.extend(long_clickqa_same_qfbrand_price_list)
    all_clickcs_same_qfbrand = rt_clickcs_same_qfbrand_price_list.extend(long_clickcs_same_qfbrand_price_list)
    all_clickl_same_qfbrand = rt_clickl_same_qfbrand_price_list.extend(long_clickl_same_qfbrand_price_list)
    all_clickp_same_qfbrand = long_clickp_same_qfbrand_price_list
    all_clickn_same_qfbrand = long_clickn_same_qfbrand_price_list
    all_find_same_qfbrand = rt_find_same_qfbrand_price_list.extend(long_find_same_qfbrand_price_list)
    all_adclick_same_qfbrand = rt_adclick_same_qfbrand_price_list
    all_clickbrand_same_qfbrand = rt_clickbrand_same_qfbrand_price_list
    all_out_same_qfbrand = rt_out_same_qfbrand_price_list
    #
    all_click_same_brand = rt_click_same_brand_price_list.extend(long_click_same_brand_price_list)
    all_add_same_brand = rt_add_same_brand_price_list.extend(long_add_same_brand_price_list)
    all_order_same_brand = rt_order_same_brand_price_list.extend(long_order_same_brand_price_list)
    all_like_same_brand = rt_like_same_brand_price_list.extend(long_collectg_same_brand_price_list)
    all_collectb_same_brand = long_collectb_same_brand_price_list
    all_switch_same_brand = rt_switch_same_brand_price_list.extend(long_switch_same_brand_price_list)
    all_clickc_same_brand = rt_clickc_same_brand_price_list.extend(long_clickc_same_brand_price_list)
    all_clickqa_same_brand = rt_clickqa_same_brand_price_list.extend(long_clickqa_same_brand_price_list)
    all_clickcs_same_brand = rt_clickcs_same_brand_price_list.extend(long_clickcs_same_brand_price_list)
    all_clickl_same_brand = rt_clickl_same_brand_price_list.extend(long_clickl_same_brand_price_list)
    all_clickp_same_brand = long_clickp_same_brand_price_list
    all_clickn_same_brand = long_clickn_same_brand_price_list
    all_find_same_brand = rt_find_same_brand_price_list.extend(long_find_same_brand_price_list)
    all_adclick_same_brand = rt_adclick_same_brand_price_list
    all_clickbrand_same_brand = rt_clickbrand_same_brand_price_list
    all_out_same_brand = rt_out_same_brand_price_list
    #  求统计值
    all_click_same_cat2_max = max_value(all_click_same_cat2)/query_avg_price.query_quantile_50
    all_add_same_cat2_max = max_value(all_add_same_cat2)/query_avg_price.query_quantile_50
    all_order_same_cat2_max = max_value(all_order_same_cat2)/query_avg_price.query_quantile_50
    all_like_same_cat2_max = max_value(all_like_same_cat2)/query_avg_price.query_quantile_50
    all_collectb_same_cat2_max = max_value(all_collectb_same_cat2)/query_avg_price.query_quantile_50
    all_switch_same_cat2_max = max_value(all_switch_same_cat2)/query_avg_price.query_quantile_50
    all_clickc_same_cat2_max = max_value(all_clickc_same_cat2)/query_avg_price.query_quantile_50
    all_clickqa_same_cat2_max = max_value(all_clickqa_same_cat2)/query_avg_price.query_quantile_50
    all_clickcs_same_cat2_max = max_value(all_clickcs_same_cat2)/query_avg_price.query_quantile_50
    all_clickl_same_cat2_max = max_value(all_clickl_same_cat2)/query_avg_price.query_quantile_50
    all_clickp_same_cat2_max = max_value(all_clickp_same_cat2)/query_avg_price.query_quantile_50
    all_clickn_same_cat2_max = max_value(all_clickn_same_cat2)/query_avg_price.query_quantile_50
    all_find_same_cat2_max = max_value(all_find_same_cat2)/query_avg_price.query_quantile_50
    all_adclick_same_cat2_max = max_value(all_adclick_same_cat2)/query_avg_price.query_quantile_50
    all_clickbrand_same_cat2_max = max_value(all_clickbrand_same_cat2)/query_avg_price.query_quantile_50
    all_out_same_cat2_max = max_value(all_out_same_cat2)/query_avg_price.query_quantile_50
    all_click_same_cat2_min = min_value(all_click_same_cat2)/query_avg_price.query_quantile_50
    all_add_same_cat2_min = min_value(all_add_same_cat2)/query_avg_price.query_quantile_50
    all_order_same_cat2_min = min_value(all_order_same_cat2)/query_avg_price.query_quantile_50
    all_like_same_cat2_min = min_value(all_like_same_cat2)/query_avg_price.query_quantile_50
    all_collectb_same_cat2_min = min_value(all_collectb_same_cat2)/query_avg_price.query_quantile_50
    all_switch_same_cat2_min = min_value(all_switch_same_cat2)/query_avg_price.query_quantile_50
    all_clickc_same_cat2_min = min_value(all_clickc_same_cat2)/query_avg_price.query_quantile_50
    all_clickqa_same_cat2_min = min_value(all_clickqa_same_cat2)/query_avg_price.query_quantile_50
    all_clickcs_same_cat2_min = min_value(all_clickcs_same_cat2)/query_avg_price.query_quantile_50
    all_clickl_same_cat2_min = min_value(all_clickl_same_cat2)/query_avg_price.query_quantile_50
    all_clickp_same_cat2_min = min_value(all_clickp_same_cat2)/query_avg_price.query_quantile_50
    all_clickn_same_cat2_min = min_value(all_clickn_same_cat2)/query_avg_price.query_quantile_50
    all_find_same_cat2_min = min_value(all_find_same_cat2)/query_avg_price.query_quantile_50
    all_adclick_same_cat2_min = min_value(all_adclick_same_cat2)/query_avg_price.query_quantile_50
    all_clickbrand_same_cat2_min = min_value(all_clickbrand_same_cat2)/query_avg_price.query_quantile_50
    all_out_same_cat2_min = min_value(all_out_same_cat2)/query_avg_price.query_quantile_50
    all_click_same_cat2_avg = mean(all_click_same_cat2)/query_avg_price.query_quantile_50
    all_add_same_cat2_avg = mean(all_add_same_cat2)/query_avg_price.query_quantile_50
    all_order_same_cat2_avg = mean(all_order_same_cat2)/query_avg_price.query_quantile_50
    all_like_same_cat2_avg = mean(all_like_same_cat2)/query_avg_price.query_quantile_50
    all_collectb_same_cat2_avg = mean(all_collectb_same_cat2)/query_avg_price.query_quantile_50
    all_switch_same_cat2_avg = mean(all_switch_same_cat2)/query_avg_price.query_quantile_50
    all_clickc_same_cat2_avg = mean(all_clickc_same_cat2)/query_avg_price.query_quantile_50
    all_clickqa_same_cat2_avg = mean(all_clickqa_same_cat2)/query_avg_price.query_quantile_50
    all_clickcs_same_cat2_avg = mean(all_clickcs_same_cat2)/query_avg_price.query_quantile_50
    all_clickl_same_cat2_avg = mean(all_clickl_same_cat2)/query_avg_price.query_quantile_50
    all_clickp_same_cat2_avg = mean(all_clickp_same_cat2)/query_avg_price.query_quantile_50
    all_clickn_same_cat2_avg = mean(all_clickn_same_cat2)/query_avg_price.query_quantile_50
    all_find_same_cat2_avg = mean(all_find_same_cat2)/query_avg_price.query_quantile_50
    all_adclick_same_cat2_avg = mean(all_adclick_same_cat2)/query_avg_price.query_quantile_50
    all_clickbrand_same_cat2_avg = mean(all_clickbrand_same_cat2)/query_avg_price.query_quantile_50
    all_out_same_cat2_avg = mean(all_out_same_cat2)/query_avg_price.query_quantile_50
    #
    all_click_same_cat3_max = max_value(all_click_same_cat3)/query_avg_price.query_quantile_50
    all_add_same_cat3_max = max_value(all_add_same_cat3)/query_avg_price.query_quantile_50
    all_order_same_cat3_max = max_value(all_order_same_cat3)/query_avg_price.query_quantile_50
    all_like_same_cat3_max = max_value(all_like_same_cat3)/query_avg_price.query_quantile_50
    all_collectb_same_cat3_max = max_value(all_collectb_same_cat3)/query_avg_price.query_quantile_50
    all_switch_same_cat3_max = max_value(all_switch_same_cat3)/query_avg_price.query_quantile_50
    all_clickc_same_cat3_max = max_value(all_clickc_same_cat3)/query_avg_price.query_quantile_50
    all_clickqa_same_cat3_max = max_value(all_clickqa_same_cat3)/query_avg_price.query_quantile_50
    all_clickcs_same_cat3_max = max_value(all_clickcs_same_cat3)/query_avg_price.query_quantile_50
    all_clickl_same_cat3_max = max_value(all_clickl_same_cat3)/query_avg_price.query_quantile_50
    all_clickp_same_cat3_max = max_value(all_clickp_same_cat3)/query_avg_price.query_quantile_50
    all_clickn_same_cat3_max = max_value(all_clickn_same_cat3)/query_avg_price.query_quantile_50
    all_find_same_cat3_max = max_value(all_find_same_cat3)/query_avg_price.query_quantile_50
    all_adclick_same_cat3_max = max_value(all_adclick_same_cat3)/query_avg_price.query_quantile_50
    all_clickbrand_same_cat3_max = max_value(all_clickbrand_same_cat3)/query_avg_price.query_quantile_50
    all_out_same_cat3_max = max_value(all_out_same_cat3)/query_avg_price.query_quantile_50
    all_click_same_cat3_min = min_value(all_click_same_cat3)/query_avg_price.query_quantile_50
    all_add_same_cat3_min = min_value(all_add_same_cat3)/query_avg_price.query_quantile_50
    all_order_same_cat3_min = min_value(all_order_same_cat3)/query_avg_price.query_quantile_50
    all_like_same_cat3_min = min_value(all_like_same_cat3)/query_avg_price.query_quantile_50
    all_collectb_same_cat3_min = min_value(all_collectb_same_cat3)/query_avg_price.query_quantile_50
    all_switch_same_cat3_min = min_value(all_switch_same_cat3)/query_avg_price.query_quantile_50
    all_clickc_same_cat3_min = min_value(all_clickc_same_cat3)/query_avg_price.query_quantile_50
    all_clickqa_same_cat3_min = min_value(all_clickqa_same_cat3)/query_avg_price.query_quantile_50
    all_clickcs_same_cat3_min = min_value(all_clickcs_same_cat3)/query_avg_price.query_quantile_50
    all_clickl_same_cat3_min = min_value(all_clickl_same_cat3)/query_avg_price.query_quantile_50
    all_clickp_same_cat3_min = min_value(all_clickp_same_cat3)/query_avg_price.query_quantile_50
    all_clickn_same_cat3_min = min_value(all_clickn_same_cat3)/query_avg_price.query_quantile_50
    all_find_same_cat3_min = min_value(all_find_same_cat3)/query_avg_price.query_quantile_50
    all_adclick_same_cat3_min = min_value(all_adclick_same_cat3)/query_avg_price.query_quantile_50
    all_clickbrand_same_cat3_min = min_value(all_clickbrand_same_cat3)/query_avg_price.query_quantile_50
    all_out_same_cat3_min = min_value(all_out_same_cat3)/query_avg_price.query_quantile_50
    all_click_same_cat3_avg = mean(all_click_same_cat3)/query_avg_price.query_quantile_50
    all_add_same_cat3_avg = mean(all_add_same_cat3)/query_avg_price.query_quantile_50
    all_order_same_cat3_avg = mean(all_order_same_cat3)/query_avg_price.query_quantile_50
    all_like_same_cat3_avg = mean(all_like_same_cat3)/query_avg_price.query_quantile_50
    all_collectb_same_cat3_avg = mean(all_collectb_same_cat3)/query_avg_price.query_quantile_50
    all_switch_same_cat3_avg = mean(all_switch_same_cat3)/query_avg_price.query_quantile_50
    all_clickc_same_cat3_avg = mean(all_clickc_same_cat3)/query_avg_price.query_quantile_50
    all_clickqa_same_cat3_avg = mean(all_clickqa_same_cat3)/query_avg_price.query_quantile_50
    all_clickcs_same_cat3_avg = mean(all_clickcs_same_cat3)/query_avg_price.query_quantile_50
    all_clickl_same_cat3_avg = mean(all_clickl_same_cat3)/query_avg_price.query_quantile_50
    all_clickp_same_cat3_avg = mean(all_clickp_same_cat3)/query_avg_price.query_quantile_50
    all_clickn_same_cat3_avg = mean(all_clickn_same_cat3)/query_avg_price.query_quantile_50
    all_find_same_cat3_avg = mean(all_find_same_cat3)/query_avg_price.query_quantile_50
    all_adclick_same_cat3_avg = mean(all_adclick_same_cat3)/query_avg_price.query_quantile_50
    all_clickbrand_same_cat3_avg = mean(all_clickbrand_same_cat3)/query_avg_price.query_quantile_50
    all_out_same_cat3_avg = mean(all_out_same_cat3)/query_avg_price.query_quantile_50
    #
    all_click_same_qfcat3_max = max_value(all_click_same_qfcat3)/query_avg_price.query_quantile_50
    all_add_same_qfcat3_max = max_value(all_add_same_qfcat3)/query_avg_price.query_quantile_50
    all_order_same_qfcat3_max = max_value(all_order_same_qfcat3)/query_avg_price.query_quantile_50
    all_like_same_qfcat3_max = max_value(all_like_same_qfcat3)/query_avg_price.query_quantile_50
    all_collectb_same_qfcat3_max = max_value(all_collectb_same_qfcat3)/query_avg_price.query_quantile_50
    all_switch_same_qfcat3_max = max_value(all_switch_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickc_same_qfcat3_max = max_value(all_clickc_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickqa_same_qfcat3_max = max_value(all_clickqa_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickcs_same_qfcat3_max = max_value(all_clickcs_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickl_same_qfcat3_max = max_value(all_clickl_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickp_same_qfcat3_max = max_value(all_clickp_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickn_same_qfcat3_max = max_value(all_clickn_same_qfcat3)/query_avg_price.query_quantile_50
    all_find_same_qfcat3_max = max_value(all_find_same_qfcat3)/query_avg_price.query_quantile_50
    all_adclick_same_qfcat3_max = max_value(all_adclick_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfcat3_max = max_value(all_clickbrand_same_qfcat3)/query_avg_price.query_quantile_50
    all_out_same_qfcat3_max = max_value(all_out_same_qfcat3)/query_avg_price.query_quantile_50
    all_click_same_qfcat3_min = min_value(all_click_same_qfcat3)/query_avg_price.query_quantile_50
    all_add_same_qfcat3_min = min_value(all_add_same_qfcat3)/query_avg_price.query_quantile_50
    all_order_same_qfcat3_min = min_value(all_order_same_qfcat3)/query_avg_price.query_quantile_50
    all_like_same_qfcat3_min = min_value(all_like_same_qfcat3)/query_avg_price.query_quantile_50
    all_collectb_same_qfcat3_min = min_value(all_collectb_same_qfcat3)/query_avg_price.query_quantile_50
    all_switch_same_qfcat3_min = min_value(all_switch_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickc_same_qfcat3_min = min_value(all_clickc_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickqa_same_qfcat3_min = min_value(all_clickqa_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickcs_same_qfcat3_min = min_value(all_clickcs_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickl_same_qfcat3_min = min_value(all_clickl_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickp_same_qfcat3_min = min_value(all_clickp_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickn_same_qfcat3_min = min_value(all_clickn_same_qfcat3)/query_avg_price.query_quantile_50
    all_find_same_qfcat3_min = min_value(all_find_same_qfcat3)/query_avg_price.query_quantile_50
    all_adclick_same_qfcat3_min = min_value(all_adclick_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfcat3_min = min_value(all_clickbrand_same_qfcat3)/query_avg_price.query_quantile_50
    all_out_same_qfcat3_min = min_value(all_out_same_qfcat3)/query_avg_price.query_quantile_50
    all_click_same_qfcat3_avg = mean(all_click_same_qfcat3)/query_avg_price.query_quantile_50
    all_add_same_qfcat3_avg = mean(all_add_same_qfcat3)/query_avg_price.query_quantile_50
    all_order_same_qfcat3_avg = mean(all_order_same_qfcat3)/query_avg_price.query_quantile_50
    all_like_same_qfcat3_avg = mean(all_like_same_qfcat3)/query_avg_price.query_quantile_50
    all_collectb_same_qfcat3_avg = mean(all_collectb_same_qfcat3)/query_avg_price.query_quantile_50
    all_switch_same_qfcat3_avg = mean(all_switch_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickc_same_qfcat3_avg = mean(all_clickc_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickqa_same_qfcat3_avg = mean(all_clickqa_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickcs_same_qfcat3_avg = mean(all_clickcs_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickl_same_qfcat3_avg = mean(all_clickl_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickp_same_qfcat3_avg = mean(all_clickp_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickn_same_qfcat3_avg = mean(all_clickn_same_qfcat3)/query_avg_price.query_quantile_50
    all_find_same_qfcat3_avg = mean(all_find_same_qfcat3)/query_avg_price.query_quantile_50
    all_adclick_same_qfcat3_avg = mean(all_adclick_same_qfcat3)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfcat3_avg = mean(all_clickbrand_same_qfcat3)/query_avg_price.query_quantile_50
    all_out_same_qfcat3_avg = mean(all_out_same_qfcat3)/query_avg_price.query_quantile_50
    #
    all_click_same_qfcat2_max = max_value(all_click_same_qfcat2)/query_avg_price.query_quantile_50
    all_add_same_qfcat2_max = max_value(all_add_same_qfcat2)/query_avg_price.query_quantile_50
    all_order_same_qfcat2_max = max_value(all_order_same_qfcat2)/query_avg_price.query_quantile_50
    all_like_same_qfcat2_max = max_value(all_like_same_qfcat2)/query_avg_price.query_quantile_50
    all_collectb_same_qfcat2_max = max_value(all_collectb_same_qfcat2)/query_avg_price.query_quantile_50
    all_switch_same_qfcat2_max = max_value(all_switch_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickc_same_qfcat2_max = max_value(all_clickc_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickqa_same_qfcat2_max = max_value(all_clickqa_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickcs_same_qfcat2_max = max_value(all_clickcs_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickl_same_qfcat2_max = max_value(all_clickl_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickp_same_qfcat2_max = max_value(all_clickp_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickn_same_qfcat2_max = max_value(all_clickn_same_qfcat2)/query_avg_price.query_quantile_50
    all_find_same_qfcat2_max = max_value(all_find_same_qfcat2)/query_avg_price.query_quantile_50
    all_adclick_same_qfcat2_max = max_value(all_adclick_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfcat2_max = max_value(all_clickbrand_same_qfcat2)/query_avg_price.query_quantile_50
    all_out_same_qfcat2_max = max_value(all_out_same_qfcat2)/query_avg_price.query_quantile_50
    all_click_same_qfcat2_min = min_value(all_click_same_qfcat2)/query_avg_price.query_quantile_50
    all_add_same_qfcat2_min = min_value(all_add_same_qfcat2)/query_avg_price.query_quantile_50
    all_order_same_qfcat2_min = min_value(all_order_same_qfcat2)/query_avg_price.query_quantile_50
    all_like_same_qfcat2_min = min_value(all_like_same_qfcat2)/query_avg_price.query_quantile_50
    all_collectb_same_qfcat2_min = min_value(all_collectb_same_qfcat2)/query_avg_price.query_quantile_50
    all_switch_same_qfcat2_min = min_value(all_switch_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickc_same_qfcat2_min = min_value(all_clickc_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickqa_same_qfcat2_min = min_value(all_clickqa_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickcs_same_qfcat2_min = min_value(all_clickcs_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickl_same_qfcat2_min = min_value(all_clickl_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickp_same_qfcat2_min = min_value(all_clickp_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickn_same_qfcat2_min = min_value(all_clickn_same_qfcat2)/query_avg_price.query_quantile_50
    all_find_same_qfcat2_min = min_value(all_find_same_qfcat2)/query_avg_price.query_quantile_50
    all_adclick_same_qfcat2_min = min_value(all_adclick_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfcat2_min = min_value(all_clickbrand_same_qfcat2)/query_avg_price.query_quantile_50
    all_out_same_qfcat2_min = min_value(all_out_same_qfcat2)/query_avg_price.query_quantile_50
    all_click_same_qfcat2_avg = mean(all_click_same_qfcat2)/query_avg_price.query_quantile_50
    all_add_same_qfcat2_avg = mean(all_add_same_qfcat2)/query_avg_price.query_quantile_50
    all_order_same_qfcat2_avg = mean(all_order_same_qfcat2)/query_avg_price.query_quantile_50
    all_like_same_qfcat2_avg = mean(all_like_same_qfcat2)/query_avg_price.query_quantile_50
    all_collectb_same_qfcat2_avg = mean(all_collectb_same_qfcat2)/query_avg_price.query_quantile_50
    all_switch_same_qfcat2_avg = mean(all_switch_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickc_same_qfcat2_avg = mean(all_clickc_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickqa_same_qfcat2_avg = mean(all_clickqa_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickcs_same_qfcat2_avg = mean(all_clickcs_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickl_same_qfcat2_avg = mean(all_clickl_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickp_same_qfcat2_avg = mean(all_clickp_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickn_same_qfcat2_avg = mean(all_clickn_same_qfcat2)/query_avg_price.query_quantile_50
    all_find_same_qfcat2_avg = mean(all_find_same_qfcat2)/query_avg_price.query_quantile_50
    all_adclick_same_qfcat2_avg = mean(all_adclick_same_qfcat2)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfcat2_avg = mean(all_clickbrand_same_qfcat2)/query_avg_price.query_quantile_50
    all_out_same_qfcat2_avg = mean(all_out_same_qfcat2)/query_avg_price.query_quantile_50
    #
    all_click_same_qfbrand_max = max_value(all_click_same_qfbrand)/query_avg_price.query_quantile_50
    all_add_same_qfbrand_max = max_value(all_add_same_qfbrand)/query_avg_price.query_quantile_50
    all_order_same_qfbrand_max = max_value(all_order_same_qfbrand)/query_avg_price.query_quantile_50
    all_like_same_qfbrand_max = max_value(all_like_same_qfbrand)/query_avg_price.query_quantile_50
    all_collectb_same_qfbrand_max = max_value(all_collectb_same_qfbrand)/query_avg_price.query_quantile_50
    all_switch_same_qfbrand_max = max_value(all_switch_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickc_same_qfbrand_max = max_value(all_clickc_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickqa_same_qfbrand_max = max_value(all_clickqa_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickcs_same_qfbrand_max = max_value(all_clickcs_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickl_same_qfbrand_max = max_value(all_clickl_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickp_same_qfbrand_max = max_value(all_clickp_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickn_same_qfbrand_max = max_value(all_clickn_same_qfbrand)/query_avg_price.query_quantile_50
    all_find_same_qfbrand_max = max_value(all_find_same_qfbrand)/query_avg_price.query_quantile_50
    all_adclick_same_qfbrand_max = max_value(all_adclick_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfbrand_max = max_value(all_clickbrand_same_qfbrand)/query_avg_price.query_quantile_50
    all_out_same_qfbrand_max = max_value(all_out_same_qfbrand)/query_avg_price.query_quantile_50
    all_click_same_qfbrand_min = min_value(all_click_same_qfbrand)/query_avg_price.query_quantile_50
    all_add_same_qfbrand_min = min_value(all_add_same_qfbrand)/query_avg_price.query_quantile_50
    all_order_same_qfbrand_min = min_value(all_order_same_qfbrand)/query_avg_price.query_quantile_50
    all_like_same_qfbrand_min = min_value(all_like_same_qfbrand)/query_avg_price.query_quantile_50
    all_collectb_same_qfbrand_min = min_value(all_collectb_same_qfbrand)/query_avg_price.query_quantile_50
    all_switch_same_qfbrand_min = min_value(all_switch_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickc_same_qfbrand_min = min_value(all_clickc_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickqa_same_qfbrand_min = min_value(all_clickqa_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickcs_same_qfbrand_min = min_value(all_clickcs_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickl_same_qfbrand_min = min_value(all_clickl_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickp_same_qfbrand_min = min_value(all_clickp_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickn_same_qfbrand_min = min_value(all_clickn_same_qfbrand)/query_avg_price.query_quantile_50
    all_find_same_qfbrand_min = min_value(all_find_same_qfbrand)/query_avg_price.query_quantile_50
    all_adclick_same_qfbrand_min = min_value(all_adclick_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfbrand_min = min_value(all_clickbrand_same_qfbrand)/query_avg_price.query_quantile_50
    all_out_same_qfbrand_min = min_value(all_out_same_qfbrand)/query_avg_price.query_quantile_50
    all_click_same_qfbrand_avg = mean(all_click_same_qfbrand)/query_avg_price.query_quantile_50
    all_add_same_qfbrand_avg = mean(all_add_same_qfbrand)/query_avg_price.query_quantile_50
    all_order_same_qfbrand_avg = mean(all_order_same_qfbrand)/query_avg_price.query_quantile_50
    all_like_same_qfbrand_avg = mean(all_like_same_qfbrand)/query_avg_price.query_quantile_50
    all_collectb_same_qfbrand_avg = mean(all_collectb_same_qfbrand)/query_avg_price.query_quantile_50
    all_switch_same_qfbrand_avg = mean(all_switch_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickc_same_qfbrand_avg = mean(all_clickc_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickqa_same_qfbrand_avg = mean(all_clickqa_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickcs_same_qfbrand_avg = mean(all_clickcs_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickl_same_qfbrand_avg = mean(all_clickl_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickp_same_qfbrand_avg = mean(all_clickp_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickn_same_qfbrand_avg = mean(all_clickn_same_qfbrand)/query_avg_price.query_quantile_50
    all_find_same_qfbrand_avg = mean(all_find_same_qfbrand)/query_avg_price.query_quantile_50
    all_adclick_same_qfbrand_avg = mean(all_adclick_same_qfbrand)/query_avg_price.query_quantile_50
    all_clickbrand_same_qfbrand_avg = mean(all_clickbrand_same_qfbrand)/query_avg_price.query_quantile_50
    all_out_same_qfbrand_avg = mean(all_out_same_qfbrand)/query_avg_price.query_quantile_50
    #
    all_click_same_brand_max = max_value(all_click_same_brand)/query_avg_price.query_quantile_50
    all_add_same_brand_max = max_value(all_add_same_brand)/query_avg_price.query_quantile_50
    all_order_same_brand_max = max_value(all_order_same_brand)/query_avg_price.query_quantile_50
    all_like_same_brand_max = max_value(all_like_same_brand)/query_avg_price.query_quantile_50
    all_collectb_same_brand_max = max_value(all_collectb_same_brand)/query_avg_price.query_quantile_50
    all_switch_same_brand_max = max_value(all_switch_same_brand)/query_avg_price.query_quantile_50
    all_clickc_same_brand_max = max_value(all_clickc_same_brand)/query_avg_price.query_quantile_50
    all_clickqa_same_brand_max = max_value(all_clickqa_same_brand)/query_avg_price.query_quantile_50
    all_clickcs_same_brand_max = max_value(all_clickcs_same_brand)/query_avg_price.query_quantile_50
    all_clickl_same_brand_max = max_value(all_clickl_same_brand)/query_avg_price.query_quantile_50
    all_clickp_same_brand_max = max_value(all_clickp_same_brand)/query_avg_price.query_quantile_50
    all_clickn_same_brand_max = max_value(all_clickn_same_brand)/query_avg_price.query_quantile_50
    all_find_same_brand_max = max_value(all_find_same_brand)/query_avg_price.query_quantile_50
    all_adclick_same_brand_max = max_value(all_adclick_same_brand)/query_avg_price.query_quantile_50
    all_clickbrand_same_brand_max = max_value(all_clickbrand_same_brand)/query_avg_price.query_quantile_50
    all_out_same_brand_max = max_value(all_out_same_brand)/query_avg_price.query_quantile_50
    all_click_same_brand_min = min_value(all_click_same_brand)/query_avg_price.query_quantile_50
    all_add_same_brand_min = min_value(all_add_same_brand)/query_avg_price.query_quantile_50
    all_order_same_brand_min = min_value(all_order_same_brand)/query_avg_price.query_quantile_50
    all_like_same_brand_min = min_value(all_like_same_brand)/query_avg_price.query_quantile_50
    all_collectb_same_brand_min = min_value(all_collectb_same_brand)/query_avg_price.query_quantile_50
    all_switch_same_brand_min = min_value(all_switch_same_brand)/query_avg_price.query_quantile_50
    all_clickc_same_brand_min = min_value(all_clickc_same_brand)/query_avg_price.query_quantile_50
    all_clickqa_same_brand_min = min_value(all_clickqa_same_brand)/query_avg_price.query_quantile_50
    all_clickcs_same_brand_min = min_value(all_clickcs_same_brand)/query_avg_price.query_quantile_50
    all_clickl_same_brand_min = min_value(all_clickl_same_brand)/query_avg_price.query_quantile_50
    all_clickp_same_brand_min = min_value(all_clickp_same_brand)/query_avg_price.query_quantile_50
    all_clickn_same_brand_min = min_value(all_clickn_same_brand)/query_avg_price.query_quantile_50
    all_find_same_brand_min = min_value(all_find_same_brand)/query_avg_price.query_quantile_50
    all_adclick_same_brand_min = min_value(all_adclick_same_brand)/query_avg_price.query_quantile_50
    all_clickbrand_same_brand_min = min_value(all_clickbrand_same_brand)/query_avg_price.query_quantile_50
    all_out_same_brand_min = min_value(all_out_same_brand)/query_avg_price.query_quantile_50
    all_click_same_brand_avg = mean(all_click_same_brand)/query_avg_price.query_quantile_50
    all_add_same_brand_avg = mean(all_add_same_brand)/query_avg_price.query_quantile_50
    all_order_same_brand_avg = mean(all_order_same_brand)/query_avg_price.query_quantile_50
    all_like_same_brand_avg = mean(all_like_same_brand)/query_avg_price.query_quantile_50
    all_collectb_same_brand_avg = mean(all_collectb_same_brand)/query_avg_price.query_quantile_50
    all_switch_same_brand_avg = mean(all_switch_same_brand)/query_avg_price.query_quantile_50
    all_clickc_same_brand_avg = mean(all_clickc_same_brand)/query_avg_price.query_quantile_50
    all_clickqa_same_brand_avg = mean(all_clickqa_same_brand)/query_avg_price.query_quantile_50
    all_clickcs_same_brand_avg = mean(all_clickcs_same_brand)/query_avg_price.query_quantile_50
    all_clickl_same_brand_avg = mean(all_clickl_same_brand)/query_avg_price.query_quantile_50
    all_clickp_same_brand_avg = mean(all_clickp_same_brand)/query_avg_price.query_quantile_50
    all_clickn_same_brand_avg = mean(all_clickn_same_brand)/query_avg_price.query_quantile_50
    all_find_same_brand_avg = mean(all_find_same_brand)/query_avg_price.query_quantile_50
    all_adclick_same_brand_avg = mean(all_adclick_same_brand)/query_avg_price.query_quantile_50
    all_clickbrand_same_brand_avg = mean(all_clickbrand_same_brand)/query_avg_price.query_quantile_50
    all_out_same_brand_avg = mean(all_out_same_brand)/query_avg_price.query_quantile_50
    # rario之后的分桶
    query_quantile_50_bucket = [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2.0,2.1,2.2,2.3,2.4,2.5,2.6,2.7,2.8,2.9,3.0]
    all_click_same_cat2_max_offset = segment(all_click_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_add_same_cat2_max_offset = segment(all_add_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_order_same_cat2_max_offset = segment(all_order_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_like_same_cat2_max_offset = segment(all_like_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_collectb_same_cat2_max_offset = segment(all_collectb_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_switch_same_cat2_max_offset = segment(all_switch_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_clickc_same_cat2_max_offset = segment(all_clickc_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_clickqa_same_cat2_max_offset = segment(all_clickqa_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_clickcs_same_cat2_max_offset = segment(all_clickcs_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_clickl_same_cat2_max_offset = segment(all_clickl_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_clickp_same_cat2_max_offset = segment(all_clickp_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_clickn_same_cat2_max_offset = segment(all_clickn_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_find_same_cat2_max_offset = segment(all_find_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_adclick_same_cat2_max_offset = segment(all_adclick_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_cat2_max_offset = segment(all_clickbrand_same_cat2_max,query_quantile_50_bucket,start=-1)
    all_out_same_cat2_max_offset = segment(all_out_same_cat2_max,query_quantile_50_bucket,start=-1)
    #
    all_click_same_cat2_min_offset = segment(all_click_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_add_same_cat2_min_offset = segment(all_add_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_order_same_cat2_min_offset = segment(all_order_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_like_same_cat2_min_offset = segment(all_like_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_collectb_same_cat2_min_offset = segment(all_collectb_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_switch_same_cat2_min_offset = segment(all_switch_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_clickc_same_cat2_min_offset = segment(all_clickc_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_clickqa_same_cat2_min_offset = segment(all_clickqa_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_clickcs_same_cat2_min_offset = segment(all_clickcs_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_clickl_same_cat2_min_offset = segment(all_clickl_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_clickp_same_cat2_min_offset = segment(all_clickp_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_clickn_same_cat2_min_offset = segment(all_clickn_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_find_same_cat2_min_offset = segment(all_find_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_adclick_same_cat2_min_offset = segment(all_adclick_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_cat2_min_offset = segment(all_clickbrand_same_cat2_min,query_quantile_50_bucket,start=-1)
    all_out_same_cat2_min_offset = segment(all_out_same_cat2_min,query_quantile_50_bucket,start=-1)
    #
    all_click_same_cat2_avg_offset = segment(all_click_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_add_same_cat2_avg_offset = segment(all_add_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_order_same_cat2_avg_offset = segment(all_order_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_like_same_cat2_avg_offset = segment(all_like_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_collectb_same_cat2_avg_offset = segment(all_collectb_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_switch_same_cat2_avg_offset = segment(all_switch_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_clickc_same_cat2_avg_offset = segment(all_clickc_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_clickqa_same_cat2_avg_offset = segment(all_clickqa_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_clickcs_same_cat2_avg_offset = segment(all_clickcs_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_clickl_same_cat2_avg_offset = segment(all_clickl_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_clickp_same_cat2_avg_offset = segment(all_clickp_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_clickn_same_cat2_avg_offset = segment(all_clickn_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_find_same_cat2_avg_offset = segment(all_find_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_adclick_same_cat2_avg_offset = segment(all_adclick_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_cat2_avg_offset = segment(all_clickbrand_same_cat2_avg,query_quantile_50_bucket,start=-1)
    all_out_same_cat2_avg_offset = segment(all_out_same_cat2_avg,query_quantile_50_bucket,start=-1)
    #
    all_click_same_cat3_max_offset = segment(all_click_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_add_same_cat3_max_offset = segment(all_add_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_order_same_cat3_max_offset = segment(all_order_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_like_same_cat3_max_offset = segment(all_like_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_collectb_same_cat3_max_offset = segment(all_collectb_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_switch_same_cat3_max_offset = segment(all_switch_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_clickc_same_cat3_max_offset = segment(all_clickc_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_clickqa_same_cat3_max_offset = segment(all_clickqa_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_clickcs_same_cat3_max_offset = segment(all_clickcs_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_clickl_same_cat3_max_offset = segment(all_clickl_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_clickp_same_cat3_max_offset = segment(all_clickp_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_clickn_same_cat3_max_offset = segment(all_clickn_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_find_same_cat3_max_offset = segment(all_find_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_adclick_same_cat3_max_offset = segment(all_adclick_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_cat3_max_offset = segment(all_clickbrand_same_cat3_max,query_quantile_50_bucket,start=-1)
    all_out_same_cat3_max_offset = segment(all_out_same_cat3_max,query_quantile_50_bucket,start=-1)
    #
    all_click_same_cat3_min_offset = segment(all_click_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_add_same_cat3_min_offset = segment(all_add_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_order_same_cat3_min_offset = segment(all_order_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_like_same_cat3_min_offset = segment(all_like_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_collectb_same_cat3_min_offset = segment(all_collectb_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_switch_same_cat3_min_offset = segment(all_switch_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_clickc_same_cat3_min_offset = segment(all_clickc_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_clickqa_same_cat3_min_offset = segment(all_clickqa_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_clickcs_same_cat3_min_offset = segment(all_clickcs_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_clickl_same_cat3_min_offset = segment(all_clickl_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_clickp_same_cat3_min_offset = segment(all_clickp_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_clickn_same_cat3_min_offset = segment(all_clickn_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_find_same_cat3_min_offset = segment(all_find_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_adclick_same_cat3_min_offset = segment(all_adclick_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_cat3_min_offset = segment(all_clickbrand_same_cat3_min,query_quantile_50_bucket,start=-1)
    all_out_same_cat3_min_offset = segment(all_out_same_cat3_min,query_quantile_50_bucket,start=-1)
    #
    all_click_same_cat3_avg_offset = segment(all_click_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_add_same_cat3_avg_offset = segment(all_add_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_order_same_cat3_avg_offset = segment(all_order_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_like_same_cat3_avg_offset = segment(all_like_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_collectb_same_cat3_avg_offset = segment(all_collectb_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_switch_same_cat3_avg_offset = segment(all_switch_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_clickc_same_cat3_avg_offset = segment(all_clickc_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_clickqa_same_cat3_avg_offset = segment(all_clickqa_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_clickcs_same_cat3_avg_offset = segment(all_clickcs_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_clickl_same_cat3_avg_offset = segment(all_clickl_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_clickp_same_cat3_avg_offset = segment(all_clickp_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_clickn_same_cat3_avg_offset = segment(all_clickn_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_find_same_cat3_avg_offset = segment(all_find_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_adclick_same_cat3_avg_offset = segment(all_adclick_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_cat3_avg_offset = segment(all_clickbrand_same_cat3_avg,query_quantile_50_bucket,start=-1)
    all_out_same_cat3_avg_offset = segment(all_out_same_cat3_avg,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfcat3_max_offset = segment(all_click_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_add_same_qfcat3_max_offset = segment(all_add_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_order_same_qfcat3_max_offset = segment(all_order_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_like_same_qfcat3_max_offset = segment(all_like_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfcat3_max_offset = segment(all_collectb_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_switch_same_qfcat3_max_offset = segment(all_switch_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfcat3_max_offset = segment(all_clickc_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfcat3_max_offset = segment(all_clickqa_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfcat3_max_offset = segment(all_clickcs_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfcat3_max_offset = segment(all_clickl_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfcat3_max_offset = segment(all_clickp_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfcat3_max_offset = segment(all_clickn_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_find_same_qfcat3_max_offset = segment(all_find_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfcat3_max_offset = segment(all_adclick_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfcat3_max_offset = segment(all_clickbrand_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    all_out_same_qfcat3_max_offset = segment(all_out_same_qfcat3_max,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfcat3_min_offset = segment(all_click_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_add_same_qfcat3_min_offset = segment(all_add_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_order_same_qfcat3_min_offset = segment(all_order_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_like_same_qfcat3_min_offset = segment(all_like_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfcat3_min_offset = segment(all_collectb_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_switch_same_qfcat3_min_offset = segment(all_switch_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfcat3_min_offset = segment(all_clickc_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfcat3_min_offset = segment(all_clickqa_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfcat3_min_offset = segment(all_clickcs_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfcat3_min_offset = segment(all_clickl_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfcat3_min_offset = segment(all_clickp_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfcat3_min_offset = segment(all_clickn_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_find_same_qfcat3_min_offset = segment(all_find_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfcat3_min_offset = segment(all_adclick_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfcat3_min_offset = segment(all_clickbrand_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    all_out_same_qfcat3_min_offset = segment(all_out_same_qfcat3_min,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfcat3_avg_offset = segment(all_click_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_add_same_qfcat3_avg_offset = segment(all_add_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_order_same_qfcat3_avg_offset = segment(all_order_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_like_same_qfcat3_avg_offset = segment(all_like_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfcat3_avg_offset = segment(all_collectb_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_switch_same_qfcat3_avg_offset = segment(all_switch_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfcat3_avg_offset = segment(all_clickc_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfcat3_avg_offset = segment(all_clickqa_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfcat3_avg_offset = segment(all_clickcs_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfcat3_avg_offset = segment(all_clickl_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfcat3_avg_offset = segment(all_clickp_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfcat3_avg_offset = segment(all_clickn_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_find_same_qfcat3_avg_offset = segment(all_find_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfcat3_avg_offset = segment(all_adclick_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfcat3_avg_offset = segment(all_clickbrand_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    all_out_same_qfcat3_avg_offset = segment(all_out_same_qfcat3_avg,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfcat2_max_offset = segment(all_click_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_add_same_qfcat2_max_offset = segment(all_add_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_order_same_qfcat2_max_offset = segment(all_order_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_like_same_qfcat2_max_offset = segment(all_like_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfcat2_max_offset = segment(all_collectb_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_switch_same_qfcat2_max_offset = segment(all_switch_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfcat2_max_offset = segment(all_clickc_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfcat2_max_offset = segment(all_clickqa_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfcat2_max_offset = segment(all_clickcs_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfcat2_max_offset = segment(all_clickl_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfcat2_max_offset = segment(all_clickp_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfcat2_max_offset = segment(all_clickn_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_find_same_qfcat2_max_offset = segment(all_find_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfcat2_max_offset = segment(all_adclick_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfcat2_max_offset = segment(all_clickbrand_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    all_out_same_qfcat2_max_offset = segment(all_out_same_qfcat2_max,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfcat2_min_offset = segment(all_click_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_add_same_qfcat2_min_offset = segment(all_add_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_order_same_qfcat2_min_offset = segment(all_order_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_like_same_qfcat2_min_offset = segment(all_like_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfcat2_min_offset = segment(all_collectb_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_switch_same_qfcat2_min_offset = segment(all_switch_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfcat2_min_offset = segment(all_clickc_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfcat2_min_offset = segment(all_clickqa_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfcat2_min_offset = segment(all_clickcs_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfcat2_min_offset = segment(all_clickl_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfcat2_min_offset = segment(all_clickp_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfcat2_min_offset = segment(all_clickn_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_find_same_qfcat2_min_offset = segment(all_find_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfcat2_min_offset = segment(all_adclick_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfcat2_min_offset = segment(all_clickbrand_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    all_out_same_qfcat2_min_offset = segment(all_out_same_qfcat2_min,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfcat2_avg_offset = segment(all_click_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_add_same_qfcat2_avg_offset = segment(all_add_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_order_same_qfcat2_avg_offset = segment(all_order_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_like_same_qfcat2_avg_offset = segment(all_like_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfcat2_avg_offset = segment(all_collectb_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_switch_same_qfcat2_avg_offset = segment(all_switch_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfcat2_avg_offset = segment(all_clickc_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfcat2_avg_offset = segment(all_clickqa_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfcat2_avg_offset = segment(all_clickcs_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfcat2_avg_offset = segment(all_clickl_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfcat2_avg_offset = segment(all_clickp_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfcat2_avg_offset = segment(all_clickn_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_find_same_qfcat2_avg_offset = segment(all_find_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfcat2_avg_offset = segment(all_adclick_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfcat2_avg_offset = segment(all_clickbrand_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    all_out_same_qfcat2_avg_offset = segment(all_out_same_qfcat2_avg,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfbrand_max_offset = segment(all_click_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_add_same_qfbrand_max_offset = segment(all_add_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_order_same_qfbrand_max_offset = segment(all_order_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_like_same_qfbrand_max_offset = segment(all_like_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfbrand_max_offset = segment(all_collectb_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_switch_same_qfbrand_max_offset = segment(all_switch_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfbrand_max_offset = segment(all_clickc_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfbrand_max_offset = segment(all_clickqa_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfbrand_max_offset = segment(all_clickcs_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfbrand_max_offset = segment(all_clickl_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfbrand_max_offset = segment(all_clickp_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfbrand_max_offset = segment(all_clickn_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_find_same_qfbrand_max_offset = segment(all_find_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfbrand_max_offset = segment(all_adclick_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfbrand_max_offset = segment(all_clickbrand_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    all_out_same_qfbrand_max_offset = segment(all_out_same_qfbrand_max,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfbrand_min_offset = segment(all_click_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_add_same_qfbrand_min_offset = segment(all_add_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_order_same_qfbrand_min_offset = segment(all_order_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_like_same_qfbrand_min_offset = segment(all_like_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfbrand_min_offset = segment(all_collectb_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_switch_same_qfbrand_min_offset = segment(all_switch_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfbrand_min_offset = segment(all_clickc_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfbrand_min_offset = segment(all_clickqa_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfbrand_min_offset = segment(all_clickcs_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfbrand_min_offset = segment(all_clickl_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfbrand_min_offset = segment(all_clickp_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfbrand_min_offset = segment(all_clickn_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_find_same_qfbrand_min_offset = segment(all_find_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfbrand_min_offset = segment(all_adclick_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfbrand_min_offset = segment(all_clickbrand_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    all_out_same_qfbrand_min_offset = segment(all_out_same_qfbrand_min,query_quantile_50_bucket,start=-1)
    #
    all_click_same_qfbrand_avg_offset = segment(all_click_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_add_same_qfbrand_avg_offset = segment(all_add_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_order_same_qfbrand_avg_offset = segment(all_order_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_like_same_qfbrand_avg_offset = segment(all_like_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_collectb_same_qfbrand_avg_offset = segment(all_collectb_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_switch_same_qfbrand_avg_offset = segment(all_switch_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_clickc_same_qfbrand_avg_offset = segment(all_clickc_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_clickqa_same_qfbrand_avg_offset = segment(all_clickqa_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_clickcs_same_qfbrand_avg_offset = segment(all_clickcs_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_clickl_same_qfbrand_avg_offset = segment(all_clickl_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_clickp_same_qfbrand_avg_offset = segment(all_clickp_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_clickn_same_qfbrand_avg_offset = segment(all_clickn_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_find_same_qfbrand_avg_offset = segment(all_find_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_adclick_same_qfbrand_avg_offset = segment(all_adclick_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_qfbrand_avg_offset = segment(all_clickbrand_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    all_out_same_qfbrand_avg_offset = segment(all_out_same_qfbrand_avg,query_quantile_50_bucket,start=-1)
    #
    all_click_same_brand_max_offset = segment(all_click_same_brand_max,query_quantile_50_bucket,start=-1)
    all_add_same_brand_max_offset = segment(all_add_same_brand_max,query_quantile_50_bucket,start=-1)
    all_order_same_brand_max_offset = segment(all_order_same_brand_max,query_quantile_50_bucket,start=-1)
    all_like_same_brand_max_offset = segment(all_like_same_brand_max,query_quantile_50_bucket,start=-1)
    all_collectb_same_brand_max_offset = segment(all_collectb_same_brand_max,query_quantile_50_bucket,start=-1)
    all_switch_same_brand_max_offset = segment(all_switch_same_brand_max,query_quantile_50_bucket,start=-1)
    all_clickc_same_brand_max_offset = segment(all_clickc_same_brand_max,query_quantile_50_bucket,start=-1)
    all_clickqa_same_brand_max_offset = segment(all_clickqa_same_brand_max,query_quantile_50_bucket,start=-1)
    all_clickcs_same_brand_max_offset = segment(all_clickcs_same_brand_max,query_quantile_50_bucket,start=-1)
    all_clickl_same_brand_max_offset = segment(all_clickl_same_brand_max,query_quantile_50_bucket,start=-1)
    all_clickp_same_brand_max_offset = segment(all_clickp_same_brand_max,query_quantile_50_bucket,start=-1)
    all_clickn_same_brand_max_offset = segment(all_clickn_same_brand_max,query_quantile_50_bucket,start=-1)
    all_find_same_brand_max_offset = segment(all_find_same_brand_max,query_quantile_50_bucket,start=-1)
    all_adclick_same_brand_max_offset = segment(all_adclick_same_brand_max,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_brand_max_offset = segment(all_clickbrand_same_brand_max,query_quantile_50_bucket,start=-1)
    all_out_same_brand_max_offset = segment(all_out_same_brand_max,query_quantile_50_bucket,start=-1)
    #
    all_click_same_brand_min_offset = segment(all_click_same_brand_min,query_quantile_50_bucket,start=-1)
    all_add_same_brand_min_offset = segment(all_add_same_brand_min,query_quantile_50_bucket,start=-1)
    all_order_same_brand_min_offset = segment(all_order_same_brand_min,query_quantile_50_bucket,start=-1)
    all_like_same_brand_min_offset = segment(all_like_same_brand_min,query_quantile_50_bucket,start=-1)
    all_collectb_same_brand_min_offset = segment(all_collectb_same_brand_min,query_quantile_50_bucket,start=-1)
    all_switch_same_brand_min_offset = segment(all_switch_same_brand_min,query_quantile_50_bucket,start=-1)
    all_clickc_same_brand_min_offset = segment(all_clickc_same_brand_min,query_quantile_50_bucket,start=-1)
    all_clickqa_same_brand_min_offset = segment(all_clickqa_same_brand_min,query_quantile_50_bucket,start=-1)
    all_clickcs_same_brand_min_offset = segment(all_clickcs_same_brand_min,query_quantile_50_bucket,start=-1)
    all_clickl_same_brand_min_offset = segment(all_clickl_same_brand_min,query_quantile_50_bucket,start=-1)
    all_clickp_same_brand_min_offset = segment(all_clickp_same_brand_min,query_quantile_50_bucket,start=-1)
    all_clickn_same_brand_min_offset = segment(all_clickn_same_brand_min,query_quantile_50_bucket,start=-1)
    all_find_same_brand_min_offset = segment(all_find_same_brand_min,query_quantile_50_bucket,start=-1)
    all_adclick_same_brand_min_offset = segment(all_adclick_same_brand_min,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_brand_min_offset = segment(all_clickbrand_same_brand_min,query_quantile_50_bucket,start=-1)
    all_out_same_brand_min_offset = segment(all_out_same_brand_min,query_quantile_50_bucket,start=-1)
    #
    all_click_same_brand_avg_offset = segment(all_click_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_add_same_brand_avg_offset = segment(all_add_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_order_same_brand_avg_offset = segment(all_order_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_like_same_brand_avg_offset = segment(all_like_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_collectb_same_brand_avg_offset = segment(all_collectb_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_switch_same_brand_avg_offset = segment(all_switch_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_clickc_same_brand_avg_offset = segment(all_clickc_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_clickqa_same_brand_avg_offset = segment(all_clickqa_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_clickcs_same_brand_avg_offset = segment(all_clickcs_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_clickl_same_brand_avg_offset = segment(all_clickl_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_clickp_same_brand_avg_offset = segment(all_clickp_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_clickn_same_brand_avg_offset = segment(all_clickn_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_find_same_brand_avg_offset = segment(all_find_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_adclick_same_brand_avg_offset = segment(all_adclick_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_clickbrand_same_brand_avg_offset = segment(all_clickbrand_same_brand_avg,query_quantile_50_bucket,start=-1)
    all_out_same_brand_avg_offset = segment(all_out_same_brand_avg,query_quantile_50_bucket,start=-1)
    ##
    query_quantile_bucket = [query_avg_price.query_quantile_10,query_avg_price.query_quantile_25,query_avg_price.query_quantile_50,query_avg_price.query_quantile_75,query_avg_price.query_quantile_90]
    all_click_same_cat2_max_in_query_quantile_offset = segment(max_value(all_click_same_cat2),query_quantile_bucket,start=-1)
    all_add_same_cat2_max_in_query_quantile_offset = segment(max_value(all_add_same_cat2),query_quantile_bucket,start=-1)
    all_order_same_cat2_max_in_query_quantile_offset = segment(max_value(all_order_same_cat2),query_quantile_bucket,start=-1)
    all_like_same_cat2_max_in_query_quantile_offset = segment(max_value(all_like_same_cat2),query_quantile_bucket,start=-1)
    all_collectb_same_cat2_max_in_query_quantile_offset = segment(max_value(all_collectb_same_cat2),query_quantile_bucket,start=-1)
    all_switch_same_cat2_max_in_query_quantile_offset = segment(max_value(all_switch_same_cat2),query_quantile_bucket,start=-1)
    all_clickc_same_cat2_max_in_query_quantile_offset = segment(max_value(all_clickc_same_cat2),query_quantile_bucket,start=-1)
    all_clickqa_same_cat2_max_in_query_quantile_offset = segment(max_value(all_clickqa_same_cat2),query_quantile_bucket,start=-1)
    all_clickcs_same_cat2_max_in_query_quantile_offset = segment(max_value(all_clickcs_same_cat2),query_quantile_bucket,start=-1)
    all_clickl_same_cat2_max_in_query_quantile_offset = segment(max_value(all_clickl_same_cat2),query_quantile_bucket,start=-1)
    all_clickp_same_cat2_max_in_query_quantile_offset = segment(max_value(all_clickp_same_cat2),query_quantile_bucket,start=-1)
    all_clickn_same_cat2_max_in_query_quantile_offset = segment(max_value(all_clickn_same_cat2),query_quantile_bucket,start=-1)
    all_find_same_cat2_max_in_query_quantile_offset = segment(max_value(all_find_same_cat2),query_quantile_bucket,start=-1)
    all_adclick_same_cat2_max_in_query_quantile_offset = segment(max_value(all_adclick_same_cat2),query_quantile_bucket,start=-1)
    all_clickbrand_same_cat2_max_in_query_quantile_offset = segment(max_value(all_clickbrand_same_cat2),query_quantile_bucket,start=-1)
    all_out_same_cat2_max_in_query_quantile_offset = segment(max_value(all_out_same_cat2),query_quantile_bucket,start=-1)
    all_click_same_cat2_min_in_query_quantile_offset = segment(min_value(all_click_same_cat2),query_quantile_bucket,start=-1)
    all_add_same_cat2_min_in_query_quantile_offset = segment(min_value(all_add_same_cat2),query_quantile_bucket,start=-1)
    all_order_same_cat2_min_in_query_quantile_offset = segment(min_value(all_order_same_cat2),query_quantile_bucket,start=-1)
    all_like_same_cat2_min_in_query_quantile_offset = segment(min_value(all_like_same_cat2),query_quantile_bucket,start=-1)
    all_collectb_same_cat2_min_in_query_quantile_offset = segment(min_value(all_collectb_same_cat2),query_quantile_bucket,start=-1)
    all_switch_same_cat2_min_in_query_quantile_offset = segment(min_value(all_switch_same_cat2),query_quantile_bucket,start=-1)
    all_clickc_same_cat2_min_in_query_quantile_offset = segment(min_value(all_clickc_same_cat2),query_quantile_bucket,start=-1)
    all_clickqa_same_cat2_min_in_query_quantile_offset = segment(min_value(all_clickqa_same_cat2),query_quantile_bucket,start=-1)
    all_clickcs_same_cat2_min_in_query_quantile_offset = segment(min_value(all_clickcs_same_cat2),query_quantile_bucket,start=-1)
    all_clickl_same_cat2_min_in_query_quantile_offset = segment(min_value(all_clickl_same_cat2),query_quantile_bucket,start=-1)
    all_clickp_same_cat2_min_in_query_quantile_offset = segment(min_value(all_clickp_same_cat2),query_quantile_bucket,start=-1)
    all_clickn_same_cat2_min_in_query_quantile_offset = segment(min_value(all_clickn_same_cat2),query_quantile_bucket,start=-1)
    all_find_same_cat2_min_in_query_quantile_offset = segment(min_value(all_find_same_cat2),query_quantile_bucket,start=-1)
    all_adclick_same_cat2_min_in_query_quantile_offset = segment(min_value(all_adclick_same_cat2),query_quantile_bucket,start=-1)
    all_clickbrand_same_cat2_min_in_query_quantile_offset = segment(min_value(all_clickbrand_same_cat2),query_quantile_bucket,start=-1)
    all_out_same_cat2_min_in_query_quantile_offset = segment(min_value(all_out_same_cat2),query_quantile_bucket,start=-1)
    all_click_same_cat2_avg_in_query_quantile_offset = segment(mean(all_click_same_cat2),query_quantile_bucket,start=-1)
    all_add_same_cat2_avg_in_query_quantile_offset = segment(mean(all_add_same_cat2),query_quantile_bucket,start=-1)
    all_order_same_cat2_avg_in_query_quantile_offset = segment(mean(all_order_same_cat2),query_quantile_bucket,start=-1)
    all_like_same_cat2_avg_in_query_quantile_offset = segment(mean(all_like_same_cat2),query_quantile_bucket,start=-1)
    all_collectb_same_cat2_avg_in_query_quantile_offset = segment(mean(all_collectb_same_cat2),query_quantile_bucket,start=-1)
    all_switch_same_cat2_avg_in_query_quantile_offset = segment(mean(all_switch_same_cat2),query_quantile_bucket,start=-1)
    all_clickc_same_cat2_avg_in_query_quantile_offset = segment(mean(all_clickc_same_cat2),query_quantile_bucket,start=-1)
    all_clickqa_same_cat2_avg_in_query_quantile_offset = segment(mean(all_clickqa_same_cat2),query_quantile_bucket,start=-1)
    all_clickcs_same_cat2_avg_in_query_quantile_offset = segment(mean(all_clickcs_same_cat2),query_quantile_bucket,start=-1)
    all_clickl_same_cat2_avg_in_query_quantile_offset = segment(mean(all_clickl_same_cat2),query_quantile_bucket,start=-1)
    all_clickp_same_cat2_avg_in_query_quantile_offset = segment(mean(all_clickp_same_cat2),query_quantile_bucket,start=-1)
    all_clickn_same_cat2_avg_in_query_quantile_offset = segment(mean(all_clickn_same_cat2),query_quantile_bucket,start=-1)
    all_find_same_cat2_avg_in_query_quantile_offset = segment(mean(all_find_same_cat2),query_quantile_bucket,start=-1)
    all_adclick_same_cat2_avg_in_query_quantile_offset = segment(mean(all_adclick_same_cat2),query_quantile_bucket,start=-1)
    all_clickbrand_same_cat2_avg_in_query_quantile_offset = segment(mean(all_clickbrand_same_cat2),query_quantile_bucket,start=-1)
    all_out_same_cat2_avg_in_query_quantile_offset = segment(mean(all_out_same_cat2),query_quantile_bucket,start=-1)
    #
    all_click_same_cat3_max_in_query_quantile_offset = segment(max_value(all_click_same_cat3),query_quantile_bucket,start=-1)
    all_add_same_cat3_max_in_query_quantile_offset = segment(max_value(all_add_same_cat3),query_quantile_bucket,start=-1)
    all_order_same_cat3_max_in_query_quantile_offset = segment(max_value(all_order_same_cat3),query_quantile_bucket,start=-1)
    all_like_same_cat3_max_in_query_quantile_offset = segment(max_value(all_like_same_cat3),query_quantile_bucket,start=-1)
    all_collectb_same_cat3_max_in_query_quantile_offset = segment(max_value(all_collectb_same_cat3),query_quantile_bucket,start=-1)
    all_switch_same_cat3_max_in_query_quantile_offset = segment(max_value(all_switch_same_cat3),query_quantile_bucket,start=-1)
    all_clickc_same_cat3_max_in_query_quantile_offset = segment(max_value(all_clickc_same_cat3),query_quantile_bucket,start=-1)
    all_clickqa_same_cat3_max_in_query_quantile_offset = segment(max_value(all_clickqa_same_cat3),query_quantile_bucket,start=-1)
    all_clickcs_same_cat3_max_in_query_quantile_offset = segment(max_value(all_clickcs_same_cat3),query_quantile_bucket,start=-1)
    all_clickl_same_cat3_max_in_query_quantile_offset = segment(max_value(all_clickl_same_cat3),query_quantile_bucket,start=-1)
    all_clickp_same_cat3_max_in_query_quantile_offset = segment(max_value(all_clickp_same_cat3),query_quantile_bucket,start=-1)
    all_clickn_same_cat3_max_in_query_quantile_offset = segment(max_value(all_clickn_same_cat3),query_quantile_bucket,start=-1)
    all_find_same_cat3_max_in_query_quantile_offset = segment(max_value(all_find_same_cat3),query_quantile_bucket,start=-1)
    all_adclick_same_cat3_max_in_query_quantile_offset = segment(max_value(all_adclick_same_cat3),query_quantile_bucket,start=-1)
    all_clickbrand_same_cat3_max_in_query_quantile_offset = segment(max_value(all_clickbrand_same_cat3),query_quantile_bucket,start=-1)
    all_out_same_cat3_max_in_query_quantile_offset = segment(max_value(all_out_same_cat3),query_quantile_bucket,start=-1)
    all_click_same_cat3_min_in_query_quantile_offset = segment(min_value(all_click_same_cat3),query_quantile_bucket,start=-1)
    all_add_same_cat3_min_in_query_quantile_offset = segment(min_value(all_add_same_cat3),query_quantile_bucket,start=-1)
    all_order_same_cat3_min_in_query_quantile_offset = segment(min_value(all_order_same_cat3),query_quantile_bucket,start=-1)
    all_like_same_cat3_min_in_query_quantile_offset = segment(min_value(all_like_same_cat3),query_quantile_bucket,start=-1)
    all_collectb_same_cat3_min_in_query_quantile_offset = segment(min_value(all_collectb_same_cat3),query_quantile_bucket,start=-1)
    all_switch_same_cat3_min_in_query_quantile_offset = segment(min_value(all_switch_same_cat3),query_quantile_bucket,start=-1)
    all_clickc_same_cat3_min_in_query_quantile_offset = segment(min_value(all_clickc_same_cat3),query_quantile_bucket,start=-1)
    all_clickqa_same_cat3_min_in_query_quantile_offset = segment(min_value(all_clickqa_same_cat3),query_quantile_bucket,start=-1)
    all_clickcs_same_cat3_min_in_query_quantile_offset = segment(min_value(all_clickcs_same_cat3),query_quantile_bucket,start=-1)
    all_clickl_same_cat3_min_in_query_quantile_offset = segment(min_value(all_clickl_same_cat3),query_quantile_bucket,start=-1)
    all_clickp_same_cat3_min_in_query_quantile_offset = segment(min_value(all_clickp_same_cat3),query_quantile_bucket,start=-1)
    all_clickn_same_cat3_min_in_query_quantile_offset = segment(min_value(all_clickn_same_cat3),query_quantile_bucket,start=-1)
    all_find_same_cat3_min_in_query_quantile_offset = segment(min_value(all_find_same_cat3),query_quantile_bucket,start=-1)
    all_adclick_same_cat3_min_in_query_quantile_offset = segment(min_value(all_adclick_same_cat3),query_quantile_bucket,start=-1)
    all_clickbrand_same_cat3_min_in_query_quantile_offset = segment(min_value(all_clickbrand_same_cat3),query_quantile_bucket,start=-1)
    all_out_same_cat3_min_in_query_quantile_offset = segment(min_value(all_out_same_cat3),query_quantile_bucket,start=-1)
    all_click_same_cat3_avg_in_query_quantile_offset = segment(mean(all_click_same_cat3),query_quantile_bucket,start=-1)
    all_add_same_cat3_avg_in_query_quantile_offset = segment(mean(all_add_same_cat3),query_quantile_bucket,start=-1)
    all_order_same_cat3_avg_in_query_quantile_offset = segment(mean(all_order_same_cat3),query_quantile_bucket,start=-1)
    all_like_same_cat3_avg_in_query_quantile_offset = segment(mean(all_like_same_cat3),query_quantile_bucket,start=-1)
    all_collectb_same_cat3_avg_in_query_quantile_offset = segment(mean(all_collectb_same_cat3),query_quantile_bucket,start=-1)
    all_switch_same_cat3_avg_in_query_quantile_offset = segment(mean(all_switch_same_cat3),query_quantile_bucket,start=-1)
    all_clickc_same_cat3_avg_in_query_quantile_offset = segment(mean(all_clickc_same_cat3),query_quantile_bucket,start=-1)
    all_clickqa_same_cat3_avg_in_query_quantile_offset = segment(mean(all_clickqa_same_cat3),query_quantile_bucket,start=-1)
    all_clickcs_same_cat3_avg_in_query_quantile_offset = segment(mean(all_clickcs_same_cat3),query_quantile_bucket,start=-1)
    all_clickl_same_cat3_avg_in_query_quantile_offset = segment(mean(all_clickl_same_cat3),query_quantile_bucket,start=-1)
    all_clickp_same_cat3_avg_in_query_quantile_offset = segment(mean(all_clickp_same_cat3),query_quantile_bucket,start=-1)
    all_clickn_same_cat3_avg_in_query_quantile_offset = segment(mean(all_clickn_same_cat3),query_quantile_bucket,start=-1)
    all_find_same_cat3_avg_in_query_quantile_offset = segment(mean(all_find_same_cat3),query_quantile_bucket,start=-1)
    all_adclick_same_cat3_avg_in_query_quantile_offset = segment(mean(all_adclick_same_cat3),query_quantile_bucket,start=-1)
    all_clickbrand_same_cat3_avg_in_query_quantile_offset = segment(mean(all_clickbrand_same_cat3),query_quantile_bucket,start=-1)
    all_out_same_cat3_avg_in_query_quantile_offset = segment(mean(all_out_same_cat3),query_quantile_bucket,start=-1)
    #
    all_click_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_click_same_qfcat3),query_quantile_bucket,start=-1)
    all_add_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_add_same_qfcat3),query_quantile_bucket,start=-1)
    all_order_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_order_same_qfcat3),query_quantile_bucket,start=-1)
    all_like_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_like_same_qfcat3),query_quantile_bucket,start=-1)
    all_collectb_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_collectb_same_qfcat3),query_quantile_bucket,start=-1)
    all_switch_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_switch_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickc_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_clickc_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickqa_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_clickqa_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickcs_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_clickcs_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickl_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_clickl_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickp_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_clickp_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickn_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_clickn_same_qfcat3),query_quantile_bucket,start=-1)
    all_find_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_find_same_qfcat3),query_quantile_bucket,start=-1)
    all_adclick_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_adclick_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_clickbrand_same_qfcat3),query_quantile_bucket,start=-1)
    all_out_same_qfcat3_max_in_query_quantile_offset = segment(max_value(all_out_same_qfcat3),query_quantile_bucket,start=-1)
    all_click_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_click_same_qfcat3),query_quantile_bucket,start=-1)
    all_add_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_add_same_qfcat3),query_quantile_bucket,start=-1)
    all_order_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_order_same_qfcat3),query_quantile_bucket,start=-1)
    all_like_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_like_same_qfcat3),query_quantile_bucket,start=-1)
    all_collectb_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_collectb_same_qfcat3),query_quantile_bucket,start=-1)
    all_switch_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_switch_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickc_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_clickc_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickqa_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_clickqa_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickcs_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_clickcs_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickl_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_clickl_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickp_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_clickp_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickn_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_clickn_same_qfcat3),query_quantile_bucket,start=-1)
    all_find_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_find_same_qfcat3),query_quantile_bucket,start=-1)
    all_adclick_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_adclick_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_clickbrand_same_qfcat3),query_quantile_bucket,start=-1)
    all_out_same_qfcat3_min_in_query_quantile_offset = segment(min_value(all_out_same_qfcat3),query_quantile_bucket,start=-1)
    all_click_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_click_same_qfcat3),query_quantile_bucket,start=-1)
    all_add_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_add_same_qfcat3),query_quantile_bucket,start=-1)
    all_order_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_order_same_qfcat3),query_quantile_bucket,start=-1)
    all_like_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_like_same_qfcat3),query_quantile_bucket,start=-1)
    all_collectb_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_collectb_same_qfcat3),query_quantile_bucket,start=-1)
    all_switch_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_switch_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickc_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_clickc_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickqa_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_clickqa_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickcs_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_clickcs_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickl_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_clickl_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickp_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_clickp_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickn_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_clickn_same_qfcat3),query_quantile_bucket,start=-1)
    all_find_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_find_same_qfcat3),query_quantile_bucket,start=-1)
    all_adclick_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_adclick_same_qfcat3),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_clickbrand_same_qfcat3),query_quantile_bucket,start=-1)
    all_out_same_qfcat3_avg_in_query_quantile_offset = segment(mean(all_out_same_qfcat3),query_quantile_bucket,start=-1)
    #
    all_click_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_click_same_qfcat2),query_quantile_bucket,start=-1)
    all_add_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_add_same_qfcat2),query_quantile_bucket,start=-1)
    all_order_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_order_same_qfcat2),query_quantile_bucket,start=-1)
    all_like_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_like_same_qfcat2),query_quantile_bucket,start=-1)
    all_collectb_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_collectb_same_qfcat2),query_quantile_bucket,start=-1)
    all_switch_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_switch_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickc_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_clickc_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickqa_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_clickqa_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickcs_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_clickcs_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickl_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_clickl_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickp_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_clickp_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickn_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_clickn_same_qfcat2),query_quantile_bucket,start=-1)
    all_find_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_find_same_qfcat2),query_quantile_bucket,start=-1)
    all_adclick_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_adclick_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_clickbrand_same_qfcat2),query_quantile_bucket,start=-1)
    all_out_same_qfcat2_max_in_query_quantile_offset = segment(max_value(all_out_same_qfcat2),query_quantile_bucket,start=-1)
    all_click_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_click_same_qfcat2),query_quantile_bucket,start=-1)
    all_add_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_add_same_qfcat2),query_quantile_bucket,start=-1)
    all_order_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_order_same_qfcat2),query_quantile_bucket,start=-1)
    all_like_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_like_same_qfcat2),query_quantile_bucket,start=-1)
    all_collectb_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_collectb_same_qfcat2),query_quantile_bucket,start=-1)
    all_switch_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_switch_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickc_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_clickc_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickqa_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_clickqa_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickcs_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_clickcs_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickl_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_clickl_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickp_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_clickp_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickn_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_clickn_same_qfcat2),query_quantile_bucket,start=-1)
    all_find_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_find_same_qfcat2),query_quantile_bucket,start=-1)
    all_adclick_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_adclick_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_clickbrand_same_qfcat2),query_quantile_bucket,start=-1)
    all_out_same_qfcat2_min_in_query_quantile_offset = segment(min_value(all_out_same_qfcat2),query_quantile_bucket,start=-1)
    all_click_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_click_same_qfcat2),query_quantile_bucket,start=-1)
    all_add_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_add_same_qfcat2),query_quantile_bucket,start=-1)
    all_order_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_order_same_qfcat2),query_quantile_bucket,start=-1)
    all_like_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_like_same_qfcat2),query_quantile_bucket,start=-1)
    all_collectb_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_collectb_same_qfcat2),query_quantile_bucket,start=-1)
    all_switch_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_switch_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickc_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_clickc_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickqa_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_clickqa_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickcs_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_clickcs_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickl_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_clickl_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickp_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_clickp_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickn_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_clickn_same_qfcat2),query_quantile_bucket,start=-1)
    all_find_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_find_same_qfcat2),query_quantile_bucket,start=-1)
    all_adclick_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_adclick_same_qfcat2),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_clickbrand_same_qfcat2),query_quantile_bucket,start=-1)
    all_out_same_qfcat2_avg_in_query_quantile_offset = segment(mean(all_out_same_qfcat2),query_quantile_bucket,start=-1)
    #
    all_click_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_click_same_qfbrand),query_quantile_bucket,start=-1)
    all_add_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_add_same_qfbrand),query_quantile_bucket,start=-1)
    all_order_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_order_same_qfbrand),query_quantile_bucket,start=-1)
    all_like_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_like_same_qfbrand),query_quantile_bucket,start=-1)
    all_collectb_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_collectb_same_qfbrand),query_quantile_bucket,start=-1)
    all_switch_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_switch_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickc_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_clickc_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickqa_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_clickqa_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickcs_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_clickcs_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickl_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_clickl_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickp_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_clickp_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickn_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_clickn_same_qfbrand),query_quantile_bucket,start=-1)
    all_find_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_find_same_qfbrand),query_quantile_bucket,start=-1)
    all_adclick_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_adclick_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_clickbrand_same_qfbrand),query_quantile_bucket,start=-1)
    all_out_same_qfbrand_max_in_query_quantile_offset = segment(max_value(all_out_same_qfbrand),query_quantile_bucket,start=-1)
    all_click_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_click_same_qfbrand),query_quantile_bucket,start=-1)
    all_add_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_add_same_qfbrand),query_quantile_bucket,start=-1)
    all_order_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_order_same_qfbrand),query_quantile_bucket,start=-1)
    all_like_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_like_same_qfbrand),query_quantile_bucket,start=-1)
    all_collectb_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_collectb_same_qfbrand),query_quantile_bucket,start=-1)
    all_switch_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_switch_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickc_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_clickc_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickqa_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_clickqa_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickcs_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_clickcs_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickl_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_clickl_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickp_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_clickp_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickn_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_clickn_same_qfbrand),query_quantile_bucket,start=-1)
    all_find_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_find_same_qfbrand),query_quantile_bucket,start=-1)
    all_adclick_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_adclick_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_clickbrand_same_qfbrand),query_quantile_bucket,start=-1)
    all_out_same_qfbrand_min_in_query_quantile_offset = segment(min_value(all_out_same_qfbrand),query_quantile_bucket,start=-1)
    all_click_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_click_same_qfbrand),query_quantile_bucket,start=-1)
    all_add_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_add_same_qfbrand),query_quantile_bucket,start=-1)
    all_order_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_order_same_qfbrand),query_quantile_bucket,start=-1)
    all_like_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_like_same_qfbrand),query_quantile_bucket,start=-1)
    all_collectb_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_collectb_same_qfbrand),query_quantile_bucket,start=-1)
    all_switch_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_switch_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickc_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_clickc_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickqa_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_clickqa_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickcs_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_clickcs_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickl_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_clickl_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickp_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_clickp_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickn_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_clickn_same_qfbrand),query_quantile_bucket,start=-1)
    all_find_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_find_same_qfbrand),query_quantile_bucket,start=-1)
    all_adclick_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_adclick_same_qfbrand),query_quantile_bucket,start=-1)
    all_clickbrand_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_clickbrand_same_qfbrand),query_quantile_bucket,start=-1)
    all_out_same_qfbrand_avg_in_query_quantile_offset = segment(mean(all_out_same_qfbrand),query_quantile_bucket,start=-1)
    #
    all_click_same_brand_max_in_query_quantile_offset = segment(max_value(all_click_same_brand),query_quantile_bucket,start=-1)
    all_add_same_brand_max_in_query_quantile_offset = segment(max_value(all_add_same_brand),query_quantile_bucket,start=-1)
    all_order_same_brand_max_in_query_quantile_offset = segment(max_value(all_order_same_brand),query_quantile_bucket,start=-1)
    all_like_same_brand_max_in_query_quantile_offset = segment(max_value(all_like_same_brand),query_quantile_bucket,start=-1)
    all_collectb_same_brand_max_in_query_quantile_offset = segment(max_value(all_collectb_same_brand),query_quantile_bucket,start=-1)
    all_switch_same_brand_max_in_query_quantile_offset = segment(max_value(all_switch_same_brand),query_quantile_bucket,start=-1)
    all_clickc_same_brand_max_in_query_quantile_offset = segment(max_value(all_clickc_same_brand),query_quantile_bucket,start=-1)
    all_clickqa_same_brand_max_in_query_quantile_offset = segment(max_value(all_clickqa_same_brand),query_quantile_bucket,start=-1)
    all_clickcs_same_brand_max_in_query_quantile_offset = segment(max_value(all_clickcs_same_brand),query_quantile_bucket,start=-1)
    all_clickl_same_brand_max_in_query_quantile_offset = segment(max_value(all_clickl_same_brand),query_quantile_bucket,start=-1)
    all_clickp_same_brand_max_in_query_quantile_offset = segment(max_value(all_clickp_same_brand),query_quantile_bucket,start=-1)
    all_clickn_same_brand_max_in_query_quantile_offset = segment(max_value(all_clickn_same_brand),query_quantile_bucket,start=-1)
    all_find_same_brand_max_in_query_quantile_offset = segment(max_value(all_find_same_brand),query_quantile_bucket,start=-1)
    all_adclick_same_brand_max_in_query_quantile_offset = segment(max_value(all_adclick_same_brand),query_quantile_bucket,start=-1)
    all_clickbrand_same_brand_max_in_query_quantile_offset = segment(max_value(all_clickbrand_same_brand),query_quantile_bucket,start=-1)
    all_out_same_brand_max_in_query_quantile_offset = segment(max_value(all_out_same_brand),query_quantile_bucket,start=-1)
    all_click_same_brand_min_in_query_quantile_offset = segment(min_value(all_click_same_brand),query_quantile_bucket,start=-1)
    all_add_same_brand_min_in_query_quantile_offset = segment(min_value(all_add_same_brand),query_quantile_bucket,start=-1)
    all_order_same_brand_min_in_query_quantile_offset = segment(min_value(all_order_same_brand),query_quantile_bucket,start=-1)
    all_like_same_brand_min_in_query_quantile_offset = segment(min_value(all_like_same_brand),query_quantile_bucket,start=-1)
    all_collectb_same_brand_min_in_query_quantile_offset = segment(min_value(all_collectb_same_brand),query_quantile_bucket,start=-1)
    all_switch_same_brand_min_in_query_quantile_offset = segment(min_value(all_switch_same_brand),query_quantile_bucket,start=-1)
    all_clickc_same_brand_min_in_query_quantile_offset = segment(min_value(all_clickc_same_brand),query_quantile_bucket,start=-1)
    all_clickqa_same_brand_min_in_query_quantile_offset = segment(min_value(all_clickqa_same_brand),query_quantile_bucket,start=-1)
    all_clickcs_same_brand_min_in_query_quantile_offset = segment(min_value(all_clickcs_same_brand),query_quantile_bucket,start=-1)
    all_clickl_same_brand_min_in_query_quantile_offset = segment(min_value(all_clickl_same_brand),query_quantile_bucket,start=-1)
    all_clickp_same_brand_min_in_query_quantile_offset = segment(min_value(all_clickp_same_brand),query_quantile_bucket,start=-1)
    all_clickn_same_brand_min_in_query_quantile_offset = segment(min_value(all_clickn_same_brand),query_quantile_bucket,start=-1)
    all_find_same_brand_min_in_query_quantile_offset = segment(min_value(all_find_same_brand),query_quantile_bucket,start=-1)
    all_adclick_same_brand_min_in_query_quantile_offset = segment(min_value(all_adclick_same_brand),query_quantile_bucket,start=-1)
    all_clickbrand_same_brand_min_in_query_quantile_offset = segment(min_value(all_clickbrand_same_brand),query_quantile_bucket,start=-1)
    all_out_same_brand_min_in_query_quantile_offset = segment(min_value(all_out_same_brand),query_quantile_bucket,start=-1)
    all_click_same_brand_avg_in_query_quantile_offset = segment(mean(all_click_same_brand),query_quantile_bucket,start=-1)
    all_add_same_brand_avg_in_query_quantile_offset = segment(mean(all_add_same_brand),query_quantile_bucket,start=-1)
    all_order_same_brand_avg_in_query_quantile_offset = segment(mean(all_order_same_brand),query_quantile_bucket,start=-1)
    all_like_same_brand_avg_in_query_quantile_offset = segment(mean(all_like_same_brand),query_quantile_bucket,start=-1)
    all_collectb_same_brand_avg_in_query_quantile_offset = segment(mean(all_collectb_same_brand),query_quantile_bucket,start=-1)
    all_switch_same_brand_avg_in_query_quantile_offset = segment(mean(all_switch_same_brand),query_quantile_bucket,start=-1)
    all_clickc_same_brand_avg_in_query_quantile_offset = segment(mean(all_clickc_same_brand),query_quantile_bucket,start=-1)
    all_clickqa_same_brand_avg_in_query_quantile_offset = segment(mean(all_clickqa_same_brand),query_quantile_bucket,start=-1)
    all_clickcs_same_brand_avg_in_query_quantile_offset = segment(mean(all_clickcs_same_brand),query_quantile_bucket,start=-1)
    all_clickl_same_brand_avg_in_query_quantile_offset = segment(mean(all_clickl_same_brand),query_quantile_bucket,start=-1)
    all_clickp_same_brand_avg_in_query_quantile_offset = segment(mean(all_clickp_same_brand),query_quantile_bucket,start=-1)
    all_clickn_same_brand_avg_in_query_quantile_offset = segment(mean(all_clickn_same_brand),query_quantile_bucket,start=-1)
    all_find_same_brand_avg_in_query_quantile_offset = segment(mean(all_find_same_brand),query_quantile_bucket,start=-1)
    all_adclick_same_brand_avg_in_query_quantile_offset = segment(mean(all_adclick_same_brand),query_quantile_bucket,start=-1)
    all_clickbrand_same_brand_avg_in_query_quantile_offset = segment(mean(all_clickbrand_same_brand),query_quantile_bucket,start=-1)
    all_out_same_brand_avg_in_query_quantile_offset = segment(mean(all_out_same_brand),query_quantile_bucket,start=-1)
    #
    price_level_cnt_bucket = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20]
    ## 将hard search之后的子序列中每个元素，过query下10-25-50-75-90分位，得位次序列
    all_click_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_click_same_cat2)
    all_add_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_add_same_cat2)
    all_order_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_order_same_cat2)
    all_like_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_like_same_cat2)
    all_collectb_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_collectb_same_cat2)
    all_switch_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_switch_same_cat2)
    all_clickc_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickc_same_cat2)
    all_clickqa_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickqa_same_cat2)
    all_clickcs_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickcs_same_cat2)
    all_clickl_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickl_same_cat2)
    all_clickp_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickp_same_cat2)
    all_clickn_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickn_same_cat2)
    all_find_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_find_same_cat2)
    all_adclick_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_adclick_same_cat2)
    all_clickbrand_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickbrand_same_cat2)
    all_out_same_cat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_out_same_cat2)
    ## 用户价格段次数list
    all_click_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_click_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_add_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_add_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_order_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_order_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_like_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_like_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_collectb_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_collectb_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_switch_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_switch_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickc_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickc_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickqa_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickqa_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickcs_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickcs_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickl_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickl_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickp_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickp_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickn_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickn_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_find_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_find_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_adclick_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_adclick_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickbrand_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickbrand_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_out_same_cat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_out_same_cat2_in_query_quantile_bucket_list,query_quantile_bucket)
    ## 将hard search之后的子序列中每个元素，过query下10-25-50-75-90分位，得位次序列
    all_click_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_click_same_cat3)
    all_add_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_add_same_cat3)
    all_order_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_order_same_cat3)
    all_like_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_like_same_cat3)
    all_collectb_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_collectb_same_cat3)
    all_switch_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_switch_same_cat3)
    all_clickc_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickc_same_cat3)
    all_clickqa_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickqa_same_cat3)
    all_clickcs_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickcs_same_cat3)
    all_clickl_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickl_same_cat3)
    all_clickp_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickp_same_cat3)
    all_clickn_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickn_same_cat3)
    all_find_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_find_same_cat3)
    all_adclick_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_adclick_same_cat3)
    all_clickbrand_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickbrand_same_cat3)
    all_out_same_cat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_out_same_cat3)
    ## 用户价格段次数list
    all_click_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_click_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_add_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_add_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_order_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_order_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_like_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_like_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_collectb_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_collectb_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_switch_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_switch_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickc_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickc_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickqa_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickqa_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickcs_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickcs_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickl_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickl_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickp_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickp_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickn_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickn_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_find_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_find_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_adclick_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_adclick_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickbrand_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickbrand_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_out_same_cat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_out_same_cat3_in_query_quantile_bucket_list,query_quantile_bucket)
    ## 将hard search之后的子序列中每个元素，过query下10-25-50-75-90分位，得位次序列
    all_click_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_click_same_qfcat3)
    all_add_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_add_same_qfcat3)
    all_order_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_order_same_qfcat3)
    all_like_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_like_same_qfcat3)
    all_collectb_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_collectb_same_qfcat3)
    all_switch_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_switch_same_qfcat3)
    all_clickc_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickc_same_qfcat3)
    all_clickqa_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickqa_same_qfcat3)
    all_clickcs_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickcs_same_qfcat3)
    all_clickl_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickl_same_qfcat3)
    all_clickp_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickp_same_qfcat3)
    all_clickn_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickn_same_qfcat3)
    all_find_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_find_same_qfcat3)
    all_adclick_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_adclick_same_qfcat3)
    all_clickbrand_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickbrand_same_qfcat3)
    all_out_same_qfcat3_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_out_same_qfcat3)
    ## 用户价格段次数list
    all_click_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_click_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_add_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_add_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_order_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_order_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_like_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_like_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_collectb_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_collectb_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_switch_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_switch_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickc_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickc_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickqa_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickqa_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickcs_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickcs_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickl_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickl_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickp_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickp_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickn_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickn_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_find_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_find_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_adclick_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_adclick_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickbrand_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickbrand_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    all_out_same_qfcat3_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_out_same_qfcat3_in_query_quantile_bucket_list,query_quantile_bucket)
    ## 将hard search之后的子序列中每个元素，过query下10-25-50-75-90分位，得位次序列
    all_click_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_click_same_qfcat2)
    all_add_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_add_same_qfcat2)
    all_order_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_order_same_qfcat2)
    all_like_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_like_same_qfcat2)
    all_collectb_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_collectb_same_qfcat2)
    all_switch_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_switch_same_qfcat2)
    all_clickc_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickc_same_qfcat2)
    all_clickqa_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickqa_same_qfcat2)
    all_clickcs_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickcs_same_qfcat2)
    all_clickl_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickl_same_qfcat2)
    all_clickp_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickp_same_qfcat2)
    all_clickn_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickn_same_qfcat2)
    all_find_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_find_same_qfcat2)
    all_adclick_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_adclick_same_qfcat2)
    all_clickbrand_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickbrand_same_qfcat2)
    all_out_same_qfcat2_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_out_same_qfcat2)
    ## 用户价格段次数list
    all_click_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_click_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_add_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_add_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_order_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_order_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_like_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_like_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_collectb_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_collectb_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_switch_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_switch_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickc_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickc_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickqa_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickqa_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickcs_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickcs_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickl_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickl_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickp_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickp_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickn_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickn_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_find_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_find_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_adclick_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_adclick_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickbrand_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickbrand_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    all_out_same_qfcat2_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_out_same_qfcat2_in_query_quantile_bucket_list,query_quantile_bucket)
    ## 将hard search之后的子序列中每个元素，过query下10-25-50-75-90分位，得位次序列
    all_click_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_click_same_qfbrand)
    all_add_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_add_same_qfbrand)
    all_order_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_order_same_qfbrand)
    all_like_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_like_same_qfbrand)
    all_collectb_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_collectb_same_qfbrand)
    all_switch_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_switch_same_qfbrand)
    all_clickc_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickc_same_qfbrand)
    all_clickqa_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickqa_same_qfbrand)
    all_clickcs_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickcs_same_qfbrand)
    all_clickl_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickl_same_qfbrand)
    all_clickp_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickp_same_qfbrand)
    all_clickn_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickn_same_qfbrand)
    all_find_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_find_same_qfbrand)
    all_adclick_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_adclick_same_qfbrand)
    all_clickbrand_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickbrand_same_qfbrand)
    all_out_same_qfbrand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_out_same_qfbrand)
    ## 用户价格段次数list
    all_click_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_click_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_add_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_add_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_order_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_order_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_like_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_like_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_collectb_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_collectb_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_switch_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_switch_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickc_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickc_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickqa_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickqa_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickcs_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickcs_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickl_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickl_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickp_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickp_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickn_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickn_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_find_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_find_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_adclick_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_adclick_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickbrand_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickbrand_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_out_same_qfbrand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_out_same_qfbrand_in_query_quantile_bucket_list,query_quantile_bucket)
    ## 将hard search之后的子序列中每个元素，过query下10-25-50-75-90分位，得位次序列
    all_click_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_click_same_brand)
    all_add_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_add_same_brand)
    all_order_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_order_same_brand)
    all_like_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_like_same_brand)
    all_collectb_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_collectb_same_brand)
    all_switch_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_switch_same_brand)
    all_clickc_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickc_same_brand)
    all_clickqa_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickqa_same_brand)
    all_clickcs_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickcs_same_brand)
    all_clickl_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickl_same_brand)
    all_clickp_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickp_same_brand)
    all_clickn_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickn_same_brand)
    all_find_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_find_same_brand)
    all_adclick_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_adclick_same_brand)
    all_clickbrand_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_clickbrand_same_brand)
    all_out_same_brand_in_query_quantile_bucket_list = get_price_level_list(query_quantile_bucket,all_out_same_brand)
    ## 用户价格段次数list
    all_click_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_click_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_add_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_add_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_order_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_order_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_like_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_like_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_collectb_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_collectb_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_switch_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_switch_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickc_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickc_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickqa_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickqa_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickcs_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickcs_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickl_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickl_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickp_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickp_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickn_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickn_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_find_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_find_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_adclick_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_adclick_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_clickbrand_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_clickbrand_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)
    all_out_same_brand_in_query_quantile_bucket_list_cnt_list = get_long_price_level_cnt(all_out_same_brand_in_query_quantile_bucket_list,query_quantile_bucket)


    user_price_fe = {
        "up0617_sparse_all_click_same_cat2_max_offset": sparse(all_click_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_add_same_cat2_max_offset": sparse(all_add_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_order_same_cat2_max_offset": sparse(all_order_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_like_same_cat2_max_offset": sparse(all_like_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_collectb_same_cat2_max_offset": sparse(all_collectb_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_switch_same_cat2_max_offset": sparse(all_switch_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_clickc_same_cat2_max_offset": sparse(all_clickc_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_cat2_max_offset": sparse(all_clickqa_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_cat2_max_offset": sparse(all_clickcs_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_clickl_same_cat2_max_offset": sparse(all_clickl_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_clickp_same_cat2_max_offset": sparse(all_clickp_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_clickn_same_cat2_max_offset": sparse(all_clickn_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_find_same_cat2_max_offset": sparse(all_find_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_adclick_same_cat2_max_offset": sparse(all_adclick_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_cat2_max_offset": sparse(all_clickbrand_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_out_same_cat2_max_offset": sparse(all_out_same_cat2_max_offset, col_id=700),
        "up0617_sparse_all_click_same_cat3_max_offset": sparse(all_click_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_add_same_cat3_max_offset": sparse(all_add_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_order_same_cat3_max_offset": sparse(all_order_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_like_same_cat3_max_offset": sparse(all_like_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_collectb_same_cat3_max_offset": sparse(all_collectb_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_switch_same_cat3_max_offset": sparse(all_switch_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_clickc_same_cat3_max_offset": sparse(all_clickc_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_cat3_max_offset": sparse(all_clickqa_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_cat3_max_offset": sparse(all_clickcs_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_clickl_same_cat3_max_offset": sparse(all_clickl_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_clickp_same_cat3_max_offset": sparse(all_clickp_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_clickn_same_cat3_max_offset": sparse(all_clickn_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_find_same_cat3_max_offset": sparse(all_find_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_adclick_same_cat3_max_offset": sparse(all_adclick_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_cat3_max_offset": sparse(all_clickbrand_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_out_same_cat3_max_offset": sparse(all_out_same_cat3_max_offset, col_id=700),
        "up0617_sparse_all_click_same_qfcat3_max_offset": sparse(all_click_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_add_same_qfcat3_max_offset": sparse(all_add_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_order_same_qfcat3_max_offset": sparse(all_order_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_like_same_qfcat3_max_offset": sparse(all_like_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfcat3_max_offset": sparse(all_collectb_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfcat3_max_offset": sparse(all_switch_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfcat3_max_offset": sparse(all_clickc_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfcat3_max_offset": sparse(all_clickqa_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfcat3_max_offset": sparse(all_clickcs_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfcat3_max_offset": sparse(all_clickl_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfcat3_max_offset": sparse(all_clickp_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfcat3_max_offset": sparse(all_clickn_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_find_same_qfcat3_max_offset": sparse(all_find_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfcat3_max_offset": sparse(all_adclick_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfcat3_max_offset": sparse(all_clickbrand_same_qfcat3_max_offset,col_id=700),
        "up0617_sparse_all_out_same_qfcat3_max_offset": sparse(all_out_same_qfcat3_max_offset, col_id=700),
        "up0617_sparse_all_click_same_qfcat2_max_offset" : sparse(all_click_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_add_same_qfcat2_max_offset" : sparse(all_add_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_order_same_qfcat2_max_offset" : sparse(all_order_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_like_same_qfcat2_max_offset" : sparse(all_like_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_collectb_same_qfcat2_max_offset" : sparse(all_collectb_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_switch_same_qfcat2_max_offset" : sparse(all_switch_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_clickc_same_qfcat2_max_offset" : sparse(all_clickc_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_clickqa_same_qfcat2_max_offset" : sparse(all_clickqa_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_clickcs_same_qfcat2_max_offset" : sparse(all_clickcs_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_clickl_same_qfcat2_max_offset" : sparse(all_clickl_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_clickp_same_qfcat2_max_offset" : sparse(all_clickp_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_clickn_same_qfcat2_max_offset" : sparse(all_clickn_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_find_same_qfcat2_max_offset" : sparse(all_find_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_adclick_same_qfcat2_max_offset" : sparse(all_adclick_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_clickbrand_same_qfcat2_max_offset" : sparse(all_clickbrand_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_out_same_qfcat2_max_offset" : sparse(all_out_same_qfcat2_max_offset,col_id=700),
        "up0617_sparse_all_click_same_qfbrand_max_offset": sparse(all_click_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_add_same_qfbrand_max_offset": sparse(all_add_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_order_same_qfbrand_max_offset": sparse(all_order_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_like_same_qfbrand_max_offset": sparse(all_like_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfbrand_max_offset": sparse(all_collectb_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfbrand_max_offset": sparse(all_switch_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfbrand_max_offset": sparse(all_clickc_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfbrand_max_offset": sparse(all_clickqa_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfbrand_max_offset": sparse(all_clickcs_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfbrand_max_offset": sparse(all_clickl_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfbrand_max_offset": sparse(all_clickp_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfbrand_max_offset": sparse(all_clickn_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_find_same_qfbrand_max_offset": sparse(all_find_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfbrand_max_offset": sparse(all_adclick_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfbrand_max_offset": sparse(all_clickbrand_same_qfbrand_max_offset,col_id=700),
        "up0617_sparse_all_out_same_qfbrand_max_offset": sparse(all_out_same_qfbrand_max_offset, col_id=700),
        "up0617_sparse_all_click_same_brand_max_offset": sparse(all_click_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_add_same_brand_max_offset": sparse(all_add_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_order_same_brand_max_offset": sparse(all_order_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_like_same_brand_max_offset": sparse(all_like_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_collectb_same_brand_max_offset": sparse(all_collectb_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_switch_same_brand_max_offset": sparse(all_switch_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_clickc_same_brand_max_offset": sparse(all_clickc_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_brand_max_offset": sparse(all_clickqa_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_brand_max_offset": sparse(all_clickcs_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_clickl_same_brand_max_offset": sparse(all_clickl_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_clickp_same_brand_max_offset": sparse(all_clickp_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_clickn_same_brand_max_offset": sparse(all_clickn_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_find_same_brand_max_offset": sparse(all_find_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_adclick_same_brand_max_offset": sparse(all_adclick_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_brand_max_offset": sparse(all_clickbrand_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_out_same_brand_max_offset": sparse(all_out_same_brand_max_offset, col_id=700),
        "up0617_sparse_all_click_same_cat2_min_offset": sparse(all_click_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_add_same_cat2_min_offset": sparse(all_add_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_order_same_cat2_min_offset": sparse(all_order_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_like_same_cat2_min_offset": sparse(all_like_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_collectb_same_cat2_min_offset": sparse(all_collectb_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_switch_same_cat2_min_offset": sparse(all_switch_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_clickc_same_cat2_min_offset": sparse(all_clickc_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_cat2_min_offset": sparse(all_clickqa_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_cat2_min_offset": sparse(all_clickcs_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_clickl_same_cat2_min_offset": sparse(all_clickl_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_clickp_same_cat2_min_offset": sparse(all_clickp_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_clickn_same_cat2_min_offset": sparse(all_clickn_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_find_same_cat2_min_offset": sparse(all_find_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_adclick_same_cat2_min_offset": sparse(all_adclick_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_cat2_min_offset": sparse(all_clickbrand_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_out_same_cat2_min_offset": sparse(all_out_same_cat2_min_offset, col_id=700),
        "up0617_sparse_all_click_same_cat3_min_offset": sparse(all_click_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_add_same_cat3_min_offset": sparse(all_add_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_order_same_cat3_min_offset": sparse(all_order_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_like_same_cat3_min_offset": sparse(all_like_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_collectb_same_cat3_min_offset": sparse(all_collectb_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_switch_same_cat3_min_offset": sparse(all_switch_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_clickc_same_cat3_min_offset": sparse(all_clickc_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_cat3_min_offset": sparse(all_clickqa_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_cat3_min_offset": sparse(all_clickcs_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_clickl_same_cat3_min_offset": sparse(all_clickl_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_clickp_same_cat3_min_offset": sparse(all_clickp_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_clickn_same_cat3_min_offset": sparse(all_clickn_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_find_same_cat3_min_offset": sparse(all_find_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_adclick_same_cat3_min_offset": sparse(all_adclick_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_cat3_min_offset": sparse(all_clickbrand_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_out_same_cat3_min_offset": sparse(all_out_same_cat3_min_offset, col_id=700),
        "up0617_sparse_all_click_same_qfcat3_min_offset": sparse(all_click_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_add_same_qfcat3_min_offset": sparse(all_add_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_order_same_qfcat3_min_offset": sparse(all_order_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_like_same_qfcat3_min_offset": sparse(all_like_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfcat3_min_offset": sparse(all_collectb_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfcat3_min_offset": sparse(all_switch_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfcat3_min_offset": sparse(all_clickc_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfcat3_min_offset": sparse(all_clickqa_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfcat3_min_offset": sparse(all_clickcs_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfcat3_min_offset": sparse(all_clickl_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfcat3_min_offset": sparse(all_clickp_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfcat3_min_offset": sparse(all_clickn_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_find_same_qfcat3_min_offset": sparse(all_find_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfcat3_min_offset": sparse(all_adclick_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfcat3_min_offset": sparse(all_clickbrand_same_qfcat3_min_offset,col_id=700),
        "up0617_sparse_all_out_same_qfcat3_min_offset": sparse(all_out_same_qfcat3_min_offset, col_id=700),
        "up0617_sparse_all_click_same_qfcat2_min_offset": sparse(all_click_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_add_same_qfcat2_min_offset": sparse(all_add_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_order_same_qfcat2_min_offset": sparse(all_order_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_like_same_qfcat2_min_offset": sparse(all_like_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfcat2_min_offset": sparse(all_collectb_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfcat2_min_offset": sparse(all_switch_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfcat2_min_offset": sparse(all_clickc_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfcat2_min_offset": sparse(all_clickqa_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfcat2_min_offset": sparse(all_clickcs_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfcat2_min_offset": sparse(all_clickl_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfcat2_min_offset": sparse(all_clickp_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfcat2_min_offset": sparse(all_clickn_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_find_same_qfcat2_min_offset": sparse(all_find_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfcat2_min_offset": sparse(all_adclick_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfcat2_min_offset": sparse(all_clickbrand_same_qfcat2_min_offset,col_id=700),
        "up0617_sparse_all_out_same_qfcat2_min_offset": sparse(all_out_same_qfcat2_min_offset, col_id=700),
        "up0617_sparse_all_click_same_qfbrand_min_offset": sparse(all_click_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_add_same_qfbrand_min_offset": sparse(all_add_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_order_same_qfbrand_min_offset": sparse(all_order_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_like_same_qfbrand_min_offset": sparse(all_like_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfbrand_min_offset": sparse(all_collectb_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfbrand_min_offset": sparse(all_switch_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfbrand_min_offset": sparse(all_clickc_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfbrand_min_offset": sparse(all_clickqa_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfbrand_min_offset": sparse(all_clickcs_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfbrand_min_offset": sparse(all_clickl_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfbrand_min_offset": sparse(all_clickp_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfbrand_min_offset": sparse(all_clickn_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_find_same_qfbrand_min_offset": sparse(all_find_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfbrand_min_offset": sparse(all_adclick_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfbrand_min_offset": sparse(all_clickbrand_same_qfbrand_min_offset,col_id=700),
        "up0617_sparse_all_out_same_qfbrand_min_offset": sparse(all_out_same_qfbrand_min_offset, col_id=700),
        "up0617_sparse_all_click_same_brand_min_offset": sparse(all_click_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_add_same_brand_min_offset": sparse(all_add_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_order_same_brand_min_offset": sparse(all_order_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_like_same_brand_min_offset": sparse(all_like_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_collectb_same_brand_min_offset": sparse(all_collectb_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_switch_same_brand_min_offset": sparse(all_switch_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_clickc_same_brand_min_offset": sparse(all_clickc_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_brand_min_offset": sparse(all_clickqa_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_brand_min_offset": sparse(all_clickcs_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_clickl_same_brand_min_offset": sparse(all_clickl_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_clickp_same_brand_min_offset": sparse(all_clickp_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_clickn_same_brand_min_offset": sparse(all_clickn_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_find_same_brand_min_offset": sparse(all_find_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_adclick_same_brand_min_offset": sparse(all_adclick_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_brand_min_offset": sparse(all_clickbrand_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_out_same_brand_min_offset": sparse(all_out_same_brand_min_offset, col_id=700),
        "up0617_sparse_all_click_same_cat2_avg_offset": sparse(all_click_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_add_same_cat2_avg_offset": sparse(all_add_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_order_same_cat2_avg_offset": sparse(all_order_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_like_same_cat2_avg_offset": sparse(all_like_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_collectb_same_cat2_avg_offset": sparse(all_collectb_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_switch_same_cat2_avg_offset": sparse(all_switch_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickc_same_cat2_avg_offset": sparse(all_clickc_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_cat2_avg_offset": sparse(all_clickqa_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_cat2_avg_offset": sparse(all_clickcs_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickl_same_cat2_avg_offset": sparse(all_clickl_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickp_same_cat2_avg_offset": sparse(all_clickp_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickn_same_cat2_avg_offset": sparse(all_clickn_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_find_same_cat2_avg_offset": sparse(all_find_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_adclick_same_cat2_avg_offset": sparse(all_adclick_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_cat2_avg_offset": sparse(all_clickbrand_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_out_same_cat2_avg_offset": sparse(all_out_same_cat2_avg_offset, col_id=700),
        "up0617_sparse_all_click_same_cat3_avg_offset": sparse(all_click_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_add_same_cat3_avg_offset": sparse(all_add_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_order_same_cat3_avg_offset": sparse(all_order_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_like_same_cat3_avg_offset": sparse(all_like_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_collectb_same_cat3_avg_offset": sparse(all_collectb_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_switch_same_cat3_avg_offset": sparse(all_switch_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickc_same_cat3_avg_offset": sparse(all_clickc_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_cat3_avg_offset": sparse(all_clickqa_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_cat3_avg_offset": sparse(all_clickcs_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickl_same_cat3_avg_offset": sparse(all_clickl_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickp_same_cat3_avg_offset": sparse(all_clickp_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickn_same_cat3_avg_offset": sparse(all_clickn_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_find_same_cat3_avg_offset": sparse(all_find_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_adclick_same_cat3_avg_offset": sparse(all_adclick_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_cat3_avg_offset": sparse(all_clickbrand_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_out_same_cat3_avg_offset": sparse(all_out_same_cat3_avg_offset, col_id=700),
        "up0617_sparse_all_click_same_qfcat3_avg_offset": sparse(all_click_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_add_same_qfcat3_avg_offset": sparse(all_add_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_order_same_qfcat3_avg_offset": sparse(all_order_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_like_same_qfcat3_avg_offset": sparse(all_like_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfcat3_avg_offset": sparse(all_collectb_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfcat3_avg_offset": sparse(all_switch_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfcat3_avg_offset": sparse(all_clickc_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfcat3_avg_offset": sparse(all_clickqa_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfcat3_avg_offset": sparse(all_clickcs_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfcat3_avg_offset": sparse(all_clickl_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfcat3_avg_offset": sparse(all_clickp_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfcat3_avg_offset": sparse(all_clickn_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_find_same_qfcat3_avg_offset": sparse(all_find_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfcat3_avg_offset": sparse(all_adclick_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfcat3_avg_offset": sparse(all_clickbrand_same_qfcat3_avg_offset,col_id=700),
        "up0617_sparse_all_out_same_qfcat3_avg_offset": sparse(all_out_same_qfcat3_avg_offset, col_id=700),
        "up0617_sparse_all_click_same_qfcat2_avg_offset": sparse(all_click_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_add_same_qfcat2_avg_offset": sparse(all_add_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_order_same_qfcat2_avg_offset": sparse(all_order_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_like_same_qfcat2_avg_offset": sparse(all_like_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfcat2_avg_offset": sparse(all_collectb_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfcat2_avg_offset": sparse(all_switch_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfcat2_avg_offset": sparse(all_clickc_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfcat2_avg_offset": sparse(all_clickqa_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfcat2_avg_offset": sparse(all_clickcs_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfcat2_avg_offset": sparse(all_clickl_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfcat2_avg_offset": sparse(all_clickp_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfcat2_avg_offset": sparse(all_clickn_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_find_same_qfcat2_avg_offset": sparse(all_find_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfcat2_avg_offset": sparse(all_adclick_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfcat2_avg_offset": sparse(all_clickbrand_same_qfcat2_avg_offset,col_id=700),
        "up0617_sparse_all_out_same_qfcat2_avg_offset": sparse(all_out_same_qfcat2_avg_offset, col_id=700),
        "up0617_sparse_all_click_same_qfbrand_avg_offset": sparse(all_click_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_add_same_qfbrand_avg_offset": sparse(all_add_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_order_same_qfbrand_avg_offset": sparse(all_order_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_like_same_qfbrand_avg_offset": sparse(all_like_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_collectb_same_qfbrand_avg_offset": sparse(all_collectb_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_switch_same_qfbrand_avg_offset": sparse(all_switch_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_clickc_same_qfbrand_avg_offset": sparse(all_clickc_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_qfbrand_avg_offset": sparse(all_clickqa_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_qfbrand_avg_offset": sparse(all_clickcs_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_clickl_same_qfbrand_avg_offset": sparse(all_clickl_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_clickp_same_qfbrand_avg_offset": sparse(all_clickp_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_clickn_same_qfbrand_avg_offset": sparse(all_clickn_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_find_same_qfbrand_avg_offset": sparse(all_find_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_adclick_same_qfbrand_avg_offset": sparse(all_adclick_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_qfbrand_avg_offset": sparse(all_clickbrand_same_qfbrand_avg_offset,col_id=700),
        "up0617_sparse_all_out_same_qfbrand_avg_offset": sparse(all_out_same_qfbrand_avg_offset, col_id=700),
        "up0617_sparse_all_click_same_brand_avg_offset": sparse(all_click_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_add_same_brand_avg_offset": sparse(all_add_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_order_same_brand_avg_offset": sparse(all_order_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_like_same_brand_avg_offset": sparse(all_like_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_collectb_same_brand_avg_offset": sparse(all_collectb_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_switch_same_brand_avg_offset": sparse(all_switch_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_clickc_same_brand_avg_offset": sparse(all_clickc_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_clickqa_same_brand_avg_offset": sparse(all_clickqa_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_clickcs_same_brand_avg_offset": sparse(all_clickcs_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_clickl_same_brand_avg_offset": sparse(all_clickl_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_clickp_same_brand_avg_offset": sparse(all_clickp_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_clickn_same_brand_avg_offset": sparse(all_clickn_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_find_same_brand_avg_offset": sparse(all_find_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_adclick_same_brand_avg_offset": sparse(all_adclick_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_clickbrand_same_brand_avg_offset": sparse(all_clickbrand_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_out_same_brand_avg_offset": sparse(all_out_same_brand_avg_offset, col_id=700),
        "up0617_sparse_all_click_same_cat2_max_in_query_quantile_offset": sparse(all_click_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_cat2_max_in_query_quantile_offset": sparse(all_add_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_cat2_max_in_query_quantile_offset": sparse(all_order_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_cat2_max_in_query_quantile_offset": sparse(all_like_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_cat2_max_in_query_quantile_offset": sparse(all_collectb_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_cat2_max_in_query_quantile_offset": sparse(all_switch_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_cat2_max_in_query_quantile_offset": sparse(all_clickc_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_cat2_max_in_query_quantile_offset": sparse(all_clickqa_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_cat2_max_in_query_quantile_offset": sparse(all_clickcs_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_cat2_max_in_query_quantile_offset": sparse(all_clickl_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_cat2_max_in_query_quantile_offset": sparse(all_clickp_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_cat2_max_in_query_quantile_offset": sparse(all_clickn_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_cat2_max_in_query_quantile_offset": sparse(all_find_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_cat2_max_in_query_quantile_offset": sparse(all_adclick_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_cat2_max_in_query_quantile_offset": sparse(all_clickbrand_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_cat2_max_in_query_quantile_offset": sparse(all_out_same_cat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_cat3_max_in_query_quantile_offset": sparse(all_click_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_cat3_max_in_query_quantile_offset": sparse(all_add_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_cat3_max_in_query_quantile_offset": sparse(all_order_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_cat3_max_in_query_quantile_offset": sparse(all_like_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_cat3_max_in_query_quantile_offset": sparse(all_collectb_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_cat3_max_in_query_quantile_offset": sparse(all_switch_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_cat3_max_in_query_quantile_offset": sparse(all_clickc_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_cat3_max_in_query_quantile_offset": sparse(all_clickqa_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_cat3_max_in_query_quantile_offset": sparse(all_clickcs_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_cat3_max_in_query_quantile_offset": sparse(all_clickl_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_cat3_max_in_query_quantile_offset": sparse(all_clickp_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_cat3_max_in_query_quantile_offset": sparse(all_clickn_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_cat3_max_in_query_quantile_offset": sparse(all_find_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_cat3_max_in_query_quantile_offset": sparse(all_adclick_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_cat3_max_in_query_quantile_offset": sparse(all_clickbrand_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_cat3_max_in_query_quantile_offset": sparse(all_out_same_cat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfcat3_max_in_query_quantile_offset": sparse(all_click_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfcat3_max_in_query_quantile_offset": sparse(all_add_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfcat3_max_in_query_quantile_offset": sparse(all_order_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfcat3_max_in_query_quantile_offset": sparse(all_like_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfcat3_max_in_query_quantile_offset": sparse(all_collectb_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfcat3_max_in_query_quantile_offset": sparse(all_switch_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfcat3_max_in_query_quantile_offset": sparse(all_clickc_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfcat3_max_in_query_quantile_offset": sparse(all_clickqa_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfcat3_max_in_query_quantile_offset": sparse(all_clickcs_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfcat3_max_in_query_quantile_offset": sparse(all_clickl_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfcat3_max_in_query_quantile_offset": sparse(all_clickp_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfcat3_max_in_query_quantile_offset": sparse(all_clickn_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfcat3_max_in_query_quantile_offset": sparse(all_find_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfcat3_max_in_query_quantile_offset": sparse(all_adclick_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfcat3_max_in_query_quantile_offset": sparse(all_clickbrand_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfcat3_max_in_query_quantile_offset": sparse(all_out_same_qfcat3_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfcat2_max_in_query_quantile_offset": sparse(all_click_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfcat2_max_in_query_quantile_offset": sparse(all_add_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfcat2_max_in_query_quantile_offset": sparse(all_order_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfcat2_max_in_query_quantile_offset": sparse(all_like_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfcat2_max_in_query_quantile_offset": sparse(all_collectb_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfcat2_max_in_query_quantile_offset": sparse(all_switch_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfcat2_max_in_query_quantile_offset": sparse(all_clickc_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfcat2_max_in_query_quantile_offset": sparse(all_clickqa_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfcat2_max_in_query_quantile_offset": sparse(all_clickcs_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfcat2_max_in_query_quantile_offset": sparse(all_clickl_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfcat2_max_in_query_quantile_offset": sparse(all_clickp_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfcat2_max_in_query_quantile_offset": sparse(all_clickn_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfcat2_max_in_query_quantile_offset": sparse(all_find_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfcat2_max_in_query_quantile_offset": sparse(all_adclick_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfcat2_max_in_query_quantile_offset": sparse(all_clickbrand_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfcat2_max_in_query_quantile_offset": sparse(all_out_same_qfcat2_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfbrand_max_in_query_quantile_offset": sparse(all_click_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfbrand_max_in_query_quantile_offset": sparse(all_add_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfbrand_max_in_query_quantile_offset": sparse(all_order_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfbrand_max_in_query_quantile_offset": sparse(all_like_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfbrand_max_in_query_quantile_offset": sparse(all_collectb_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfbrand_max_in_query_quantile_offset": sparse(all_switch_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfbrand_max_in_query_quantile_offset": sparse(all_clickc_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfbrand_max_in_query_quantile_offset": sparse(all_clickqa_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfbrand_max_in_query_quantile_offset": sparse(all_clickcs_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfbrand_max_in_query_quantile_offset": sparse(all_clickl_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfbrand_max_in_query_quantile_offset": sparse(all_clickp_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfbrand_max_in_query_quantile_offset": sparse(all_clickn_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfbrand_max_in_query_quantile_offset": sparse(all_find_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfbrand_max_in_query_quantile_offset": sparse(all_adclick_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfbrand_max_in_query_quantile_offset": sparse(all_clickbrand_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfbrand_max_in_query_quantile_offset": sparse(all_out_same_qfbrand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_brand_max_in_query_quantile_offset": sparse(all_click_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_brand_max_in_query_quantile_offset": sparse(all_add_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_brand_max_in_query_quantile_offset": sparse(all_order_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_brand_max_in_query_quantile_offset": sparse(all_like_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_brand_max_in_query_quantile_offset": sparse(all_collectb_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_brand_max_in_query_quantile_offset": sparse(all_switch_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_brand_max_in_query_quantile_offset": sparse(all_clickc_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_brand_max_in_query_quantile_offset": sparse(all_clickqa_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_brand_max_in_query_quantile_offset": sparse(all_clickcs_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_brand_max_in_query_quantile_offset": sparse(all_clickl_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_brand_max_in_query_quantile_offset": sparse(all_clickp_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_brand_max_in_query_quantile_offset": sparse(all_clickn_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_brand_max_in_query_quantile_offset": sparse(all_find_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_brand_max_in_query_quantile_offset": sparse(all_adclick_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_brand_max_in_query_quantile_offset": sparse(all_clickbrand_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_brand_max_in_query_quantile_offset": sparse(all_out_same_brand_max_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_cat2_min_in_query_quantile_offset": sparse(all_click_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_cat2_min_in_query_quantile_offset": sparse(all_add_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_cat2_min_in_query_quantile_offset": sparse(all_order_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_cat2_min_in_query_quantile_offset": sparse(all_like_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_cat2_min_in_query_quantile_offset": sparse(all_collectb_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_cat2_min_in_query_quantile_offset": sparse(all_switch_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_cat2_min_in_query_quantile_offset": sparse(all_clickc_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_cat2_min_in_query_quantile_offset": sparse(all_clickqa_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_cat2_min_in_query_quantile_offset": sparse(all_clickcs_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_cat2_min_in_query_quantile_offset": sparse(all_clickl_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_cat2_min_in_query_quantile_offset": sparse(all_clickp_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_cat2_min_in_query_quantile_offset": sparse(all_clickn_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_cat2_min_in_query_quantile_offset": sparse(all_find_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_cat2_min_in_query_quantile_offset": sparse(all_adclick_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_cat2_min_in_query_quantile_offset": sparse(all_clickbrand_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_cat2_min_in_query_quantile_offset": sparse(all_out_same_cat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_cat3_min_in_query_quantile_offset": sparse(all_click_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_cat3_min_in_query_quantile_offset": sparse(all_add_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_cat3_min_in_query_quantile_offset": sparse(all_order_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_cat3_min_in_query_quantile_offset": sparse(all_like_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_cat3_min_in_query_quantile_offset": sparse(all_collectb_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_cat3_min_in_query_quantile_offset": sparse(all_switch_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_cat3_min_in_query_quantile_offset": sparse(all_clickc_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_cat3_min_in_query_quantile_offset": sparse(all_clickqa_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_cat3_min_in_query_quantile_offset": sparse(all_clickcs_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_cat3_min_in_query_quantile_offset": sparse(all_clickl_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_cat3_min_in_query_quantile_offset": sparse(all_clickp_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_cat3_min_in_query_quantile_offset": sparse(all_clickn_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_cat3_min_in_query_quantile_offset": sparse(all_find_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_cat3_min_in_query_quantile_offset": sparse(all_adclick_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_cat3_min_in_query_quantile_offset": sparse(all_clickbrand_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_cat3_min_in_query_quantile_offset": sparse(all_out_same_cat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfcat3_min_in_query_quantile_offset": sparse(all_click_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfcat3_min_in_query_quantile_offset": sparse(all_add_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfcat3_min_in_query_quantile_offset": sparse(all_order_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfcat3_min_in_query_quantile_offset": sparse(all_like_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfcat3_min_in_query_quantile_offset": sparse(all_collectb_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfcat3_min_in_query_quantile_offset": sparse(all_switch_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfcat3_min_in_query_quantile_offset": sparse(all_clickc_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfcat3_min_in_query_quantile_offset": sparse(all_clickqa_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfcat3_min_in_query_quantile_offset": sparse(all_clickcs_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfcat3_min_in_query_quantile_offset": sparse(all_clickl_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfcat3_min_in_query_quantile_offset": sparse(all_clickp_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfcat3_min_in_query_quantile_offset": sparse(all_clickn_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfcat3_min_in_query_quantile_offset": sparse(all_find_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfcat3_min_in_query_quantile_offset": sparse(all_adclick_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfcat3_min_in_query_quantile_offset": sparse(all_clickbrand_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfcat3_min_in_query_quantile_offset": sparse(all_out_same_qfcat3_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfcat2_min_in_query_quantile_offset": sparse(all_click_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfcat2_min_in_query_quantile_offset": sparse(all_add_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfcat2_min_in_query_quantile_offset": sparse(all_order_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfcat2_min_in_query_quantile_offset": sparse(all_like_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfcat2_min_in_query_quantile_offset": sparse(all_collectb_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfcat2_min_in_query_quantile_offset": sparse(all_switch_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfcat2_min_in_query_quantile_offset": sparse(all_clickc_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfcat2_min_in_query_quantile_offset": sparse(all_clickqa_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfcat2_min_in_query_quantile_offset": sparse(all_clickcs_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfcat2_min_in_query_quantile_offset": sparse(all_clickl_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfcat2_min_in_query_quantile_offset": sparse(all_clickp_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfcat2_min_in_query_quantile_offset": sparse(all_clickn_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfcat2_min_in_query_quantile_offset": sparse(all_find_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfcat2_min_in_query_quantile_offset": sparse(all_adclick_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfcat2_min_in_query_quantile_offset": sparse(all_clickbrand_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfcat2_min_in_query_quantile_offset": sparse(all_out_same_qfcat2_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfbrand_min_in_query_quantile_offset": sparse(all_click_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfbrand_min_in_query_quantile_offset": sparse(all_add_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfbrand_min_in_query_quantile_offset": sparse(all_order_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfbrand_min_in_query_quantile_offset": sparse(all_like_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfbrand_min_in_query_quantile_offset": sparse(all_collectb_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfbrand_min_in_query_quantile_offset": sparse(all_switch_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfbrand_min_in_query_quantile_offset": sparse(all_clickc_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfbrand_min_in_query_quantile_offset": sparse(all_clickqa_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfbrand_min_in_query_quantile_offset": sparse(all_clickcs_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfbrand_min_in_query_quantile_offset": sparse(all_clickl_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfbrand_min_in_query_quantile_offset": sparse(all_clickp_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfbrand_min_in_query_quantile_offset": sparse(all_clickn_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfbrand_min_in_query_quantile_offset": sparse(all_find_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfbrand_min_in_query_quantile_offset": sparse(all_adclick_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfbrand_min_in_query_quantile_offset": sparse(all_clickbrand_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfbrand_min_in_query_quantile_offset": sparse(all_out_same_qfbrand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_brand_min_in_query_quantile_offset": sparse(all_click_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_brand_min_in_query_quantile_offset": sparse(all_add_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_brand_min_in_query_quantile_offset": sparse(all_order_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_brand_min_in_query_quantile_offset": sparse(all_like_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_brand_min_in_query_quantile_offset": sparse(all_collectb_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_brand_min_in_query_quantile_offset": sparse(all_switch_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_brand_min_in_query_quantile_offset": sparse(all_clickc_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_brand_min_in_query_quantile_offset": sparse(all_clickqa_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_brand_min_in_query_quantile_offset": sparse(all_clickcs_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_brand_min_in_query_quantile_offset": sparse(all_clickl_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_brand_min_in_query_quantile_offset": sparse(all_clickp_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_brand_min_in_query_quantile_offset": sparse(all_clickn_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_brand_min_in_query_quantile_offset": sparse(all_find_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_brand_min_in_query_quantile_offset": sparse(all_adclick_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_brand_min_in_query_quantile_offset": sparse(all_clickbrand_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_brand_min_in_query_quantile_offset": sparse(all_out_same_brand_min_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_cat2_avg_in_query_quantile_offset": sparse(all_click_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_cat2_avg_in_query_quantile_offset": sparse(all_add_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_cat2_avg_in_query_quantile_offset": sparse(all_order_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_cat2_avg_in_query_quantile_offset": sparse(all_like_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_cat2_avg_in_query_quantile_offset": sparse(all_collectb_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_cat2_avg_in_query_quantile_offset": sparse(all_switch_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_cat2_avg_in_query_quantile_offset": sparse(all_clickc_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_cat2_avg_in_query_quantile_offset": sparse(all_clickqa_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_cat2_avg_in_query_quantile_offset": sparse(all_clickcs_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_cat2_avg_in_query_quantile_offset": sparse(all_clickl_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_cat2_avg_in_query_quantile_offset": sparse(all_clickp_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_cat2_avg_in_query_quantile_offset": sparse(all_clickn_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_cat2_avg_in_query_quantile_offset": sparse(all_find_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_cat2_avg_in_query_quantile_offset": sparse(all_adclick_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_cat2_avg_in_query_quantile_offset": sparse(all_clickbrand_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_cat2_avg_in_query_quantile_offset": sparse(all_out_same_cat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_cat3_avg_in_query_quantile_offset": sparse(all_click_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_cat3_avg_in_query_quantile_offset": sparse(all_add_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_cat3_avg_in_query_quantile_offset": sparse(all_order_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_cat3_avg_in_query_quantile_offset": sparse(all_like_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_cat3_avg_in_query_quantile_offset": sparse(all_collectb_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_cat3_avg_in_query_quantile_offset": sparse(all_switch_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_cat3_avg_in_query_quantile_offset": sparse(all_clickc_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_cat3_avg_in_query_quantile_offset": sparse(all_clickqa_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_cat3_avg_in_query_quantile_offset": sparse(all_clickcs_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_cat3_avg_in_query_quantile_offset": sparse(all_clickl_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_cat3_avg_in_query_quantile_offset": sparse(all_clickp_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_cat3_avg_in_query_quantile_offset": sparse(all_clickn_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_cat3_avg_in_query_quantile_offset": sparse(all_find_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_cat3_avg_in_query_quantile_offset": sparse(all_adclick_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_cat3_avg_in_query_quantile_offset": sparse(all_clickbrand_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_cat3_avg_in_query_quantile_offset": sparse(all_out_same_cat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfcat3_avg_in_query_quantile_offset": sparse(all_click_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfcat3_avg_in_query_quantile_offset": sparse(all_add_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfcat3_avg_in_query_quantile_offset": sparse(all_order_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfcat3_avg_in_query_quantile_offset": sparse(all_like_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfcat3_avg_in_query_quantile_offset": sparse(all_collectb_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfcat3_avg_in_query_quantile_offset": sparse(all_switch_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfcat3_avg_in_query_quantile_offset": sparse(all_clickc_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfcat3_avg_in_query_quantile_offset": sparse(all_clickqa_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfcat3_avg_in_query_quantile_offset": sparse(all_clickcs_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfcat3_avg_in_query_quantile_offset": sparse(all_clickl_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfcat3_avg_in_query_quantile_offset": sparse(all_clickp_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfcat3_avg_in_query_quantile_offset": sparse(all_clickn_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfcat3_avg_in_query_quantile_offset": sparse(all_find_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfcat3_avg_in_query_quantile_offset": sparse(all_adclick_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfcat3_avg_in_query_quantile_offset": sparse(all_clickbrand_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfcat3_avg_in_query_quantile_offset": sparse(all_out_same_qfcat3_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfcat2_avg_in_query_quantile_offset": sparse(all_click_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfcat2_avg_in_query_quantile_offset": sparse(all_add_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfcat2_avg_in_query_quantile_offset": sparse(all_order_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfcat2_avg_in_query_quantile_offset": sparse(all_like_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfcat2_avg_in_query_quantile_offset": sparse(all_collectb_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfcat2_avg_in_query_quantile_offset": sparse(all_switch_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfcat2_avg_in_query_quantile_offset": sparse(all_clickc_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfcat2_avg_in_query_quantile_offset": sparse(all_clickqa_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfcat2_avg_in_query_quantile_offset": sparse(all_clickcs_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfcat2_avg_in_query_quantile_offset": sparse(all_clickl_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfcat2_avg_in_query_quantile_offset": sparse(all_clickp_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfcat2_avg_in_query_quantile_offset": sparse(all_clickn_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfcat2_avg_in_query_quantile_offset": sparse(all_find_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfcat2_avg_in_query_quantile_offset": sparse(all_adclick_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfcat2_avg_in_query_quantile_offset": sparse(all_clickbrand_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfcat2_avg_in_query_quantile_offset": sparse(all_out_same_qfcat2_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_qfbrand_avg_in_query_quantile_offset": sparse(all_click_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_qfbrand_avg_in_query_quantile_offset": sparse(all_add_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_qfbrand_avg_in_query_quantile_offset": sparse(all_order_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_qfbrand_avg_in_query_quantile_offset": sparse(all_like_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_qfbrand_avg_in_query_quantile_offset": sparse(all_collectb_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_qfbrand_avg_in_query_quantile_offset": sparse(all_switch_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_qfbrand_avg_in_query_quantile_offset": sparse(all_clickc_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_qfbrand_avg_in_query_quantile_offset": sparse(all_clickqa_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_qfbrand_avg_in_query_quantile_offset": sparse(all_clickcs_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_qfbrand_avg_in_query_quantile_offset": sparse(all_clickl_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_qfbrand_avg_in_query_quantile_offset": sparse(all_clickp_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_qfbrand_avg_in_query_quantile_offset": sparse(all_clickn_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_qfbrand_avg_in_query_quantile_offset": sparse(all_find_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_qfbrand_avg_in_query_quantile_offset": sparse(all_adclick_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_qfbrand_avg_in_query_quantile_offset": sparse(all_clickbrand_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_qfbrand_avg_in_query_quantile_offset": sparse(all_out_same_qfbrand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_click_same_brand_avg_in_query_quantile_offset": sparse(all_click_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_add_same_brand_avg_in_query_quantile_offset": sparse(all_add_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_order_same_brand_avg_in_query_quantile_offset": sparse(all_order_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_like_same_brand_avg_in_query_quantile_offset": sparse(all_like_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_collectb_same_brand_avg_in_query_quantile_offset": sparse(all_collectb_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_switch_same_brand_avg_in_query_quantile_offset": sparse(all_switch_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickc_same_brand_avg_in_query_quantile_offset": sparse(all_clickc_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickqa_same_brand_avg_in_query_quantile_offset": sparse(all_clickqa_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickcs_same_brand_avg_in_query_quantile_offset": sparse(all_clickcs_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickl_same_brand_avg_in_query_quantile_offset": sparse(all_clickl_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickp_same_brand_avg_in_query_quantile_offset": sparse(all_clickp_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickn_same_brand_avg_in_query_quantile_offset": sparse(all_clickn_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_find_same_brand_avg_in_query_quantile_offset": sparse(all_find_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_adclick_same_brand_avg_in_query_quantile_offset": sparse(all_adclick_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_clickbrand_same_brand_avg_in_query_quantile_offset": sparse(all_clickbrand_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_all_out_same_brand_avg_in_query_quantile_offset": sparse(all_out_same_brand_avg_in_query_quantile_offset, col_id=701),
        "up0617_sparse_seq_all_click_same_cat2_cnt_offset":
            sparse_seq(all_click_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_add_same_cat2_cnt_offset":
            sparse_seq(all_add_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_order_same_cat2_cnt_offset":
            sparse_seq(all_order_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_like_same_cat2_cnt_offset":
            sparse_seq(all_like_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_collectb_same_cat2_cnt_offset":
            sparse_seq(all_collectb_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_switch_same_cat2_cnt_offset":
            sparse_seq(all_switch_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickc_same_cat2_cnt_offset":
            sparse_seq(all_clickc_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickqa_same_cat2_cnt_offset":
            sparse_seq(all_clickqa_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickcs_same_cat2_cnt_offset":
            sparse_seq(all_clickcs_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickl_same_cat2_cnt_offset":
            sparse_seq(all_clickl_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickp_same_cat2_cnt_offset":
            sparse_seq(all_clickp_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickn_same_cat2_cnt_offset":
            sparse_seq(all_clickn_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_find_same_cat2_cnt_offset":
            sparse_seq(all_find_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_adclick_same_cat2_cnt_offset":
            sparse_seq(all_adclick_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickbrand_same_cat2_cnt_offset":
            sparse_seq(all_clickbrand_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_out_same_cat2_cnt_offset":
            sparse_seq(all_out_same_cat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_click_same_cat3_cnt_offset":
            sparse_seq(all_click_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_add_same_cat3_cnt_offset":
            sparse_seq(all_add_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_order_same_cat3_cnt_offset":
            sparse_seq(all_order_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_like_same_cat3_cnt_offset":
            sparse_seq(all_like_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_collectb_same_cat3_cnt_offset":
            sparse_seq(all_collectb_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_switch_same_cat3_cnt_offset":
            sparse_seq(all_switch_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickc_same_cat3_cnt_offset":
            sparse_seq(all_clickc_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickqa_same_cat3_cnt_offset":
            sparse_seq(all_clickqa_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickcs_same_cat3_cnt_offset":
            sparse_seq(all_clickcs_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickl_same_cat3_cnt_offset":
            sparse_seq(all_clickl_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickp_same_cat3_cnt_offset":
            sparse_seq(all_clickp_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickn_same_cat3_cnt_offset":
            sparse_seq(all_clickn_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_find_same_cat3_cnt_offset":
            sparse_seq(all_find_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_adclick_same_cat3_cnt_offset":
            sparse_seq(all_adclick_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickbrand_same_cat3_cnt_offset":
            sparse_seq(all_clickbrand_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_out_same_cat3_cnt_offset":
            sparse_seq(all_out_same_cat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_click_same_qfcat3_cnt_offset":
            sparse_seq(all_click_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_add_same_qfcat3_cnt_offset":
            sparse_seq(all_add_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_order_same_qfcat3_cnt_offset":
            sparse_seq(all_order_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_like_same_qfcat3_cnt_offset":
            sparse_seq(all_like_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_collectb_same_qfcat3_cnt_offset":
            sparse_seq(all_collectb_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_switch_same_qfcat3_cnt_offset":
            sparse_seq(all_switch_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickc_same_qfcat3_cnt_offset":
            sparse_seq(all_clickc_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickqa_same_qfcat3_cnt_offset":
            sparse_seq(all_clickqa_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickcs_same_qfcat3_cnt_offset":
            sparse_seq(all_clickcs_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickl_same_qfcat3_cnt_offset":
            sparse_seq(all_clickl_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickp_same_qfcat3_cnt_offset":
            sparse_seq(all_clickp_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickn_same_qfcat3_cnt_offset":
            sparse_seq(all_clickn_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_find_same_qfcat3_cnt_offset":
            sparse_seq(all_find_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_adclick_same_qfcat3_cnt_offset":
            sparse_seq(all_adclick_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickbrand_same_qfcat3_cnt_offset":
            sparse_seq(all_clickbrand_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_out_same_qfcat3_cnt_offset":
            sparse_seq(all_out_same_qfcat3_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_click_same_qfcat2_cnt_offset":
            sparse_seq(all_click_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_add_same_qfcat2_cnt_offset":
            sparse_seq(all_add_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_order_same_qfcat2_cnt_offset":
            sparse_seq(all_order_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_like_same_qfcat2_cnt_offset":
            sparse_seq(all_like_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_collectb_same_qfcat2_cnt_offset":
            sparse_seq(all_collectb_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_switch_same_qfcat2_cnt_offset":
            sparse_seq(all_switch_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickc_same_qfcat2_cnt_offset":
            sparse_seq(all_clickc_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickqa_same_qfcat2_cnt_offset":
            sparse_seq(all_clickqa_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickcs_same_qfcat2_cnt_offset":
            sparse_seq(all_clickcs_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickl_same_qfcat2_cnt_offset":
            sparse_seq(all_clickl_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickp_same_qfcat2_cnt_offset":
            sparse_seq(all_clickp_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickn_same_qfcat2_cnt_offset":
            sparse_seq(all_clickn_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_find_same_qfcat2_cnt_offset":
            sparse_seq(all_find_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_adclick_same_qfcat2_cnt_offset":
            sparse_seq(all_adclick_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickbrand_same_qfcat2_cnt_offset":
            sparse_seq(all_clickbrand_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_out_same_qfcat2_cnt_offset":
            sparse_seq(all_out_same_qfcat2_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_click_same_qfbrand_cnt_offset":
            sparse_seq(all_click_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_add_same_qfbrand_cnt_offset":
            sparse_seq(all_add_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_order_same_qfbrand_cnt_offset":
            sparse_seq(all_order_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_like_same_qfbrand_cnt_offset":
            sparse_seq(all_like_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_collectb_same_qfbrand_cnt_offset":
            sparse_seq(all_collectb_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_switch_same_qfbrand_cnt_offset":
            sparse_seq(all_switch_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickc_same_qfbrand_cnt_offset":
            sparse_seq(all_clickc_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickqa_same_qfbrand_cnt_offset":
            sparse_seq(all_clickqa_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickcs_same_qfbrand_cnt_offset":
            sparse_seq(all_clickcs_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickl_same_qfbrand_cnt_offset":
            sparse_seq(all_clickl_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickp_same_qfbrand_cnt_offset":
            sparse_seq(all_clickp_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickn_same_qfbrand_cnt_offset":
            sparse_seq(all_clickn_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_find_same_qfbrand_cnt_offset":
            sparse_seq(all_find_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_adclick_same_qfbrand_cnt_offset":
            sparse_seq(all_adclick_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickbrand_same_qfbrand_cnt_offset":
            sparse_seq(all_clickbrand_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_out_same_qfbrand_cnt_offset":
            sparse_seq(all_out_same_qfbrand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_click_same_brand_cnt_offset":
            sparse_seq(all_click_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_add_same_brand_cnt_offset":
            sparse_seq(all_add_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_order_same_brand_cnt_offset":
            sparse_seq(all_order_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_like_same_brand_cnt_offset":
            sparse_seq(all_like_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_collectb_same_brand_cnt_offset":
            sparse_seq(all_collectb_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_switch_same_brand_cnt_offset":
            sparse_seq(all_switch_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickc_same_brand_cnt_offset":
            sparse_seq(all_clickc_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickqa_same_brand_cnt_offset":
            sparse_seq(all_clickqa_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickcs_same_brand_cnt_offset":
            sparse_seq(all_clickcs_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickl_same_brand_cnt_offset":
            sparse_seq(all_clickl_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickp_same_brand_cnt_offset":
            sparse_seq(all_clickp_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickn_same_brand_cnt_offset":
            sparse_seq(all_clickn_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_find_same_brand_cnt_offset":
            sparse_seq(all_find_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_adclick_same_brand_cnt_offset":
            sparse_seq(all_adclick_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_clickbrand_same_brand_cnt_offset":
            sparse_seq(all_clickbrand_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "up0617_sparse_seq_all_out_same_brand_cnt_offset":
            sparse_seq(all_out_same_brand_in_query_quantile_bucket_list_cnt_list, 702, fixed_length=50,
                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
    }
    fe.save_by_dict(user_price_fe)
