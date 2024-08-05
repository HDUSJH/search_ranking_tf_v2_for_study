from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.entity import PBMapField,PBRepeatedPrimitiveField,PBRepeatedNestedField
from fepie.frontend.ast.primitive import I32,PrimitiveVar,UI32
from typing import Callable, Type, Union
from schema.UserQueryInfoV2 import UserQueryInfoSchema as UserQueryInfoV2Schema
def zero_or_one_size(
    size: Union[PrimitiveVar, int, float, str],
):
    res = I32.variable(0)
    res = cond(size > 0, cond_true=lambda: res.set(1))
    return res
def if_intersection(query_ner_main_product_words_set, session_query_ner_main_product_words_set):
    return logical_or(
        logical_all(
            query_ner_main_product_words_set.size()+session_query_ner_main_product_words_set.size() > 0,
            intersection(query_ner_main_product_words_set, session_query_ner_main_product_words_set).size() > 0
        ),
        query_ner_main_product_words_set.size()+session_query_ner_main_product_words_set.size() == 0
    )
def get_intersection_features(
    user_seq: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    item_seq: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField]
):
    # 交集序列
    intersection_seq = intersection(user_seq, item_seq).to_list()
    # 交集长度
    intersection_size = intersection_seq.size()
    # 是否有交集
    if_intersection = zero_or_one_size(intersection_size)
    # 占比
    rate_in_item_seq = segment(
        intersection_seq.size() / item_seq.size(),
        bucket=[0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9],
        start=-1
    )
    rate_in_user_seq = segment(
       intersection_seq.size() / user_seq.size(),
       bucket=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
       start=-1
    )
    return (
        intersection_seq, intersection_size, if_intersection, rate_in_item_seq, rate_in_user_seq
    )
def ngram_2(seq):
    res = StringList.variable()
    m = UI32.variable(0)
    # 补充前后缀
    seq_add = StringList.variable()
    seq_add = seq_add.append("_")
    seq_add = seq_add.extend(seq)
    seq_add = seq_add.append("_")
    #     print("seq_add=",seq_add.run())
    #     print("seq.size=",seq.size().run())
    res, m = cond(
        seq.size() > 0,
        cond_true=lambda: loop(
            seq_add,
            lambda i: i < seq.size() + 1,
            lambda i: (
                res.append(str_join_items([seq_add[m], seq_add[m + 1]], "_")),
                accumulate(m)
            )
        )

    )
    #     print("res=",res.run())
    #     print("m=",m.run())

    return res
def ngram_3(seq):
    res = StringList.variable()
    m = UI32.variable(0)
    # 补充前后缀
    seq_add = StringList.variable()
    seq_add = seq_add.append("_")
    seq_add = seq_add.append("_")
    seq_add = seq_add.extend(seq)
    seq_add = seq_add.append("_")
    seq_add = seq_add.append("_")
    #     print("seq_add=",seq_add.run())
    #     print("seq.size=",seq.size().run())
    res, m = cond(
        seq.size() > 0,
        cond_true=lambda: loop(
            seq_add,
            lambda i: i < seq.size() + 2,
            lambda i: (
                res.append(str_join_items([seq_add[m], seq_add[m + 1], seq_add[m + 2]], "_")),
                accumulate(m)
            )
        )

    )
    return res
def sparse_comb_seqs_cross_join(
    seq1: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    seq2: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
):
    res = StringList.variable()
    res = cond(
        logical_and(seq1.size()>0, seq2.size()>0),
        cond_true = lambda : loop(
            seq1,
            lambda i : i<seq1.size(),
            lambda i : loop(
                seq2,
                lambda j : j<seq2.size(),
                lambda j : res.append(str_join_items([seq1[i], seq2[j]], "_"))
            )
        )
    )
    return res
