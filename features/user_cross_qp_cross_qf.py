from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryFeedback import QueryFeedbackSchema
from schema.UserEntity import UserSchema
from schema.query_process_info import QueryProcessInfoSchema


def create_u_qp_qf(user: UserSchema, qp: QueryProcessInfoSchema, feedback: QueryFeedbackSchema,fe: FeatureExtract):
    # qp_cat1 = qp.query_proc_intent.cate1
    # qp_cat3_list = qp.query_proc_intent.cate3[:50]
    qp_cat2 = user.cat2_consumption_v2.get(qp.query_proc_intent.cate2)
    qf_cat2 = user.cat2_consumption_v2.get(feedback.v6_max_score_cat2_id)
    qf_cat2f = user.cat2_consumption_v2.get(feedback.v6_max_score_cat2_id_female)
    qf_cat2m = user.cat2_consumption_v2.get(feedback.v6_max_score_cat2_id_male)
    qp_cat3 = user.cat3_consumption_v2.get(qp.query_proc_intent.cate3[0])
    qf_cat3 = user.cat3_consumption_v2.get(feedback.v3_max_score_cat3_id)
    qf_cat3f = user.cat3_consumption_v2.get(feedback.v3_max_score_cat3_id_female)
    qf_cat3m = user.cat3_consumption_v2.get(feedback.v3_max_score_cat3_id_male)
    fe.save_by_dict(
        {
            # "user_cross_qp_cross_qf_sparse_qp_cat2": sparse(segment(qp_cat2,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=282),
            # "user_cross_qp_cross_qf_sparse_qf_cat2": sparse(segment(qf_cat2,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=283),
            # "user_cross_qp_cross_qf_sparse_qf_cat2f": sparse(segment(qf_cat2f,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=284),
            # "user_cross_qp_cross_qf_sparse_qf_cat2m": sparse(segment(qf_cat2m,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=285),
            # "user_cross_qp_cross_qf_sparse_qp_cat3": sparse(segment(qp_cat3,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=286),
            # "user_cross_qp_cross_qf_sparse_qf_cat3": sparse(segment(qf_cat3,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=287),
            # "user_cross_qp_cross_qf_sparse_qf_cat3f": sparse(segment(qf_cat3f,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=288),
            # "user_cross_qp_cross_qf_sparse_qf_cat3m": sparse(segment(qf_cat3m,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1), col_id=289),
            # "user_cross_qp_cross_qf_sparse_qp_cat2_cross": sparse(qp_cat2,segment(qp_cat2,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],start=-1),col_id=290),
            # "user_cross_qp_cross_qf_sparse_qf_cat2_cross": sparse(qf_cat2, segment(qf_cat2,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5,3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=291),
            # "user_cross_qp_cross_qf_sparse_qf_cat2f_cross": sparse(qf_cat2f, segment(qf_cat2f,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=292),
            # "user_cross_qp_cross_qf_sparse_qf_cat2m_cross": sparse(qf_cat2m, segment(qf_cat2m,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=293),
            # "user_cross_qp_cross_qf_sparse_qp_cat3_cross": sparse(qp_cat3, segment(qp_cat3,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=294),
            # "user_cross_qp_cross_qf_sparse_qf_cat3_cross": sparse(qf_cat3, segment(qf_cat3,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=295),
            # "user_cross_qp_cross_qf_sparse_qf_cat3f_cross": sparse(qf_cat3f, segment(qf_cat3f,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=296),
            # "user_cross_qp_cross_qf_sparse_qf_cat3m_cross": sparse(qf_cat3m, segment(qf_cat3m,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=297),
            # 以上是特征没有精简过的版本，20250224更改
            "user_cross_qp_cross_qf_sparse_qf_cat2_cross": sparse(qf_cat2, segment(qf_cat2,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5,3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=291),
            "user_cross_qp_cross_qf_sparse_qf_cat2f_cross": sparse(qf_cat2f, segment(qf_cat2f,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=292),
            "user_cross_qp_cross_qf_sparse_qf_cat2m_cross": sparse(qf_cat2m, segment(qf_cat2m,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=293),
            "user_cross_qp_cross_qf_sparse_qf_cat3_cross": sparse(qf_cat3, segment(qf_cat3,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=295),
            "user_cross_qp_cross_qf_sparse_qf_cat3f_cross": sparse(qf_cat3f, segment(qf_cat3f,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=296),
            "user_cross_qp_cross_qf_sparse_qf_cat3m_cross": sparse(qf_cat3m, segment(qf_cat3m,[0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,3.5, 4.0, 4.5, 5.0], start=-1),col_id=297),

        }
    )