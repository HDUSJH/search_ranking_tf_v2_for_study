
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryFeedback import QueryFeedbackSchema

def create_query_feedback_features(feedback: QueryFeedbackSchema, fe: FeatureExtract):
    # 类目反馈最大分类目
    max_score_cat3_id = feedback.v3_max_score_cat3_id
    # 类目反馈（男性）最大分类目
    max_score_cat3_male_id = feedback.v3_max_score_cat3_id_male
    # 类目反馈（女性）最大分类目
    max_score_cat3_female_id = feedback.v3_max_score_cat3_id_female
    # 品牌
    max_score_brandsn = feedback.max_score_brandsn
    # uint32 query类型，1-高频，0-低频
    query_type = feedback.query_type
    # 类目反馈最大分二级类目
    max_score_cat2_id = feedback.v6_max_score_cat2_id
    # 类目反馈最大分二级类目女
    max_score_cat2_female_id = feedback.v6_max_score_cat2_id_female
    # 类目反馈最大分二级类目男
    max_score_cat2_male_id = feedback.v6_max_score_cat2_id_male

    fe.save_by_dict(
        {
            "sparse_10002_cat3": sparse(max_score_cat3_id, col_id=151),
            "sparse_10002_cat3_female": sparse(max_score_cat3_female_id, col_id=152),
            "sparse_10002_cat3_male": sparse(max_score_cat3_male_id, col_id=153),
            "sparse_10002_brandsn": sparse(max_score_brandsn, col_id=154),
            "sparse_10002_query_type": sparse(query_type, col_id=155),
            "sparse_10002_cat2": sparse(max_score_cat2_id, col_id=156),
            "sparse_10002_cat2_female": sparse(max_score_cat2_female_id, col_id=157),
            "sparse_10002_cat2_male": sparse(max_score_cat2_male_id, col_id=158),
            # "sparse_seq_qfb_c": sparse_seq(feedback.rs_search_word_cat3_id_list, col_id=84, fixed_length=50),
            # "sparse_seq_qfb_m_c": sparse_seq(feedback.rs_search_word_cat3_id_male_list, col_id=85, fixed_length=50),
        }
    )