'''
生产3种限制范围下的曝光、点击、加购 query词序列
3种限制范围分别是
1、产品词+query_cat3有交集的3个返回序列（48h内）
2、cat3有交集的3个返回序列（48h内）
3、产品词+query_cat3有交集的3个返回序列（48h内）
'''
def filter_query_seq_by_mainwords_cate3_query(
    user_query_rt_v2:UserQueryInfoV2Schema,
    qp_ner_main_product_words: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    qp_cat3: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    qp_query:Union[PrimitiveVar, int, float, str],
    context_timestamp:Union[PrimitiveVar, int, float, str]
):
    query_infos = user_query_rt_v2.query_info

    # 主产品词、cat3分别求set，是为了后续方便求交集
    qp_ner_main_product_words_set = qp_ner_main_product_words.to_set()
    qp_cat3_set = qp_cat3.to_set()

    # 1、最近48小时
    min_time = context_timestamp - 172800

    # 1、产品词+query_cat3有交集的3个返回序列（48h内）
    same_mainwords_cate3_click_seq_48h_query = StringList.variable()
    same_mainwords_cate3_addcart_seq_48h_query = StringList.variable()
    same_mainwords_cate3_exposure_seq_48h_query = StringList.variable()
    # 2、cat3有交集的3个返回序列（48h内）
    same_cat3_click_seq_48h_query = StringList.variable()
    same_cat3_addcart_seq_48h_query = StringList.variable()
    same_cat3_exposure_seq_48h_query = StringList.variable()
    # 3、mainword有交集的3个返回序列（48h内）
    same_mainword_click_seq_48h_query = StringList.variable()
    same_mainword_addcart_seq_48h_query = StringList.variable()
    same_mainword_exposure_seq_48h_query = StringList.variable()

    # ================================================== 48h内
    # 产品词+query_cat3有交集的3个返回序列（48h内）
    (same_mainwords_cate3_click_seq_48h_query, same_mainwords_cate3_addcart_seq_48h_query,
     same_mainwords_cate3_exposure_seq_48h_query
     ) = loop(
        query_infos,
        lambda i: i < query_infos.size(),
        lambda i: cond(
            logical_all(
                if_intersection(qp_ner_main_product_words_set,query_infos[i].query_process_result.ner_main_product_words.to_set()),
                if_intersection(qp_cat3_set, query_infos[i].query_process_result.cat3.to_set()),
                query_infos[i].timestamp >= min_time
            ),
            cond_true = lambda:
            (
                cond(
                    query_infos[i].click_item_info.size() > 0,
                    cond_true=lambda: same_mainwords_cate3_click_seq_48h_query.extend(query_infos[i].query_process_result.words)
                ),
                cond(
                    query_infos[i].addcart_item_info.size() > 0,
                    cond_true=lambda: same_mainwords_cate3_addcart_seq_48h_query.extend(query_infos[i].query_process_result.words)
                ),
                same_mainwords_cate3_exposure_seq_48h_query.extend(query_infos[i].query_process_result.words)
            )
        )
    )
    # 2、cat3有交集的3个返回序列（48h内）
    (same_cat3_click_seq_48h_query, same_cat3_addcart_seq_48h_query,
     same_cat3_exposure_seq_48h_query
     ) = loop(
        query_infos,
        lambda i: i < query_infos.size(),
        lambda i: cond(
            logical_all(
                if_intersection(qp_cat3_set, query_infos[i].query_process_result.cat3.to_set()),
                query_infos[i].timestamp >= min_time
            ),
            cond_true=lambda:
            (
                cond(
                    query_infos[i].click_item_info.size() > 0,
                    cond_true=lambda: same_cat3_click_seq_48h_query.extend(query_infos[i].query_process_result.words)
                ),
                cond(
                    query_infos[i].addcart_item_info.size() > 0,
                    cond_true=lambda: same_cat3_addcart_seq_48h_query.extend(query_infos[i].query_process_result.words)
                ),
                same_cat3_exposure_seq_48h_query.extend(query_infos[i].query_process_result.words)
            )
        )
    )
    # 3、mainword有交集的3个返回序列（48h内）
    (same_mainword_click_seq_48h_query, same_mainword_addcart_seq_48h_query,
     same_mainword_exposure_seq_48h_query
     ) = loop(
        query_infos,
        lambda i: i < query_infos.size(),
        lambda i: cond(
            logical_all(
                if_intersection(qp_ner_main_product_words_set, query_infos[i].query_process_result.ner_main_product_words.to_set()),
                query_infos[i].timestamp >= min_time
            ),
            cond_true=lambda:
            (
                cond(
                    query_infos[i].click_item_info.size() > 0,
                    cond_true=lambda: same_mainword_click_seq_48h_query.extend(query_infos[i].query_process_result.words)
                ),
                cond(
                    query_infos[i].addcart_item_info.size() > 0,
                    cond_true=lambda: same_mainword_addcart_seq_48h_query.extend(query_infos[i].query_process_result.words)
                ),
                same_mainword_exposure_seq_48h_query.extend(query_infos[i].query_process_result.words)
            )
        )
    )

    return (
        # 1、产品词+query_cat3有交集的3个返回序列（48h内）
        same_mainwords_cate3_click_seq_48h_query,
        same_mainwords_cate3_addcart_seq_48h_query,
        same_mainwords_cate3_exposure_seq_48h_query,
        # 2、cat3有交集的3个返回序列（48h内）
        same_cat3_click_seq_48h_query,
        same_cat3_addcart_seq_48h_query,
        same_cat3_exposure_seq_48h_query,
        # 3、mainword有交集的3个返回序列（48h内）
        same_mainword_click_seq_48h_query,
        same_mainword_addcart_seq_48h_query,
        same_mainword_exposure_seq_48h_query
    )