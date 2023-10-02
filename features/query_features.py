# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.primitive import F32
from fepie.frontend.ast.repeated import F32List
from fepie.frontend.ast.save import FeatureExtract

from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema


def create_query_features(qp: QPSchema, qe: QESchema, fe: FeatureExtract):
    """
    todo：1.文本特征和意图特征合并
    todo：2.性别特征和用户性别合并
    :param qp:
    :param qe:
    :param fe:
    :return:
    """
    features = dict()

    # QueryProcessInfo
    features_qp = {
        # sparse
        "sparse_query": sparse(qp.query, col_id=201),  # 搜索词
        "sparse_norm_query": sparse(qp.query_process_result.norm_query, col_id=202),  # 归一化搜索词
        "sparse_word_size": sparse(qp.query_process_result.words.size(), col_id=203),  # NER分词长度
        "sparse_encode": sparse(
            truncate(qp.query_process_result.ner_main_product_words.size(), 0, 1),
            truncate(qp.query_process_result.ner_property_words.size(), 0, 1),
            truncate(qp.query_process_result.confident_brandsns.size(), 0, 1),
            col_id=204
        ),  # query类型编码

        # sparse_seq
        "sparse_seq_qry_segs": sparse_seq(qp.query_seg_lst, col_id=205, fixed_length=20),  # query分词列表
        "sparse_seq_qry_int_main_prod": sparse_seq(qp.query_proc_intent.main_prod, col_id=206, fixed_length=20),  # 主产品意图
        "sparse_seq_qry_int_ext_prod": sparse_seq(qp.query_proc_intent.ext_prod_lst, col_id=207, fixed_length=20),  # 扩展产品意图
        "sparse_seq_qry_int_props": sparse_seq(qp.query_proc_intent.prop_lst, col_id=208, fixed_length=20),  # 属性词意图
        "sparse_seq_qry_int_brand": sparse_seq(qp.query_proc_intent.brandsn, col_id=209, fixed_length=20),  # 品牌意图

        "sparse_seq_qry_res_crowd": sparse_seq(qp.query_process_result.crowd, col_id=210, fixed_length=20),  # 适用人群
        "sparse_seq_qry_res_gender": sparse_seq(qp.query_process_result.gender, col_id=211, fixed_length=20),  # 适用性别

        "sparse_seq_qry_res_cat3": sparse_seq(qp.query_process_result.cat3, col_id=305, fixed_length=20),  # 全局反馈三级类目
        "sparse_seq_qry_res_cat3_fm": sparse_seq(qp.query_process_result.cat3_female, col_id=212, fixed_length=20),  # 女性反馈三级类目
        "sparse_seq_qry_res_cat3_m": sparse_seq(qp.query_process_result.cat3_male, col_id=213, fixed_length=20),  # 男性反馈三级类目
        "sparse_seq_qry_res_conf_brand": sparse_seq(qp.query_process_result.confident_brandsns, col_id=214, fixed_length=20),  # 置信品牌
        "sparse_seq_qry_res_color": sparse_seq(qp.query_process_result.color_words, col_id=215, fixed_length=20),  # 颜色词

        "sparse_seq_qry_res_negs": sparse_seq(qp.query_process_result.words, col_id=216, fixed_length=20),  # ner分词
        "sparse_seq_qry_res_main_prod_words": sparse_seq(qp.query_process_result.ner_main_product_words, col_id=217, fixed_length=20),  # ner主产品词
        "sparse_seq_qry_res_vice_prod_words": sparse_seq(qp.query_process_result.ner_vice_product_words, col_id=218, fixed_length=20),  # ner副产品词
        "sparse_seq_qry_res_prop_words": sparse_seq(qp.query_process_result.ner_property_words, col_id=219, fixed_length=20),  # ner属性词
    }

    # QueryExtra
    features_qe = {
        # sparse_seq
        "sparse_seq_qry_1gram": sparse_seq(qe.query_ngram.unigram_list, col_id=220, fixed_length=20),  # query 1-gram
        "sparse_seq_qry_2gram": sparse_seq(qe.query_ngram.bigram_list, col_id=221, fixed_length=20),  # query 2-gram
        "sparse_seq_qry_3gram": sparse_seq(qe.query_ngram.trigram_list, col_id=222, fixed_length=20),  # query 3-gram

        # dense_list
        "dense_seq_query_emb_bert": F32List.variable(size=300).assign(qe.query_emb.emb_bert_rel).padding(0.0),  # query BERT向量
        "dense_seq_query_emb_w2v_word": F32List.variable(size=128).assign(qe.query_emb.emb_w2v_word_mean).padding(0.0),  # query W2V向量 词粒度mean
        "dense_seq_query_emb_w2v_char": F32List.variable(size=128).assign(qe.query_emb.emb_w2v_char_mean).padding(0.0),  # query W2V向量 字粒度mean

        "dense_res_num_type": cast(qe.query_type.res_num_type, F32),
        "dense_pv_heat_type": cast(qe.query_type.pv_heat_type, F32)
    }

    features.update(features_qp)
    features.update(features_qe)
    fe.save_by_dict(features)
