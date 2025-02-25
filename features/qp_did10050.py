from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from schema.query_process_info import QueryProcessInfoSchema
from fepie.frontend.ast.primitive import *


def create_qp_features(qp: QueryProcessInfoSchema, fe: FeatureExtract):
    qp_cat3_cast = cast(qp.query_process_result.cat3[0], F32)
    qp_cate1_cast = cast(qp.query_proc_intent.cate1, F32)
    qp_cate2_cast = cast(qp.query_proc_intent.cate2, F32)
    cnt_pinleici = qp.query_process_result.ner_main_product_words.size()
    cnt_shuxingci = qp.query_process_result.ner_property_words.size()
    cnt_pinpaici = qp.query_process_result.confident_brandsns.size()
    query_ppb_flag = UI64.variable(0)
    query_ppb_flag = case_when(
        (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci == 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(1)),
              (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci == 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(2)),
              (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci > 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(3)),
              (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci > 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(4)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci == 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(5)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci == 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(6)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci > 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(7)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci > 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(8)),
        default=lambda: query_ppb_flag.set(-1),
    )
    fe.save_by_dict(
        {
            # 搜索词
            # "qp_10050_sparse_query": sparse(qp.query, col_id=101),
            # # 搜索词文本分词列表
            # "qp_10050_sparse_seq_query_seg_lst": sparse_seq(qp.query_seg_lst[:50], 102, fixed_length=50),
            # # 搜索词意图-主产品意图
            # "qp_10050_sparse_seq_main_prod": sparse_seq(qp.query_proc_intent.main_prod[:50], 103, fixed_length=50),
            # # 搜索词意图-品牌
            # "qp_10050_sparse_seq_brandsn": sparse_seq(qp.query_proc_intent.brandsn[:50], col_id=104, fixed_length=50),
            # "qp_10050_sparse_cate1": sparse(qp.query_proc_intent.cate1, col_id=105),
            # "qp_10050_sparse_cate2": sparse(qp.query_proc_intent.cate2, col_id=106),
            # "qp_10050_element_cate3_max": qp_cat3_cast,
            # "qp_10050_sparse_seq_cate3": sparse_seq(qp.query_proc_intent.cate3[:50], col_id=107, fixed_length=50),
            # # 搜索词意图-属性词列表
            # "qp_10050_sparse_seq_prop_lst": sparse_seq(qp.query_proc_intent.prop_lst[:50], col_id=108,fixed_length=50),
            # # qp理解结果-适用人群
            # "qp_10050_sparse_seq_crowd": sparse_seq(qp.query_process_result.crowd[:50], col_id=109, fixed_length=50),
            # # qp理解结果-适用性别
            # "qp_10050_sparse_seq_gender": sparse_seq(qp.query_process_result.gender[:50], col_id=110, fixed_length=50),
            # # query 统计数据-热门 goodsid 列表
            # "qp_10050_sparse_seq_hot_goods": sparse_seq(qp.query_proc_stat.hot_goodsid_lst[:50], col_id=111, fixed_length=50),
            # # query 统计数据-热门三级品类列表
            # "qp_10050_sparse_seq_hot_cate3": sparse_seq(qp.query_proc_stat.hot_cate3_lst[:50], col_id=112, fixed_length=50),
            # # query 统计数据-热门品牌列表
            # "qp_10050_sparse_seq_hot_brandsn": sparse_seq(qp.query_proc_stat.hot_brandsn_lst[:50], col_id=113, fixed_length=50),
            # 以上是特征没有精简过的版本，20250224更改
            "qp_10050_sparse_query": sparse(qp.query, col_id=101),
            "qp_10050_sparse_seq_brandsn": sparse_seq(qp.query_proc_intent.brandsn[:50], col_id=104, fixed_length=50),
            "qp_10050_element_cate3_max": qp_cat3_cast,
            "qp_10050_sparse_seq_gender": sparse_seq(qp.query_process_result.gender[:50], col_id=110, fixed_length=50),
            # 20250225添加
            "qp_10050_element_query_ppb_flag": query_ppb_flag,
            "qp_10050_cate1": qp_cate1_cast,
            "qp_10050_cate2": qp_cate2_cast,
        }
    )
