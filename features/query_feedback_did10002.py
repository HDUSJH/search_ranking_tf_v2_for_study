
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
            # "qf_10002_sparse_cat3": sparse(max_score_cat3_id, col_id=151),
            # "qf_10002_sparse_cat3_female": sparse(max_score_cat3_female_id, col_id=152),
            # "qf_10002_sparse_cat3_male": sparse(max_score_cat3_male_id, col_id=153),
            # "qf_10002_sparse_brandsn": sparse(max_score_brandsn, col_id=154),
            # "qf_10002_sparse_query_type": sparse(query_type, col_id=155),
            # "qf_10002_sparse_cat2": sparse(max_score_cat2_id, col_id=156),
            # "qf_10002_sparse_cat2_female": sparse(max_score_cat2_female_id, col_id=157),
            # "qf_10002_sparse_cat2_male": sparse(max_score_cat2_male_id, col_id=158),
            # 以上是特征没有精简过的版本，20250224更改
            "qf_10002_sparse_cat3": sparse(max_score_cat3_id, col_id=151),
            "qf_10002_sparse_cat3_female": sparse(max_score_cat3_female_id, col_id=152),
            "qf_10002_sparse_cat3_male": sparse(max_score_cat3_male_id, col_id=153),
            "qf_10002_sparse_query_type": sparse(query_type, col_id=155),
            "qf_10002_sparse_cat2": sparse(max_score_cat2_id, col_id=156),
            "qf_10002_sparse_cat2_female": sparse(max_score_cat2_female_id, col_id=157),
        }
    )
