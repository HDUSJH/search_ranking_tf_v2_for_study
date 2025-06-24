# 特征抽取库
from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType
# entity定义
from schema.userRT import UserRTSchema
from schema.context import ContextSchema
from schema.UserQueryInfoV2 import UserQueryInfoSchema as UserQueryInfoV2Schema
from schema.query_process_info import QueryProcessInfoSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.UserEntity import UserSchema
from schema.UserPrice import UserPriceSchema
from schema.QueryPrice import QueryPriceSchema
from schema.QueryAvgPrice import QueryAvgPriceSchema
# 特征处理
from features.qp_did10050 import create_qp_features
from features.query_feedback_did10002 import create_query_feedback_features
from features.user_did10060 import create_user_feautres,create_user_feautres_v2
from features.user_rt_did10063 import create_user_rt_feature
from features.context_did10049 import create_context_features
from features.user_query_rt_did10075 import create_user_query_rt
from features.user_rt_price import create_user_rt_price
from features.user_rt_0108 import create_user_rt_price0108

# 特征交叉处理
from features.qf_cross_user import qf_cross_user,qf_cross_user_v2,qf_cross_user_rt
from features.user_cross_qp_cross_qf import create_u_qp_qf
# 新建特征处理
from features.user_price_did10186 import create_user_price_feature
from features.query_avg_price_did10193 import create_query_price_feature
def mtl_price_fepie_v1(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)
    #
    qp = QueryProcessInfoSchema.entity_of(level=0, did=10050)
    create_qp_features(qp, fe)
    # qp的col_id 在101-113
    feedback = QueryFeedbackSchema.entity_of(level=0, did=10002)
    create_query_feedback_features(feedback, fe)
    # qf的col_id 在151-158
    user = UserSchema.entity_of(level=0, did=10060)
    create_user_feautres(user, fe)
    user_v2 = UserSchema.entity_of(level=0, did=10061)
    create_user_feautres_v2(user_v2, fe)
    user_rt = UserRTSchema.entity_of(level=0, did=10063)
    create_user_rt_feature(user_rt, fe)
    # user的col_id 在1-100
    context = ContextSchema.entity_of(level=0, did=10049)
    # context的col_id 在201-220
    create_context_features(context, fe)
    # 特征交叉操作
    qf_cross_user(feedback, user, fe)
    qf_cross_user_v2(feedback, user_v2, fe)
    qf_cross_user_rt(feedback, user_rt, fe)
    # qf_cross_user 的 col_id 在221-281
    create_u_qp_qf(user, qp, feedback, fe)
    # u_cross_qp_cross_qf的 col_id 在282-297
    user_query_rt_v2 = UserQueryInfoV2Schema.entity_of(level=0, did=10075)
    create_user_query_rt(user_query_rt_v2, qp, context, fe)
    # user_query_rt_v2 的 col_id 在301-331
    create_user_rt_price(user, user_v2, user_rt, context, fe)
    # 新建特征处理
    query_avg_price = QueryAvgPriceSchema.entity_of(level=0, did=10193)
    query_price = QueryPriceSchema.entity_of(level=0, did=10187)
    # col_id 在401-470
    create_query_price_feature(query_price, feedback, qp, query_avg_price, fe)
    user_price = UserPriceSchema.entity_of(level=0, did=10186)
    # col_id 在501-545
    create_user_price_feature(user_price, feedback, qp, query_avg_price, fe)
    # col_id 在600-606
    create_user_rt_price0108(user,user_v2,user_rt,context,qp,query_price,query_avg_price, fe)
    return fe

if __name__ == '__main__':
    task_name = 'mtl_price_fepie_medium'
    GenerateAgent(
        fe_nodes=[mtl_price_fepie_v1(fe_name=task_name)],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()