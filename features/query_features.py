# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.primitive import UI64, F32
from fepie.frontend.ast.repeated import F32List
from fepie.frontend.ast.save import FeatureExtract

from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema
from schema.QueryFeedback import QueryFeedbackSchema


def create_query_features(qp: QPSchema, qe: QESchema, qf:QueryFeedbackSchema,fe: FeatureExtract):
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
        "sparse_201": sparse(qp.query, col_id=201),  # 搜索词, 3415429 个
        "sparse_seq_query_seg_lst": sparse_seq(qp.query_seg_lst, col_id=202, fixed_length=50),  # 182291 个
        "sparse_seq_main_prod": sparse_seq(qp.query_proc_intent.main_prod, col_id=203, fixed_length=50),  # 26501 个

        "sparse_204": sparse(qf.v2_max_score_cat3_id, col_id=204),  # 1950, query表覆盖率只有1%，样本覆盖率60%
        "sparse_205": sparse(qf.v2_max_score_cat3_id_female, col_id=205), # 1405, 覆盖率不到1%
        "sparse_206": sparse(qf.v2_max_score_cat3_id_male, col_id=206),  # 1925， query表的覆盖率10%， 样本覆盖率 60%
        "sparse_207": sparse(qf.v2_max_score_brandsn, col_id=207), # 9805， 61%
        "sparse_seq_qft_c": sparse_seq(qf.v2_rs_search_word_cat3_id_list, 103, fixed_length=50), # 总量
        "sparse_seq_qfb_m_c": sparse_seq(qf.v2_rs_search_word_cat3_id_male_list, 103, fixed_length=50),

        "sparse_211": sparse(qp.query_process_result.norm_query, col_id=211),  # 归一化搜索词, 总量 3110141
        "sparse_231": sparse(qp.query_process_result.words.size(), col_id=231),  # NER分词长度, 长度范围1~15
        "sparse_232": sparse(
            truncate(qp.query_process_result.ner_main_product_words.size(), 0, 1),
            truncate(qp.query_process_result.ner_property_words.size(), 0, 1),
            truncate(qp.query_process_result.confident_brandsns.size(), 0, 1),
            col_id=232
        ),  # query类型编码

        # sparse_seq
        "sparse_seq_qry_segs": sparse_seq(qp.query_seg_lst, col_id=201, fixed_length=20),  # query分词列表, 单天数量级189455
        "sparse_seq_qry_int_main_prod": sparse_seq(qp.query_proc_intent.main_prod, col_id=202, fixed_length=20),  # 主产品意图， 单天数据量级 26656
        "sparse_seq_qry_int_ext_prod": sparse_seq(qp.query_proc_intent.ext_prod_lst, col_id=202, fixed_length=20),  # 扩展产品意图，每天数据量级 11537
        "sparse_seq_qry_int_props": sparse_seq(qp.query_proc_intent.prop_lst, col_id=202, fixed_length=20),  # 属性词意图  176963
        "sparse_seq_qry_int_brand": sparse_seq(qp.query_proc_intent.brandsn, col_id=306, fixed_length=20),  # 品牌意图， 单天量级 12880

        "sparse_seq_qry_res_crowd": sparse_seq(qp.query_process_result.crowd, col_id=212, fixed_length=20),  # 适用人群， 单天数量 只有4种
        "sparse_seq_qry_res_gender": sparse_seq(qp.query_process_result.gender, col_id=213, fixed_length=20),  # 适用性别， 2种
        "sparse_seq_qry_res_cat3": sparse_seq(qp.query_process_result.cat3, col_id=305, fixed_length=20),  # 全局反馈三级类目
        "sparse_seq_qry_res_cat3_fm": sparse_seq(qp.query_process_result.cat3_female, col_id=305, fixed_length=20),  # 女性反馈三级类目
        "sparse_seq_qry_res_cat3_m": sparse_seq(qp.query_process_result.cat3_male, col_id=305, fixed_length=20),  # 男性反馈三级类目
        "sparse_seq_qry_res_conf_brand": sparse_seq(qp.query_process_result.confident_brandsns, col_id=306, fixed_length=20),  # 置信品牌
        "sparse_seq_qry_res_color": sparse_seq(qp.query_process_result.color_words, col_id=219, fixed_length=20),  # 颜色词， 2795

        "sparse_seq_qry_res_negs": sparse_seq(qp.query_process_result.words, col_id=201, fixed_length=20),  # ner分词， 206840
        "sparse_seq_qry_res_main_prod_words": sparse_seq(qp.query_process_result.ner_main_product_words, col_id=201, fixed_length=20),  # ner主产品词
        "sparse_seq_qry_res_vice_prod_words": sparse_seq(qp.query_process_result.ner_vice_product_words, col_id=201, fixed_length=20),  # ner副产品词
        "sparse_seq_qry_res_prop_words": sparse_seq(qp.query_process_result.ner_property_words, col_id=201, fixed_length=20),  # ner属性词
    }

    # QueryExtra
    features_qe = {
        # sparse_seq
        "sparse_seq_qry_1gram": sparse_seq(qe.query_ngram.unigram_list, col_id=233, fixed_length=20),  # query 1-gram
        "sparse_seq_qry_2gram": sparse_seq(qe.query_ngram.bigram_list, col_id=233, fixed_length=20),  # query 2-gram
        "sparse_seq_qry_3gram": sparse_seq(qe.query_ngram.trigram_list, col_id=233, fixed_length=20),  # query 3-gram

        # dense_list
        "dense_seq_251": F32List.variable(size=300).assign(qe.query_emb.emb_bert_rel).padding(0.0),  # query BERT向量
        "dense_seq_252": F32List.variable(size=128).assign(qe.query_emb.emb_w2v_word_mean).padding(0.0),  # query W2V向量 词粒度mean
        "dense_seq_254": F32List.variable(size=128).assign(qe.query_emb.emb_w2v_char_mean).padding(0.0),  # query W2V向量 字粒度mean

        "dense_result_num_type": cast(qe.query_type.res_num_type, UI64),
        "dense_pv_heat_type": cast(qe.query_type.pv_heat_type, UI64)
    }

    features.update(features_qp)
    features.update(features_qe)
    fe.save_by_dict(features)


