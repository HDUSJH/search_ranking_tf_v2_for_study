
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryFeedback import QueryFeedbackSchema

def create_query_feedback(feedback: QueryFeedbackSchema, fe: FeatureExtract):
    # get max_score_cat3_id
    max_score_cat3_id = feedback.v3_max_score_cat3_id
    max_score_cat3_male_id = feedback.v3_max_score_cat3_id_male
    max_score_cat3_female_id = feedback.v3_max_score_cat3_id_female
    max_score_brandsn = feedback.max_score_brandsn

    fe.save_by_dict(
        {
            "sparse_111": sparse(max_score_cat3_id, col_id=111),
            # "sparse_112": sparse(max_score_cat3_female_id, col_id=112),
            # "sparse_113": sparse(max_score_cat3_male_id, col_id=113),
            "sparse_114": sparse(max_score_brandsn, col_id=114),
            # "sparse_seq_qfb_c": sparse_seq(feedback.rs_search_word_cat3_id_list, col_id=84, fixed_length=50),
            # "sparse_seq_qfb_m_c": sparse_seq(feedback.rs_search_word_cat3_id_male_list, col_id=85, fixed_length=50),
        }
    )
