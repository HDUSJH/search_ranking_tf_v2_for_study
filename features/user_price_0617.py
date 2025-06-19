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
    all_clickc_same_cat2 = rt_clickc_same_cat2_price_list.extend(long_clickqa_same_cat2_price_list)
    all_clickqa_same_cat2 = rt_clickqa_same_cat2_price_list.extend(long_click_same_cat2_price_list)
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
    all_clickc_same_cat3 = rt_clickc_same_cat3_price_list.extend(long_clickqa_same_cat3_price_list)
    all_clickqa_same_cat3 = rt_clickqa_same_cat3_price_list.extend(long_click_same_cat3_price_list)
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
    all_clickc_same_qfcat2 = rt_clickc_same_qfcat2_price_list.extend(long_clickqa_same_qfcat2_price_list)
    all_clickqa_same_qfcat2 = rt_clickqa_same_qfcat2_price_list.extend(long_click_same_qfcat2_price_list)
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
    all_clickc_same_qfcat3 = rt_clickc_same_qfcat3_price_list.extend(long_clickqa_same_qfcat3_price_list)
    all_clickqa_same_qfcat3 = rt_clickqa_same_qfcat3_price_list.extend(long_click_same_qfcat3_price_list)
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
    all_clickc_same_qfbrand = rt_clickc_same_qfbrand_price_list.extend(long_clickqa_same_qfbrand_price_list)
    all_clickqa_same_qfbrand = rt_clickqa_same_qfbrand_price_list.extend(long_click_same_qfbrand_price_list)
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
    all_clickc_same_brand = rt_clickc_same_brand_price_list.extend(long_clickqa_same_brand_price_list)
    all_clickqa_same_brand = rt_clickqa_same_brand_price_list.extend(long_click_same_brand_price_list)
    all_clickcs_same_brand = rt_clickcs_same_brand_price_list.extend(long_clickcs_same_brand_price_list)
    all_clickl_same_brand = rt_clickl_same_brand_price_list.extend(long_clickl_same_brand_price_list)
    all_clickp_same_brand = long_clickp_same_brand_price_list
    all_clickn_same_brand = long_clickn_same_brand_price_list
    all_find_same_brand = rt_find_same_brand_price_list.extend(long_find_same_brand_price_list)
    all_adclick_same_brand = rt_adclick_same_brand_price_list
    all_clickbrand_same_brand = rt_clickbrand_same_brand_price_list
    all_out_same_brand = rt_out_same_brand_price_list

    # 同品类历史统计值
    rt_click_same_cat3_price_min = min_value(rt_click_same_cat3_price_list, -1.0)
    rt_click_same_cat3_price_max = max_value(rt_click_same_cat3_price_list, -1.0)
    rt_click_same_cat3_price_avg = get_solid_avg_price(rt_click_same_cat3_price_list, -1.0)
    rt_click_same_cat3_price_variance = get_solid_variance_price(rt_click_same_cat3_price_list, rt_click_same_cat3_price_avg, -1.0)
    short_click_same_cat3_price_min = min_value(short_click_same_cat3_price_list, -1.0)
    short_click_same_cat3_price_max = max_value(short_click_same_cat3_price_list, -1.0)
    short_click_same_cat3_price_avg = get_solid_avg_price(short_click_same_cat3_price_list, -1.0)
    short_click_same_cat3_price_variance = get_solid_variance_price(short_click_same_cat3_price_list, short_click_same_cat3_price_avg, -1.0)
    middle_click_same_cat3_price_min = min_value(middle_click_same_cat3_price_list, -1.0)
    middle_click_same_cat3_price_max = max_value(middle_click_same_cat3_price_list, -1.0)
    middle_click_same_cat3_price_avg = get_solid_avg_price(middle_click_same_cat3_price_list, -1.0)
    middle_click_same_cat3_price_variance = get_solid_variance_price(middle_click_same_cat3_price_list, middle_click_same_cat3_price_avg, -1.0)
    middle_addcart_same_cat3_price_min = min_value(middle_addcart_same_cat3_price_list, -1.0)
    middle_addcart_same_cat3_price_max = max_value(middle_addcart_same_cat3_price_list, -1.0)
    middle_addcart_same_cat3_price_avg = get_solid_avg_price(middle_addcart_same_cat3_price_list,-1.0)
    middle_addcart_same_cat3_price_variance = get_solid_variance_price(middle_addcart_same_cat3_price_list, middle_addcart_same_cat3_price_avg, -1.0)
    short_addcart_same_cat3_price_min = min_value(short_addcart_same_cat3_price_list, -1.0)
    short_addcart_same_cat3_price_max = max_value(short_addcart_same_cat3_price_list, -1.0)
    short_addcart_same_cat3_price_avg = get_solid_avg_price(short_addcart_same_cat3_price_list, -1.0)
    short_addcart_same_cat3_price_variance = get_solid_variance_price(short_addcart_same_cat3_price_list, short_addcart_same_cat3_price_avg, -1.0)
    rt_addcart_same_cat3_price_min = min_value(rt_addcart_same_cat3_price_list, -1.0)
    rt_addcart_same_cat3_price_max = max_value(rt_addcart_same_cat3_price_list, -1.0)
    rt_addcart_same_cat3_price_avg = get_solid_avg_price(rt_addcart_same_cat3_price_list, -1.0)
    rt_addcart_same_cat3_price_variance = get_solid_variance_price(rt_addcart_same_cat3_price_list, rt_addcart_same_cat3_price_avg, -1.0)
    middle_order_same_cat3_price_min = min_value(middle_order_same_cat3_price_list, -1.0)
    middle_order_same_cat3_price_max = max_value(middle_order_same_cat3_price_list, -1.0)
    middle_order_same_cat3_price_avg = get_solid_avg_price(middle_order_same_cat3_price_list,-1.0)
    middle_order_same_cat3_price_variance = get_solid_variance_price(middle_order_same_cat3_price_list, middle_order_same_cat3_price_avg, -1.0)
    short_order_same_cat3_price_min = min_value(short_order_same_cat3_price_list, -1.0)
    short_order_same_cat3_price_max = max_value(short_order_same_cat3_price_list, -1.0)
    short_order_same_cat3_price_avg = get_solid_avg_price(short_order_same_cat3_price_list, -1.0)
    short_order_same_cat3_price_variance = get_solid_variance_price(short_order_same_cat3_price_list, short_order_same_cat3_price_avg, -1.0)
    rt_order_same_cat3_price_min = min_value(rt_order_same_cat3_price_list, -1.0)
    rt_order_same_cat3_price_max = max_value(rt_order_same_cat3_price_list, -1.0)
    rt_order_same_cat3_price_avg = get_solid_avg_price(rt_order_same_cat3_price_list, -1.0)
    rt_order_same_cat3_price_variance = get_solid_variance_price(rt_order_same_cat3_price_list, rt_order_same_cat3_price_avg, -1.0)
    # 同品牌品类历史统计值
    rt_click_same_cat3_brand_price_min = min_value(rt_click_same_cat3_brand_price_list, -1.0)
    rt_click_same_cat3_brand_price_max = max_value(rt_click_same_cat3_brand_price_list, -1.0)
    rt_click_same_cat3_brand_price_avg = get_solid_avg_price(rt_click_same_cat3_brand_price_list,-1.0)
    rt_click_same_cat3_brand_price_variance = get_solid_variance_price(rt_click_same_cat3_brand_price_list,rt_click_same_cat3_brand_price_avg,-1.0)
    short_click_same_cat3_brand_price_min = min_value(short_click_same_cat3_brand_price_list, -1.0)
    short_click_same_cat3_brand_price_max = max_value(short_click_same_cat3_brand_price_list, -1.0)
    short_click_same_cat3_brand_price_avg = get_solid_avg_price(short_click_same_cat3_brand_price_list,-1.0)
    short_click_same_cat3_brand_price_variance = get_solid_variance_price(short_click_same_cat3_brand_price_list,short_click_same_cat3_brand_price_avg,-1.0)
    middle_click_same_cat3_brand_price_min = min_value(middle_click_same_cat3_brand_price_list, -1.0)
    middle_click_same_cat3_brand_price_max = max_value(middle_click_same_cat3_brand_price_list, -1.0)
    middle_click_same_cat3_brand_price_avg = get_solid_avg_price(middle_click_same_cat3_brand_price_list,-1.0)
    middle_click_same_cat3_brand_price_variance = get_solid_variance_price(middle_click_same_cat3_brand_price_list,middle_click_same_cat3_brand_price_avg, -1.0)
    middle_addcart_same_cat3_brand_price_min = min_value(middle_cart_same_cat3_brand_price_list, -1.0)
    middle_addcart_same_cat3_brand_price_max = max_value(middle_cart_same_cat3_brand_price_list, -1.0)
    middle_addcart_same_cat3_brand_price_avg = get_solid_avg_price(middle_cart_same_cat3_brand_price_list,-1.0)
    middle_addcart_same_cat3_brand_price_variance = get_solid_variance_price(middle_cart_same_cat3_brand_price_list,middle_addcart_same_cat3_brand_price_avg, -1.0)
    short_addcart_same_cat3_brand_price_min = min_value(short_cart_same_cat3_brand_price_list, -1.0)
    short_addcart_same_cat3_brand_price_max = max_value(short_cart_same_cat3_brand_price_list, -1.0)
    short_addcart_same_cat3_brand_price_avg = get_solid_avg_price(short_cart_same_cat3_brand_price_list,-1.0)
    short_addcart_same_cat3_brand_price_variance = get_solid_variance_price(short_cart_same_cat3_brand_price_list, short_addcart_same_cat3_brand_price_avg, -1.0)
    rt_addcart_same_cat3_brand_price_min = min_value(rt_cart_same_cat3_brand_price_list, -1.0)
    rt_addcart_same_cat3_brand_price_max = max_value(rt_cart_same_cat3_brand_price_list, -1.0)
    rt_addcart_same_cat3_brand_price_avg = get_solid_avg_price(rt_cart_same_cat3_brand_price_list,-1.0)
    rt_addcart_same_cat3_brand_price_variance = get_solid_variance_price(rt_cart_same_cat3_brand_price_list, rt_addcart_same_cat3_brand_price_avg, -1.0)
    middle_order_same_cat3_brand_price_min = min_value(middle_order_same_cat3_brand_price_list, -1.0)
    middle_order_same_cat3_brand_price_max = max_value(middle_order_same_cat3_brand_price_list, -1.0)
    middle_order_same_cat3_brand_price_avg = get_solid_avg_price(middle_order_same_cat3_brand_price_list,-1.0)
    middle_order_same_cat3_brand_price_variance = get_solid_variance_price(middle_order_same_cat3_brand_price_list, middle_order_same_cat3_brand_price_avg, -1.0)
    short_order_same_cat3_brand_price_min = min_value(short_order_same_cat3_brand_price_list, -1.0)
    short_order_same_cat3_brand_price_max = max_value(short_order_same_cat3_brand_price_list, -1.0)
    short_order_same_cat3_brand_price_avg = get_solid_avg_price(short_order_same_cat3_brand_price_list,-1.0)
    short_order_same_cat3_brand_price_variance = get_solid_variance_price(short_order_same_cat3_brand_price_list, short_order_same_cat3_brand_price_avg, -1.0)
    rt_order_same_cat3_brand_price_min = min_value(rt_order_same_cat3_brand_price_list, -1.0)
    rt_order_same_cat3_brand_price_max = max_value(rt_order_same_cat3_brand_price_list, -1.0)
    rt_order_same_cat3_brand_price_avg = get_solid_avg_price(rt_order_same_cat3_brand_price_list, -1.0)
    rt_order_same_cat3_brand_price_variance = get_solid_variance_price(rt_order_same_cat3_brand_price_list, rt_order_same_cat3_brand_price_avg, -1.0)
    # qp_cat3_max = qp.query_process_result.cat3[0]
    # cat3_level_map = {314:[38.30,46.00,53.00,60.00,68.00,79.00,93.61,114.00,164.00],372:[129.00,187.00,238.00,289.00,360.00,458.00,605.00,898.00,1588.00],}
    # price_bucket = cat3_level_map.get(qp_cat3_max,[47.61, 74.00, 99.00, 129.00, 161.00, 208.00, 279.00, 379.00, 592.20])
    price_bucket = query_price.query_cat3_30_quantile
    price_variance_bucket = [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2.0,2.5,3,4,5,6,7,8,9,10]
    price_level_cnt_bucket = [0, 3, 5, 8, 10, 15, 20, 30, 50, 100]
    rt_price_level_cnt_bucket = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20]
    # 转化点击
    a1 = short_click_same_cat3_price_list
    a2 = middle_click_same_cat3_price_list
    a3 = rt_click_same_cat3_price_list
    a4 = short_click_same_cat3_brand_price_list
    a5 = middle_click_same_cat3_brand_price_list
    a6 = rt_click_same_cat3_brand_price_list
    alist1,alist2,alist3,alist4,alist5,alist6 = F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50)
    alist1_,alist2_,alist3_,alist4_,alist5_,alist6_ = I32List.variable(size=50),I32List.variable(size=50),I32List.variable(size=50),I32List.variable(size=50),I32List.variable(size=50),I32List.variable(size=50)
    b1 = loop(a1, lambda i: logical_and(i < 50, i < a1.size()), lambda i: alist1.append(get_ratio_and_norm_user(a1[i])))
    b2 = loop(a2, lambda i: logical_and(i < 50, i < a2.size()), lambda i: alist2.append(get_ratio_and_norm_user(a2[i])))
    b3 = loop(a3, lambda i: logical_and(i < 50, i < a3.size()), lambda i: alist3.append(get_ratio_and_norm_user(a3[i])))
    b4 = loop(a4, lambda i: logical_and(i < 50, i < a4.size()), lambda i: alist4.append(get_ratio_and_norm_user(a4[i])))
    b5 = loop(a5, lambda i: logical_and(i < 50, i < a5.size()), lambda i: alist5.append(get_ratio_and_norm_user(a5[i])))
    b6 = loop(a6, lambda i: logical_and(i < 50, i < a6.size()), lambda i: alist6.append(get_ratio_and_norm_user(a6[i])))
    c1 = loop(a1, lambda i: logical_and(i < 50, i < a1.size()),lambda i: alist1_.append(segment(a1[i], price_bucket, start=-1)))
    c2 = loop(a2, lambda i: logical_and(i < 50, i < a2.size()),lambda i: alist2_.append(segment(a2[i], price_bucket, start=-1)))
    c3 = loop(a3, lambda i: logical_and(i < 50, i < a3.size()),lambda i: alist3_.append(segment(a3[i], price_bucket, start=-1)))
    c4 = loop(a4, lambda i: logical_and(i < 50, i < a4.size()),lambda i: alist4_.append(segment(a4[i], price_bucket, start=-1)))
    c5 = loop(a5, lambda i: logical_and(i < 50, i < a5.size()),lambda i: alist5_.append(segment(a5[i], price_bucket, start=-1)))
    c6 = loop(a6, lambda i: logical_and(i < 50, i < a6.size()),lambda i: alist6_.append(segment(a6[i], price_bucket, start=-1)))
    # 转化加购
    # aa1 = short_addcart_same_cat3_price_list.padding(F32.constant(0.0), 50)
    aa1 = short_addcart_same_cat3_price_list
    aa2 = short_cart_same_cat3_brand_price_list
    aa3 = middle_addcart_same_cat3_price_list
    aa4 = middle_cart_same_cat3_brand_price_list
    aa5 = rt_addcart_same_cat3_price_list
    aa6 = rt_cart_same_cat3_brand_price_list
    aalist1, aalist2, aalist3, aalist4, aalist5, aalist6 = F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    aalist1_, aalist2_, aalist3_, aalist4_, aalist5_, aalist6_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    bb1 = loop(aa1, lambda i: logical_and(i < 50, i < aa1.size()),lambda i: aalist1.append(get_ratio_and_norm_user(aa1[i])))
    bb2 = loop(aa2, lambda i: logical_and(i < 50, i < aa2.size()),lambda i: aalist2.append(get_ratio_and_norm_user(aa2[i])))
    bb3 = loop(aa3, lambda i: logical_and(i < 50, i < aa3.size()),lambda i: aalist3.append(get_ratio_and_norm_user(aa3[i])))
    bb4 = loop(aa4, lambda i: logical_and(i < 50, i < aa4.size()),lambda i: aalist4.append(get_ratio_and_norm_user(aa4[i])))
    bb5 = loop(aa5, lambda i: logical_and(i < 50, i < aa5.size()),lambda i: aalist5.append(get_ratio_and_norm_user(aa5[i])))
    bb6 = loop(aa6, lambda i: logical_and(i < 50, i < aa6.size()),lambda i: aalist6.append(get_ratio_and_norm_user(aa6[i])))
    cc1 = loop(aa1, lambda i: logical_and(i < 50, i < aa1.size()),lambda i: aalist1_.append(segment(aa1[i], price_bucket, start=-1)))
    cc2 = loop(aa2, lambda i: logical_and(i < 50, i < aa2.size()),lambda i: aalist2_.append(segment(aa2[i], price_bucket, start=-1)))
    cc3 = loop(aa3, lambda i: logical_and(i < 50, i < aa3.size()),lambda i: aalist3_.append(segment(aa3[i], price_bucket, start=-1)))
    cc4 = loop(aa4, lambda i: logical_and(i < 50, i < aa4.size()),lambda i: aalist4_.append(segment(aa4[i], price_bucket, start=-1)))
    cc5 = loop(aa5, lambda i: logical_and(i < 50, i < aa5.size()),lambda i: aalist5_.append(segment(aa5[i], price_bucket, start=-1)))
    cc6 = loop(aa6, lambda i: logical_and(i < 50, i < aa6.size()),lambda i: aalist6_.append(segment(aa6[i], price_bucket, start=-1)))
    # 转化成交
    aaa1 = short_order_same_cat3_price_list
    aaa2 = middle_order_same_cat3_price_list
    aaa3 = rt_order_same_cat3_price_list
    aaa4 = short_order_same_cat3_brand_price_list
    aaa5 = middle_order_same_cat3_brand_price_list
    aaa6 = rt_order_same_cat3_brand_price_list
    aaalist1, aaalist2, aaalist3, aaalist4, aaalist5, aaalist6 = F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    aaalist1_, aaalist2_, aaalist3_, aaalist4_, aaalist5_, aaalist6_ = I32List.variable(size=50),I32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    bbb1 = loop(aaa1, lambda i: logical_and(i < 50, i < aaa1.size()),lambda i: aaalist1.append(get_ratio_and_norm_user(aaa1[i])))
    bbb2 = loop(aaa2, lambda i: logical_and(i < 50, i < aaa2.size()),lambda i: aaalist2.append(get_ratio_and_norm_user(aaa2[i])))
    bbb3 = loop(aaa3, lambda i: logical_and(i < 50, i < aaa3.size()),lambda i: aaalist3.append(get_ratio_and_norm_user(aaa3[i])))
    bbb4 = loop(aaa4, lambda i: logical_and(i < 50, i < aaa4.size()),lambda i: aaalist4.append(get_ratio_and_norm_user(aaa4[i])))
    bbb5 = loop(aaa5, lambda i: logical_and(i < 50, i < aaa5.size()),lambda i: aaalist5.append(get_ratio_and_norm_user(aaa5[i])))
    bbb6 = loop(aaa6, lambda i: logical_and(i < 50, i < aaa6.size()),lambda i: aaalist6.append(get_ratio_and_norm_user(aaa6[i])))
    ccc1 = loop(aaa1, lambda i: logical_and(i < 50, i < aaa1.size()),lambda i: aaalist1_.append(segment(aaa1[i], price_bucket, start=-1)))
    ccc2 = loop(aaa2, lambda i: logical_and(i < 50, i < aaa2.size()),lambda i: aaalist2_.append(segment(aaa2[i], price_bucket, start=-1)))
    ccc3 = loop(aaa3, lambda i: logical_and(i < 50, i < aaa3.size()),lambda i: aaalist3_.append(segment(aaa3[i], price_bucket, start=-1)))
    ccc4 = loop(aaa4, lambda i: logical_and(i < 50, i < aaa4.size()),lambda i: aaalist4_.append(segment(aaa4[i], price_bucket, start=-1)))
    ccc5 = loop(aaa5, lambda i: logical_and(i < 50, i < aaa5.size()),lambda i: aaalist5_.append(segment(aaa5[i], price_bucket, start=-1)))
    ccc6 = loop(aaa6, lambda i: logical_and(i < 50, i < aaa6.size()),lambda i: aaalist6_.append(segment(aaa6[i], price_bucket, start=-1)))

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
        # "rt0108_dense_seq_same_cat3_short_click_price": short_click_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_middle_click_price": middle_click_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_rt_click_price": rt_click_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_short_addcart_price": short_addcart_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_middle_addcart_price": middle_addcart_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_rt_addcart_price": rt_addcart_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_short_order_price": short_order_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_middle_order_price": middle_order_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_rt_order_price": rt_order_same_cat3_price_list,
        # "rt0108_dense_seq_same_cat3_brand_short_click_price": short_click_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_rt_click_price": rt_click_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_middle_click_price": middle_click_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_short_addcart_price": short_cart_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_rt_addcart_price": rt_cart_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_middle_addcart_price": middle_cart_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_short_order_price": short_order_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_rt_order_price": rt_order_same_cat3_brand_price_list,
        # "rt0108_dense_seq_same_cat3_brand_middle_order_price": middle_order_same_cat3_brand_price_list,
        # "rt0108_sparse_a1": sparse(short_click_same_cat3_price_list[0],col_id=600),
        # "rt0108_sparse_a2": sparse(middle_click_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a3": sparse(rt_click_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a4": sparse(short_addcart_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a5": sparse(middle_addcart_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a6": sparse(rt_addcart_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a7": sparse(short_order_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a8": sparse(middle_order_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a9": sparse(rt_order_same_cat3_price_list[0], col_id=600),
        # "rt0108_sparse_a10": sparse(short_click_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a11": sparse(rt_click_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a12": sparse(middle_click_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a13": sparse(short_cart_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a14": sparse(rt_cart_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a15": sparse(middle_cart_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a16": sparse(short_order_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a17": sparse(rt_order_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_sparse_a18": sparse(middle_order_same_cat3_brand_price_list[0], col_id=600),
        # "rt0108_dense_aa1": cast(segment(short_click_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa2": cast(segment(middle_click_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa3": cast(segment(rt_click_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa4": cast(segment(short_addcart_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa5": cast(segment(middle_addcart_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa6": cast(segment(rt_addcart_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa7": cast(segment(short_order_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa8": cast(segment(middle_order_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa9": cast(segment(rt_order_same_cat3_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa10": cast(segment(short_click_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa11": cast(segment(rt_click_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa12": cast(segment(middle_click_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa13": cast(segment(short_cart_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa14": cast(segment(rt_cart_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa15": cast(segment(middle_cart_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa16": cast(segment(short_order_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa17": cast(segment(rt_order_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # "rt0108_dense_aa18": cast(segment(middle_order_same_cat3_brand_price_list[0], price_bucket, start=-1), F32),
        # # "rt0108_sparse_aa1": sparse(segment(short_click_same_cat3_price_list[0],price_bucket,start=-1),col_id=601),
        # # "rt0108_sparse_aa2": sparse(segment(middle_click_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa3": sparse(segment(rt_click_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa4": sparse(segment(short_addcart_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa5": sparse(segment(middle_addcart_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa6": sparse(segment(rt_addcart_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa7": sparse(segment(short_order_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa8": sparse(segment(middle_order_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa9": sparse(segment(rt_order_same_cat3_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa10": sparse(segment(short_click_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa11": sparse(segment(rt_click_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa12": sparse(segment(middle_click_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa13": sparse(segment(short_cart_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa14": sparse(segment(rt_cart_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa15": sparse(segment(middle_cart_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa16": sparse(segment(short_order_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa17": sparse(segment(rt_order_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # # "rt0108_sparse_aa18": sparse(segment(middle_order_same_cat3_brand_price_list[0], price_bucket, start=-1),col_id=601),
        # "rt0108_dense_seq_b1":b1,"rt0108_dense_seq_b2":b2,"rt0108_dense_seq_b3":b3,"rt0108_dense_seq_b4":b4,"rt0108_dense_seq_b5":b5,"rt0108_dense_seq_b6":b6,
        # "rt0108_sparse_seq_c1": sparse_seq(c1,col_id=601),"rt0108_sparse_seq_c2": sparse_seq(c2,col_id=601),"rt0108_sparse_seq_c3": sparse_seq(c3,col_id=601),"rt0108_sparse_seq_c4": sparse_seq(c4,col_id=601),"rt0108_sparse_seq_c5": sparse_seq(c5,col_id=601),"rt0108_sparse_seq_c6": sparse_seq(c6,col_id=601),
        # "rt0108_dense_seq_bb1": bb1,"rt0108_dense_seq_bb2": bb2,"rt0108_dense_seq_bb3": bb3,"rt0108_dense_seq_bb4": bb4,"rt0108_dense_seq_bb5": bb5,"rt0108_dense_seq_bb6": bb6,
        # "rt0108_sparse_seq_cc1": sparse_seq(cc1, col_id=601), "rt0108_sparse_seq_cc2": sparse_seq(cc2, col_id=601),"rt0108_sparse_seq_cc3": sparse_seq(cc3, col_id=601), "rt0108_sparse_seq_cc4": sparse_seq(cc4, col_id=601),"rt0108_sparse_seq_cc5": sparse_seq(cc5, col_id=601), "rt0108_sparse_seq_cc6": sparse_seq(cc6, col_id=601),
        # "rt0108_dense_seq_bbb1": bbb1,"rt0108_dense_seq_bbb2": bbb2,"rt0108_dense_seq_bbb3": bbb3,"rt0108_dense_seq_bbb4": bbb4,"rt0108_dense_seq_bbb5": bbb5,"rt0108_dense_seq_bbb6": bbb6,
        # "rt0108_sparse_seq_ccc1": sparse_seq(ccc1, col_id=601), "rt0108_sparse_seq_ccc2": sparse_seq(ccc2, col_id=601),"rt0108_sparse_seq_ccc3": sparse_seq(ccc3, col_id=601), "rt0108_sparse_seq_ccc4": sparse_seq(ccc4, col_id=601),"rt0108_sparse_seq_ccc5": sparse_seq(ccc5, col_id=601), "rt0108_sparse_seq_ccc6": sparse_seq(ccc6, col_id=601),
        # "rt0108_dense_rt_click_same_cat3_price_min":rt_click_same_cat3_price_min,
        # "rt0108_dense_rt_click_same_cat3_price_max":rt_click_same_cat3_price_max,
        # "rt0108_dense_rt_click_same_cat3_price_avg":rt_click_same_cat3_price_avg,
        # "rt0108_dense_rt_click_same_cat3_price_variance":rt_click_same_cat3_price_variance/rt_click_same_cat3_price_avg,
        # "rt0108_sparse_rt_click_same_cat3_price_min":sparse(segment(rt_click_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_click_same_cat3_price_max":sparse(segment(rt_click_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_click_same_cat3_price_avg":sparse(segment(rt_click_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_click_same_cat3_price_variance":sparse(segment(rt_click_same_cat3_price_variance/rt_click_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_short_click_same_cat3_price_min":short_click_same_cat3_price_min,
        # "rt0108_dense_short_click_same_cat3_price_max":short_click_same_cat3_price_max,
        # "rt0108_dense_short_click_same_cat3_price_avg":short_click_same_cat3_price_avg,
        # "rt0108_dense_short_click_same_cat3_price_variance":short_click_same_cat3_price_variance/short_click_same_cat3_price_avg,
        # "rt0108_sparse_short_click_same_cat3_price_min":sparse(segment(short_click_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_click_same_cat3_price_max":sparse(segment(short_click_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_click_same_cat3_price_avg":sparse(segment(short_click_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_click_same_cat3_price_variance":sparse(segment(short_click_same_cat3_price_variance/short_click_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_middle_click_same_cat3_price_min":middle_click_same_cat3_price_min,
        # "rt0108_dense_middle_click_same_cat3_price_max":middle_click_same_cat3_price_max,
        # "rt0108_dense_middle_click_same_cat3_price_avg":middle_click_same_cat3_price_avg,
        # "rt0108_dense_middle_click_same_cat3_price_variance":middle_click_same_cat3_price_variance/middle_click_same_cat3_price_avg,
        # "rt0108_sparse_middle_click_same_cat3_price_min":sparse(segment(middle_click_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_click_same_cat3_price_max":sparse(segment(middle_click_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_click_same_cat3_price_avg":sparse(segment(middle_click_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_click_same_cat3_price_variance":sparse(segment(middle_click_same_cat3_price_variance/middle_click_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_middle_addcart_same_cat3_price_min":middle_addcart_same_cat3_price_min,
        # "rt0108_dense_middle_addcart_same_cat3_price_max":middle_addcart_same_cat3_price_max,
        # "rt0108_dense_middle_addcart_same_cat3_price_avg":middle_addcart_same_cat3_price_avg,
        # "rt0108_dense_middle_addcart_same_cat3_price_variance":middle_addcart_same_cat3_price_variance/middle_addcart_same_cat3_price_avg,
        # "rt0108_sparse_middle_addcart_same_cat3_price_min":sparse(segment(middle_addcart_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_addcart_same_cat3_price_max":sparse(segment(middle_addcart_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_addcart_same_cat3_price_avg":sparse(segment(middle_addcart_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_addcart_same_cat3_price_variance":sparse(segment(middle_addcart_same_cat3_price_variance/middle_addcart_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_short_addcart_same_cat3_price_min":short_addcart_same_cat3_price_min,
        # "rt0108_dense_short_addcart_same_cat3_price_max":short_addcart_same_cat3_price_max,
        # "rt0108_dense_short_addcart_same_cat3_price_avg":short_addcart_same_cat3_price_avg,
        # "rt0108_dense_short_addcart_same_cat3_price_variance":short_addcart_same_cat3_price_variance/short_addcart_same_cat3_price_avg,
        # "rt0108_sparse_short_addcart_same_cat3_price_min":sparse(segment(short_addcart_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_addcart_same_cat3_price_max":sparse(segment(short_addcart_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_addcart_same_cat3_price_avg":sparse(segment(short_addcart_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_addcart_same_cat3_price_variance":sparse(segment(short_addcart_same_cat3_price_variance/short_addcart_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_rt_addcart_same_cat3_price_min":rt_addcart_same_cat3_price_min,
        # "rt0108_dense_rt_addcart_same_cat3_price_max":rt_addcart_same_cat3_price_max,
        # "rt0108_dense_rt_addcart_same_cat3_price_avg":rt_addcart_same_cat3_price_avg,
        # "rt0108_dense_rt_addcart_same_cat3_price_variance":rt_addcart_same_cat3_price_variance/rt_addcart_same_cat3_price_avg,
        # "rt0108_sparse_rt_addcart_same_cat3_price_min":sparse(segment(rt_addcart_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_addcart_same_cat3_price_max":sparse(segment(rt_addcart_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_addcart_same_cat3_price_avg":sparse(segment(rt_addcart_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_addcart_same_cat3_price_variance":sparse(segment(rt_addcart_same_cat3_price_variance/rt_addcart_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_middle_order_same_cat3_price_min":middle_order_same_cat3_price_min,
        # "rt0108_dense_middle_order_same_cat3_price_max":middle_order_same_cat3_price_max,
        # "rt0108_dense_middle_order_same_cat3_price_avg":middle_order_same_cat3_price_avg,
        # "rt0108_dense_middle_order_same_cat3_price_variance":middle_order_same_cat3_price_variance/middle_order_same_cat3_price_avg,
        # "rt0108_sparse_middle_order_same_cat3_price_min":sparse(segment(middle_order_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_order_same_cat3_price_max":sparse(segment(middle_order_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_order_same_cat3_price_avg":sparse(segment(middle_order_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_order_same_cat3_price_variance":sparse(segment(middle_order_same_cat3_price_variance/middle_order_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_short_order_same_cat3_price_min":short_order_same_cat3_price_min,
        # "rt0108_dense_short_order_same_cat3_price_max":short_order_same_cat3_price_max,
        # "rt0108_dense_short_order_same_cat3_price_avg":short_order_same_cat3_price_avg,
        # "rt0108_dense_short_order_same_cat3_price_variance":short_order_same_cat3_price_variance/short_order_same_cat3_price_avg,
        # "rt0108_sparse_short_order_same_cat3_price_min":sparse(segment(short_order_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_order_same_cat3_price_max":sparse(segment(short_order_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_order_same_cat3_price_avg":sparse(segment(short_order_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_order_same_cat3_price_variance":sparse(segment(short_order_same_cat3_price_variance/short_order_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_rt_order_same_cat3_price_min":rt_order_same_cat3_price_min,
        # "rt0108_dense_rt_order_same_cat3_price_max":rt_order_same_cat3_price_max,
        # "rt0108_dense_rt_order_same_cat3_price_avg":rt_order_same_cat3_price_avg,
        # "rt0108_dense_rt_order_same_cat3_price_variance":rt_order_same_cat3_price_variance/rt_order_same_cat3_price_avg,
        # "rt0108_sparse_rt_order_same_cat3_price_min":sparse(segment(rt_order_same_cat3_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_order_same_cat3_price_max":sparse(segment(rt_order_same_cat3_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_order_same_cat3_price_avg":sparse(segment(rt_order_same_cat3_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_order_same_cat3_price_variance":sparse(segment(rt_order_same_cat3_price_variance/rt_order_same_cat3_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_rt_click_same_cat3_brand_price_min": rt_click_same_cat3_brand_price_min,
        # "rt0108_dense_rt_click_same_cat3_brand_price_max": rt_click_same_cat3_brand_price_max,
        # "rt0108_dense_rt_click_same_cat3_brand_price_avg": rt_click_same_cat3_brand_price_avg,
        # "rt0108_dense_rt_click_same_cat3_brand_price_variance": rt_click_same_cat3_brand_price_variance/rt_click_same_cat3_brand_price_avg,
        # "rt0108_sparse_rt_click_same_cat3_brand_price_min":sparse(segment(rt_click_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_click_same_cat3_brand_price_max":sparse(segment(rt_click_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_click_same_cat3_brand_price_avg":sparse(segment(rt_click_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_click_same_cat3_brand_price_variancee":sparse(segment(rt_click_same_cat3_brand_price_variance/rt_click_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_short_click_same_cat3_brand_price_min": short_click_same_cat3_brand_price_min,
        # "rt0108_dense_dense_short_click_same_cat3_brand_price_max": short_click_same_cat3_brand_price_max,
        # "rt0108_dense_short_click_same_cat3_brand_price_avg": short_click_same_cat3_brand_price_avg,
        # "rt0108_dense_short_click_same_cat3_brand_price_variance": short_click_same_cat3_brand_price_variance/short_click_same_cat3_brand_price_avg,
        # "rt0108_sparse_short_click_same_cat3_brand_price_min":sparse(segment(short_click_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_click_same_cat3_brand_price_max":sparse(segment(short_click_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_click_same_cat3_brand_price_avg":sparse(segment(short_click_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_click_same_cat3_brand_price_variance":sparse(segment(short_click_same_cat3_brand_price_variance/short_click_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_middle_click_same_cat3_brand_price_min": middle_click_same_cat3_brand_price_min,
        # "rt0108_dense_middle_click_same_cat3_brand_price_max": middle_click_same_cat3_brand_price_max,
        # "rt0108_dense_middle_click_same_cat3_brand_price_avg": middle_click_same_cat3_brand_price_avg,
        # "rt0108_dense_middle_click_same_cat3_brand_price_variance": middle_click_same_cat3_brand_price_variance/middle_click_same_cat3_brand_price_avg,
        # "rt0108_sparse_middle_click_same_cat3_brand_price_min":sparse(segment(middle_click_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_click_same_cat3_brand_price_max":sparse(segment(middle_click_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_click_same_cat3_brand_price_avg":sparse(segment(middle_click_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_click_same_cat3_brand_price_variance":sparse(segment(middle_click_same_cat3_brand_price_variance/middle_click_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_middle_addcart_same_cat3_brand_price_min": middle_addcart_same_cat3_brand_price_min,
        # "rt0108_dense_middle_addcart_same_cat3_brand_price_max": middle_addcart_same_cat3_brand_price_max,
        # "rt0108_dense_middle_addcart_same_cat3_brand_price_avg": middle_addcart_same_cat3_brand_price_avg,
        # "rt0108_dense_middle_addcart_same_cat3_brand_price_variance": middle_addcart_same_cat3_brand_price_variance/middle_addcart_same_cat3_brand_price_avg,
        # "rt0108_sparse_middle_addcart_same_cat3_brand_price_min":sparse(segment(middle_addcart_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_addcart_same_cat3_brand_price_max":sparse(segment(middle_addcart_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_addcart_same_cat3_brand_price_avg":sparse(segment(middle_addcart_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_addcart_same_cat3_brand_price_variance":sparse(segment(middle_addcart_same_cat3_brand_price_variance/middle_addcart_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_short_addcart_same_cat3_brand_price_min": short_addcart_same_cat3_brand_price_min,
        # "rt0108_dense_short_addcart_same_cat3_brand_price_max": short_addcart_same_cat3_brand_price_max,
        # "rt0108_dense_short_addcart_same_cat3_brand_price_avg": short_addcart_same_cat3_brand_price_avg,
        # "rt0108_dense_short_addcart_same_cat3_brand_price_variance": short_addcart_same_cat3_brand_price_variance/short_addcart_same_cat3_brand_price_avg,
        # "rt0108_sparse_short_addcart_same_cat3_brand_price_min":sparse(segment(short_addcart_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_addcart_same_cat3_brand_price_max":sparse(segment(short_addcart_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_addcart_same_cat3_brand_price_avg":sparse(segment(short_addcart_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_addcart_same_cat3_brand_price_variance":sparse(segment(short_addcart_same_cat3_brand_price_variance/short_addcart_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_rt_addcart_same_cat3_brand_price_min": rt_addcart_same_cat3_brand_price_min,
        # "rt0108_dense_rt_addcart_same_cat3_brand_price_max": rt_addcart_same_cat3_brand_price_max,
        # "rt0108_dense_rt_addcart_same_cat3_brand_price_avg": rt_addcart_same_cat3_brand_price_avg,
        # "rt0108_dense_rt_addcart_same_cat3_brand_price_variance": rt_addcart_same_cat3_brand_price_variance/rt_addcart_same_cat3_brand_price_avg,
        # "rt0108_sparse_rt_addcart_same_cat3_brand_price_min":sparse(segment(rt_addcart_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_addcart_same_cat3_brand_price_max":sparse(segment(rt_addcart_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_addcart_same_cat3_brand_price_avg":sparse(segment(rt_addcart_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_addcart_same_cat3_brand_price_variance":sparse(segment(rt_addcart_same_cat3_brand_price_variance/rt_addcart_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_middle_order_same_cat3_brand_price_min": middle_order_same_cat3_brand_price_min,
        # "rt0108_dense_middle_order_same_cat3_brand_price_max": middle_order_same_cat3_brand_price_max,
        # "rt0108_dense_middle_order_same_cat3_brand_price_avg": middle_order_same_cat3_brand_price_avg,
        # "rt0108_dense_middle_order_same_cat3_brand_price_variance": middle_order_same_cat3_brand_price_variance/middle_order_same_cat3_brand_price_avg,
        # "rt0108_sparse_middle_order_same_cat3_brand_price_min":sparse(segment(middle_order_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_order_same_cat3_brand_price_max":sparse(segment(middle_order_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_order_same_cat3_brand_price_avg":sparse(segment(middle_order_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_middle_order_same_cat3_brand_price_variance":sparse(segment(middle_order_same_cat3_brand_price_variance/middle_order_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_short_order_same_cat3_brand_price_min": short_order_same_cat3_brand_price_min,
        # "rt0108_dense_short_order_same_cat3_brand_price_max": short_order_same_cat3_brand_price_max,
        # "rt0108_dense_short_order_same_cat3_brand_price_avg": short_order_same_cat3_brand_price_avg,
        # "rt0108_dense_short_order_same_cat3_brand_price_variance": short_order_same_cat3_brand_price_variance/short_order_same_cat3_brand_price_avg,
        # "rt0108_sparse_short_order_same_cat3_brand_price_min":sparse(segment(short_order_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_order_same_cat3_brand_price_max":sparse(segment(short_order_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_order_same_cat3_brand_price_avg":sparse(segment(short_order_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_short_order_same_cat3_brand_price_variance":sparse(segment(short_order_same_cat3_brand_price_variance/short_order_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # "rt0108_dense_rt_order_same_cat3_brand_price_min": rt_order_same_cat3_brand_price_min,
        # "rt0108_dense_rt_order_same_cat3_brand_price_max": rt_order_same_cat3_brand_price_max,
        # "rt0108_dense_rt_order_same_cat3_brand_price_avg": rt_order_same_cat3_brand_price_avg,
        # "rt0108_dense_rt_order_same_cat3_brand_price_variance": rt_order_same_cat3_brand_price_variance/rt_order_same_cat3_brand_price_avg,
        # "rt0108_sparse_rt_order_same_cat3_brand_price_min":sparse(segment(rt_order_same_cat3_brand_price_min,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_order_same_cat3_brand_price_max":sparse(segment(rt_order_same_cat3_brand_price_max,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_order_same_cat3_brand_price_avg":sparse(segment(rt_order_same_cat3_brand_price_avg,price_bucket,start=-1),col_id=601),
        # "rt0108_sparse_rt_order_same_cat3_brand_price_variance":sparse(segment(rt_order_same_cat3_brand_price_variance/rt_order_same_cat3_brand_price_avg,price_variance_bucket,start=-1),col_id=602),
        # # 用户同cat3下的价格段次数统计
        # "rt0108_sparse_seq_l_click_cat3_level_cnt": sparse_seq(l_click_cat3_level_cnt,603,fixed_length=50,field_func=lambda x:segment(x, price_level_cnt_bucket)),
        # "rt0108_sparse_seq_rt_click_cat3_level_cnt": sparse_seq(rt_click_cat3_level_cnt,603,fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),
        # "rt0108_sparse_seq_l_addcart_cat3_level_cnt": sparse_seq(l_addcart_cat3_level_cnt,603,fixed_length=50, field_func=lambda x: segment(x,price_level_cnt_bucket)),
        # "rt0108_sparse_seq_rt_addcart_cat3_level_cnt": sparse_seq(rt_addcart_cat3_level_cnt,603,fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),
        # "rt0108_sparse_seq_l_order_cat3_level_cnt": sparse_seq(l_order_cat3_level_cnt, 603,fixed_length=50,field_func=lambda x: segment(x,price_level_cnt_bucket)),
        # "rt0108_sparse_seq_rt_order_cat3_level_cnt": sparse_seq(rt_order_cat3_level_cnt, 603,fixed_length=50, field_func=lambda x: segment(x,rt_price_level_cnt_bucket)),
        # "rt0108_sparse_seq_l_click_cat3_brand_level_cnt": sparse_seq(l_click_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, price_level_cnt_bucket)),
        # "rt0108_sparse_seq_rt_click_cat3_brand_level_cnt": sparse_seq(rt_click_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
        # "rt0108_sparse_seq_l_addcart_cat3_brand_level_cnt": sparse_seq(l_addcart_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, price_level_cnt_bucket)),
        # "rt0108_sparse_seq_rt_addcart_cat3_brand_level_cnt": sparse_seq(rt_addcart_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
        # "rt0108_sparse_seq_l_order_cat3_brand_level_cnt": sparse_seq(l_order_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, price_level_cnt_bucket)),
        # "rt0108_sparse_seq_rt_order_cat3_brand_level_cnt": sparse_seq(rt_order_cat3_brand_level_cnt, 603, fixed_length=50,field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
        # "rt0108_sparse_quantile_90_10": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_90_25": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_90_50": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_90_75": sparse(segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_75_10": sparse(segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_75_25": sparse(segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_75_50": sparse(segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_50_10": sparse(segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_50_25": sparse(segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_25_10": sparse(segment(query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10,price_bucket, start=-1),col_id=610),
        # "rt0108_sparse_quantile_90_10_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1),col_id=611),
        # "rt0108_sparse_quantile_90_25_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_90_50_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_90_75_div": sparse(segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_75_10_div": sparse(segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_75_25_div": sparse(segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_75_50_div": sparse(segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_50_10_div": sparse(segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_50_25_div": sparse(segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_quantile_25_10_div": sparse(segment((query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=611),
        # "rt0108_sparse_cat3_quantile_90_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_90_25": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_90_50": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_90_75": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_75_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_75_25": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_75_50": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_50_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_50_25": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_25_10": sparse(qp_cat3_max,segment(query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10, price_bucket,start=-1), col_id=612),
        # "rt0108_sparse_cat3_quantile_90_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_90_25_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_90_50_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_90_75_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_75_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_75_25_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_75_50_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_50_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_50_25_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_quantile_25_10_div": sparse(qp_cat3_max,segment((query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=613),
        # "rt0108_sparse_cat3_brand_quantile_90_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_90_25": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_90_50": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_90_75": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_75_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_75_25": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_75_50": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_50_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_50_25": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_25_10": sparse(qp_cat3_max,qp_brand_max,segment(query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10, price_bucket, start=-1),col_id=614),
        # "rt0108_sparse_cat3_brand_quantile_90_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_90_25_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_90_50_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_90_75_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_75_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_75_25_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_75_50_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_50_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_50_25_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
        # "rt0108_sparse_cat3_brand_quantile_25_10_div": sparse(qp_cat3_max,qp_brand_max,segment((query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,price_variance_bucket, start=-1), col_id=615),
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