def create_query_features_merge(qp: QPSchema, qe: QESchema, fe: FeatureExtract):
    """
    完成对
    1.文本特征和意图特征合并
    2.性别特征和用户性别合并
    :param qp:
    :param qe:
    :param fe:
    :return:
    """
    features = dict()

    # QueryProcessInfo
    features_qp = {
        # sparse
        "sparse_201": sparse(qp.query, col_id=201),  # 搜索词
        "sparse_211": sparse(qp.query_process_result.norm_query, col_id=211),  # 归一化搜索词
        "sparse_231": sparse(qp.query_process_result.words.size(), col_id=231),  # NER分词长度
        "sparse_232": sparse(
            truncate(qp.query_process_result.ner_main_product_words.size(), 0, 1),
            truncate(qp.query_process_result.ner_property_words.size(), 0, 1),
            truncate(qp.query_process_result.confident_brandsns.size(), 0, 1),
            col_id=232
        ),  # query类型编码

        # sparse_seq
        "sparse_seq_qry_segs": sparse_seq(qp.query_seg_lst, col_id=201, fixed_length=20),  # query分词列表
        "sparse_seq_qry_int_main_prod": sparse_seq(qp.query_proc_intent.main_prod, col_id=202, fixed_length=20),  # 主产品意图
        "sparse_seq_qry_int_ext_prod": sparse_seq(qp.query_proc_intent.ext_prod_lst, col_id=202, fixed_length=20),  # 扩展产品意图
        "sparse_seq_qry_int_props": sparse_seq(qp.query_proc_intent.prop_lst, col_id=202, fixed_length=20),  # 属性词意图
        "sparse_seq_qry_int_brand": sparse_seq(qp.query_proc_intent.brandsn, col_id=306, fixed_length=20),  # 品牌意图

        "sparse_seq_qry_res_crowd": sparse_seq(qp.query_process_result.crowd, col_id=212, fixed_length=20),  # 适用人群
        "sparse_seq_qry_res_gender": sparse_seq(qp.query_process_result.gender, col_id=213, fixed_length=20),  # 适用性别
        "sparse_seq_qry_res_cat3": sparse_seq(qp.query_process_result.cat3, col_id=305, fixed_length=20),  # 全局反馈三级类目
        "sparse_seq_qry_res_cat3_fm": sparse_seq(qp.query_process_result.cat3_female, col_id=305, fixed_length=20),  # 女性反馈三级类目
        "sparse_seq_qry_res_cat3_m": sparse_seq(qp.query_process_result.cat3_male, col_id=305, fixed_length=20),  # 男性反馈三级类目
        "sparse_seq_qry_res_conf_brand": sparse_seq(qp.query_process_result.confident_brandsns, col_id=306, fixed_length=20),  # 置信品牌
        "sparse_seq_qry_res_color": sparse_seq(qp.query_process_result.color_words, col_id=219, fixed_length=20),  # 颜色词

        "sparse_seq_qry_res_negs": sparse_seq(qp.query_process_result.words, col_id=201, fixed_length=20),  # ner分词
        "sparse_seq_qry_res_main_prod_words": sparse_seq(qp.query_process_result.ner_main_product_words, col_id=201, fixed_length=20),  # ner主产品词
        "sparse_seq_qry_res_vice_prod_words": sparse_seq(qp.query_process_result.ner_vice_product_words, col_id=201, fixed_length=20),  # ner副产品词
        "sparse_seq_qry_res_prop_words": sparse_seq(qp.query_process_result.ner_property_words, col_id=201, fixed_length=20),  # ner属性词
    }

    # QueryExtra
    features_qe = {
        # sparse_seq
        "sparse_seq_qry_1gram": sparse_seq(qe.query_ngram.unigram_list, col_id=233, fixed_length=20),  # query 1-gram
        "sparse_seq_qry_2gram": sparse_seq(qe.query_ngram.bigram_list, col_id=233, fixed_length=20),  # query 2-gram
        "sparse_seq_qry_3gram": sparse_seq(qe.query_ngram.trigram_list, col_id=233, fixed_length=20),  # query 3-gram

        # dense_list
        "dense_seq_251": F32List.variable(size=300).assign(qe.query_emb.emb_bert_rel).padding(0.0),  # query BERT向量
        "dense_seq_252": F32List.variable(size=128).assign(qe.query_emb.emb_w2v_word_mean).padding(0.0),  # query W2V向量 词粒度mean
        "dense_seq_254": F32List.variable(size=128).assign(qe.query_emb.emb_w2v_char_mean).padding(0.0),  # query W2V向量 字粒度mean

        "dense_result_num_type": cast(qe.query_type.res_num_type, F32),
        "dense_pv_heat_type": cast(qe.query_type.pv_heat_type, F32)
    }

    features.update(features_qp)
    features.update(features_qe)
    fe.save_by_dict(features)
