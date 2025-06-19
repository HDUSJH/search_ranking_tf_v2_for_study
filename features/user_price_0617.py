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

def get_ratio_and_norm_user(input):
    if input < 0.01:
        return 0.0
    else:
        tmp = input/109.77
        res = truncate(tmp,0.1,6)
        return res

def create_user_rt_price0108(user: UserSchema,user_10061: UserSchema,user_rt: UserRTSchema,context: ContextSchema,feedback: QueryFeedbackSchema,
                             qp: QueryProcessInfoSchema,query_price: QueryPriceSchema,query_avg_price: QueryAvgPriceSchema,fe: FeatureExtract):
    now_time = context.timestamp
    reject_goods_set = fetch_set(user.seq_return, lambda x: x.goods_id, UI64Set)
    # 实时价格序列
    rt_click_price_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.real_hand_price, F32List)
    rt_like_price_list = fetch_seq(user_rt.user_like_item.item_info, lambda x: x.real_hand_price, F32List)
    rt_add_price_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.real_hand_price, F32List)
    rt_order_price_list = fetch_seq(user_rt.user_order_item.item_info, lambda x: x.real_hand_price, F32List)
    rt_adclick_price_list = fetch_seq(user_rt.user_ad_click_items.item_info, lambda x: x.real_hand_price, F32List)
    rt_clickbrand_price_list = fetch_seq(user_rt.userClickBrandItem.item_info, lambda x: x.real_hand_price, F32List)
    rt_out_price_list = fetch_seq(user_rt.user_outside_click_items.item_info, lambda x: x.real_hand_price, F32List)
    rt_clickc_price_list = fetch_seq(user_rt.user_click_comment.item_info, lambda x: x.real_hand_price, F32List)
    rt_clickqa_price_list = fetch_seq(user_rt.user_click_question_answer.item_info, lambda x: x.real_hand_price, F32List)
    rt_clickl_price_list = fetch_seq(user_rt.user_click_large_pic.item_info, lambda x: x.real_hand_price, F32List)
    rt_find_price_list = fetch_seq(user_rt.user_find_similar.item_info, lambda x: x.real_hand_price, F32List)
    rt_switch_price_list = fetch_seq(user_rt.user_switch_color.item_info, lambda x: x.real_hand_price, F32List)
    rt_clickcs_price_list = fetch_seq(user_rt.user_click_customer_service.item_info, lambda x: x.real_hand_price, F32List)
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
    long_click_price_list = fetch_seq(user_10061.seq_click_v2.item_info,lambda x: x.real_hand_price, F32List)
    long_add_price_list = fetch_seq(user_10061.seq_cart_v2.item_info,lambda x: x.real_hand_price, F32List)
    long_order_price_list = fetch_seq(user_10061.seq_order_v2.item_info,lambda x: x.real_hand_price, F32List)
    long_collectg_price_list = fetch_seq(user_10061.seq_collect_v2.item_info,lambda x: x.real_hand_price, F32List)
    long_collectb_price_list = fetch_seq(user_10061.seq_collect_brandsn_v2.item_info,lambda x: x.real_hand_price, F32List)
    long_switch_price_list = fetch_seq(user_10061.seq_switch_color.item_info,lambda x: x.real_hand_price, F32List)
    long_clickc_price_list = fetch_seq(user_10061.seq_click_comment.item_info,lambda x: x.real_hand_price, F32List)
    long_clickqa_price_list = fetch_seq(user_10061.seq_click_question_answer.item_info,lambda x: x.real_hand_price, F32List)
    long_clickcs_price_list = fetch_seq(user_10061.seq_click_customer_service.item_info,lambda x: x.real_hand_price, F32List)
    long_clickl_price_list = fetch_seq(user_10061.seq_click_large_pic.item_info,lambda x: x.real_hand_price, F32List)
    long_clickp_price_list = fetch_seq(user_10061.seq_positive_comment.item_info,lambda x: x.real_hand_price, F32List)
    long_clickn_price_list = fetch_seq(user_10061.seq_negative_comment.item_info,lambda x: x.real_hand_price, F32List)
    long_find_price_list = fetch_seq(user_10061.seq_find_similar.item_info,lambda x: x.real_hand_price, F32List)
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


    # # 价格段序列
    short_click_same_cat3_price_level_list = get_price_level_list(price_bucket,short_click_same_cat3_price_list)
    middle_click_same_cat3_price_level_list = get_price_level_list(price_bucket,middle_click_same_cat3_price_list)
    rt_click_same_cat3_price_level_list = get_price_level_list(price_bucket,rt_click_same_cat3_price_list)
    short_addcart_same_cat3_price_level_list = get_price_level_list(price_bucket,short_addcart_same_cat3_price_list)
    rt_addcart_same_cat3_price_level_list = get_price_level_list(price_bucket,rt_addcart_same_cat3_price_list)
    middle_addcart_same_cat3_price_level_list = get_price_level_list(price_bucket,middle_addcart_same_cat3_price_list)
    short_order_same_cat3_price_level_list = get_price_level_list(price_bucket,short_order_same_cat3_price_list)
    middle_order_same_cat3_price_level_list = get_price_level_list(price_bucket,middle_order_same_cat3_price_list)
    rt_order_same_cat3_price_level_list = get_price_level_list(price_bucket,rt_order_same_cat3_price_list)
    short_click_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,short_click_same_cat3_brand_price_list)
    middle_click_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,middle_click_same_cat3_brand_price_list)
    rt_click_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,rt_click_same_cat3_brand_price_list)
    short_addcart_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,short_cart_same_cat3_brand_price_list)
    rt_addcart_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,rt_cart_same_cat3_brand_price_list)
    middle_addcart_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,middle_cart_same_cat3_brand_price_list)
    short_order_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,short_order_same_cat3_brand_price_list)
    middle_order_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,middle_order_same_cat3_brand_price_list)
    rt_order_same_cat3_brand_price_level_list = get_price_level_list(price_bucket,rt_order_same_cat3_brand_price_list)
    # ## 用户价格段次数
    l_click_cat3_level_cnt = get_long_price_level_cnt(short_click_same_cat3_price_level_list.extend(middle_click_same_cat3_price_level_list),price_bucket)
    rt_click_cat3_level_cnt = get_long_price_level_cnt(rt_click_same_cat3_price_level_list,price_bucket)
    l_addcart_cat3_level_cnt = get_long_price_level_cnt(short_addcart_same_cat3_price_level_list.extend(middle_addcart_same_cat3_price_level_list),price_bucket)
    rt_addcart_cat3_level_cnt = get_long_price_level_cnt(rt_addcart_same_cat3_price_level_list,price_bucket)
    l_order_cat3_level_cnt = get_long_price_level_cnt(short_order_same_cat3_price_level_list.extend(middle_order_same_cat3_price_level_list),price_bucket)
    rt_order_cat3_level_cnt = get_long_price_level_cnt(rt_order_same_cat3_price_level_list,price_bucket)
    l_click_cat3_brand_level_cnt = get_long_price_level_cnt(short_click_same_cat3_brand_price_level_list.extend(middle_click_same_cat3_brand_price_level_list),price_bucket)
    rt_click_cat3_brand_level_cnt = get_long_price_level_cnt(rt_click_same_cat3_brand_price_level_list,price_bucket)
    l_addcart_cat3_brand_level_cnt = get_long_price_level_cnt(short_addcart_same_cat3_brand_price_level_list.extend(middle_addcart_same_cat3_brand_price_level_list),price_bucket)
    rt_addcart_cat3_brand_level_cnt = get_long_price_level_cnt(rt_addcart_same_cat3_brand_price_level_list,price_bucket)
    l_order_cat3_brand_level_cnt = get_long_price_level_cnt(short_order_same_cat3_brand_price_level_list.extend(middle_order_same_cat3_brand_price_level_list),price_bucket)
    rt_order_cat3_brand_level_cnt = get_long_price_level_cnt(rt_order_same_cat3_brand_price_level_list,price_bucket)
    #
    user_price_fe = {

        # 以上是特征没有精简过的版本，20250224更改
        "rt0108_sparse_a1": sparse(short_click_same_cat3_price_list[0],col_id=600),
        "rt0108_sparse_a2": sparse(middle_click_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a3": sparse(rt_click_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a4": sparse(short_addcart_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a5": sparse(middle_addcart_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a6": sparse(rt_addcart_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a7": sparse(short_order_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a8": sparse(middle_order_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a9": sparse(rt_order_same_cat3_price_list[0], col_id=600),
        "rt0108_sparse_a10": sparse(short_click_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a11": sparse(rt_click_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a12": sparse(middle_click_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a13": sparse(short_cart_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a14": sparse(rt_cart_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a15": sparse(middle_cart_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a16": sparse(short_order_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a17": sparse(rt_order_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a18": sparse(middle_order_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_a19": sparse(middle_order_same_cat3_brand_price_list[0], col_id=600),
        "rt0108_sparse_seq_l_addcart_cat3_brand_level_cnt": sparse_seq(l_addcart_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "rt0108_sparse_seq_l_addcart_cat3_level_cnt": sparse_seq(l_addcart_cat3_level_cnt,603,fixed_length=50, field_func=lambda x: segment(x,price_level_cnt_bucket)),
        "rt0108_sparse_seq_l_click_cat3_brand_level_cnt": sparse_seq(l_click_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "rt0108_sparse_seq_l_click_cat3_level_cnt": sparse_seq(l_click_cat3_level_cnt,603,fixed_length=50,field_func=lambda x:segment(x, price_level_cnt_bucket)),
        "rt0108_sparse_seq_l_order_cat3_brand_level_cnt": sparse_seq(l_order_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, price_level_cnt_bucket)),
        "rt0108_sparse_seq_l_order_cat3_level_cnt": sparse_seq(l_order_cat3_level_cnt, 603,fixed_length=50,field_func=lambda x: segment(x,price_level_cnt_bucket)),
        "rt0108_sparse_seq_rt_addcart_cat3_brand_level_cnt": sparse_seq(rt_addcart_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
        "rt0108_sparse_seq_rt_addcart_cat3_level_cnt": sparse_seq(rt_addcart_cat3_level_cnt,603,fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),
        "rt0108_sparse_seq_rt_click_cat3_brand_level_cnt": sparse_seq(rt_click_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
        "rt0108_sparse_seq_rt_click_cat3_level_cnt": sparse_seq(rt_click_cat3_level_cnt,603,fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),
        "rt0108_sparse_seq_rt_order_cat3_brand_level_cnt": sparse_seq(rt_order_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
        "rt0108_sparse_seq_rt_order_cat3_level_cnt": sparse_seq(rt_order_cat3_level_cnt, 603,fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),
        "rt0108_sparse_cat3_brand_quantile_90_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_90_25": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_90_50": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_90_75": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_75_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_75_25": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_75_50": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_50_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_50_25": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_25_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        "rt0108_sparse_cat3_brand_quantile_90_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_90_25_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_90_50_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_90_75_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_75_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_75_25_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_75_50_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_50_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_50_25_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_brand_quantile_25_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        "rt0108_sparse_cat3_quantile_90_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_90_25": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_90_50": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_90_75": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_75_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_75_25": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_75_50": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_50_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_50_25": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_25_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        "rt0108_sparse_cat3_quantile_90_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_90_25_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_90_50_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_90_75_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_75_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_75_25_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_75_50_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_50_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_50_25_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_cat3_quantile_25_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        "rt0108_sparse_middle_addcart_same_cat3_brand_price_min":sparse(segment(middle_addcart_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_addcart_same_cat3_brand_price_max":sparse(segment(middle_addcart_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_addcart_same_cat3_brand_price_avg":sparse(segment(middle_addcart_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_addcart_same_cat3_brand_price_variance":sparse(segment(middle_addcart_same_cat3_brand_price_variance/middle_addcart_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_middle_addcart_same_cat3_price_min":sparse(segment(middle_addcart_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_addcart_same_cat3_price_max":sparse(segment(middle_addcart_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_addcart_same_cat3_price_avg":sparse(segment(middle_addcart_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_addcart_same_cat3_price_variance":sparse(segment(middle_addcart_same_cat3_price_variance/middle_addcart_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_middle_click_same_cat3_brand_price_min":sparse(segment(middle_click_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_click_same_cat3_brand_price_max":sparse(segment(middle_click_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_click_same_cat3_brand_price_avg":sparse(segment(middle_click_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_click_same_cat3_brand_price_variance":sparse(segment(middle_click_same_cat3_brand_price_variance/middle_click_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_middle_click_same_cat3_price_min":sparse(segment(middle_click_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_click_same_cat3_price_max":sparse(segment(middle_click_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_click_same_cat3_price_avg":sparse(segment(middle_click_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_click_same_cat3_price_variance":sparse(segment(middle_click_same_cat3_price_variance/middle_click_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_middle_order_same_cat3_brand_price_min":sparse(segment(middle_order_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_order_same_cat3_brand_price_max":sparse(segment(middle_order_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_order_same_cat3_brand_price_avg":sparse(segment(middle_order_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_order_same_cat3_brand_price_variance":sparse(segment(middle_order_same_cat3_brand_price_variance/middle_order_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_middle_order_same_cat3_price_min":sparse(segment(middle_order_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_order_same_cat3_price_max":sparse(segment(middle_order_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_order_same_cat3_price_avg":sparse(segment(middle_order_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_middle_order_same_cat3_price_variance":sparse(segment(middle_order_same_cat3_price_variance/middle_order_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_quantile_90_10": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_90_25": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_90_50": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_90_75": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_75_10": sparse(segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_75_25": sparse(segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_75_50": sparse(segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_50_10": sparse(segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_50_25": sparse(segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_25_10": sparse(segment(query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        "rt0108_sparse_quantile_90_10_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1),col_id=611),
        "rt0108_sparse_quantile_90_25_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_90_50_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_90_75_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_75_10_div": sparse(segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_75_25_div": sparse(segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_75_50_div": sparse(segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_50_10_div": sparse(segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_50_25_div": sparse(segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_quantile_25_10_div": sparse(segment((query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        "rt0108_sparse_rt_addcart_same_cat3_brand_price_min":sparse(segment(rt_addcart_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_addcart_same_cat3_brand_price_max":sparse(segment(rt_addcart_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_addcart_same_cat3_brand_price_avg":sparse(segment(rt_addcart_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_addcart_same_cat3_brand_price_variance":sparse(segment(rt_addcart_same_cat3_brand_price_variance/rt_addcart_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_rt_addcart_same_cat3_price_min":sparse(segment(rt_addcart_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_addcart_same_cat3_price_max":sparse(segment(rt_addcart_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_addcart_same_cat3_price_avg":sparse(segment(rt_addcart_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_addcart_same_cat3_price_variance":sparse(segment(rt_addcart_same_cat3_price_variance/rt_addcart_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_rt_click_same_cat3_brand_price_min":sparse(segment(rt_click_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_click_same_cat3_brand_price_max":sparse(segment(rt_click_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_click_same_cat3_brand_price_avg":sparse(segment(rt_click_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_click_same_cat3_brand_price_variancee":sparse(segment(rt_click_same_cat3_brand_price_variance/rt_click_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_rt_click_same_cat3_price_min":sparse(segment(rt_click_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_click_same_cat3_price_max":sparse(segment(rt_click_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_click_same_cat3_price_avg":sparse(segment(rt_click_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_click_same_cat3_price_variance":sparse(segment(rt_click_same_cat3_price_variance/rt_click_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_rt_order_same_cat3_price_min":sparse(segment(rt_order_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_order_same_cat3_price_max":sparse(segment(rt_order_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_order_same_cat3_price_avg":sparse(segment(rt_order_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_order_same_cat3_price_variance":sparse(segment(rt_order_same_cat3_price_variance/rt_order_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_rt_order_same_cat3_brand_price_min":sparse(segment(rt_order_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_order_same_cat3_brand_price_max":sparse(segment(rt_order_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_order_same_cat3_brand_price_avg":sparse(segment(rt_order_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_rt_order_same_cat3_brand_price_variance":sparse(segment(rt_order_same_cat3_brand_price_variance/rt_order_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_short_addcart_same_cat3_brand_price_min":sparse(segment(short_addcart_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_addcart_same_cat3_brand_price_max":sparse(segment(short_addcart_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_addcart_same_cat3_brand_price_avg":sparse(segment(short_addcart_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_addcart_same_cat3_brand_price_variance":sparse(segment(short_addcart_same_cat3_brand_price_variance/short_addcart_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_short_addcart_same_cat3_price_min":sparse(segment(short_addcart_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_addcart_same_cat3_price_max":sparse(segment(short_addcart_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_addcart_same_cat3_price_avg":sparse(segment(short_addcart_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_addcart_same_cat3_price_variance":sparse(segment(short_addcart_same_cat3_price_variance/short_addcart_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_short_click_same_cat3_brand_price_min":sparse(segment(short_click_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_click_same_cat3_brand_price_max":sparse(segment(short_click_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_click_same_cat3_brand_price_avg":sparse(segment(short_click_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_click_same_cat3_brand_price_variance":sparse(segment(short_click_same_cat3_brand_price_variance/short_click_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_short_click_same_cat3_price_min":sparse(segment(short_click_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_click_same_cat3_price_max":sparse(segment(short_click_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_click_same_cat3_price_avg":sparse(segment(short_click_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_click_same_cat3_price_variance":sparse(segment(short_click_same_cat3_price_variance/short_click_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_short_order_same_cat3_brand_price_min":sparse(segment(short_order_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_order_same_cat3_brand_price_max":sparse(segment(short_order_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_order_same_cat3_brand_price_avg":sparse(segment(short_order_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_order_same_cat3_brand_price_variance":sparse(segment(short_order_same_cat3_brand_price_variance/short_order_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        "rt0108_sparse_short_order_same_cat3_price_min":sparse(segment(short_order_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_order_same_cat3_price_max":sparse(segment(short_order_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_order_same_cat3_price_avg":sparse(segment(short_order_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        "rt0108_sparse_short_order_same_cat3_price_variance":sparse(segment(short_order_same_cat3_price_variance/short_order_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),

    }
    fe.save_by_dict(user_price_fe)
