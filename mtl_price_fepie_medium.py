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
from features.user_did10060 import create_user_feautres
from features.user_price_0623 import create_user_price0623
from features.context_did10049 import create_context_features
from features.query_avg_price_did10193 import create_query_avg_price_feature
def mtl_price_fepie_v1(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)
    user = UserSchema.entity_of(level=0, did=10060)
    # user的col_id 在1-100
    create_user_feautres(user, fe)
    # qp的col_id 在101-113
    qp = QueryProcessInfoSchema.entity_of(level=0, did=10050)
    create_qp_features(qp, fe)
    # qf的col_id 在151-158
    feedback = QueryFeedbackSchema.entity_of(level=0, did=10002)
    create_query_feedback_features(feedback, fe)
    # context的col_id 在201-220
    context = ContextSchema.entity_of(level=0, did=10049)
    create_context_features(context, fe)
    # 统计值分位数，dense值
    query_avg_price = QueryAvgPriceSchema.entity_of(level=0, did=10193)
    create_query_avg_price_feature(query_avg_price, fe)
    # 用户行为序列（价格特征）
    user_10061 = UserSchema.entity_of(level=0, did=10061)
    user_rt = UserRTSchema.entity_of(level=0, did=10063)
    create_user_price0623(user_10061,user_rt,context,feedback,qp,query_avg_price,fe)

    return fe

if __name__ == '__main__':
    task_name = 'mtl_price_fepie_medium'
    GenerateAgent(
        fe_nodes=[mtl_price_fepie_v1(fe_name=task_name)],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()