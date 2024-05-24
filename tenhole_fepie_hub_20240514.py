#特征抽取库
from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType
#entity定义
from schema.userRT import UserRTSchema
from schema.UserEntity import UserSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.suggest_query import SuggestQuerySchema
from schema.context import ContextSchema
from schema.ItemEntitySearch import ItemSchema
from schema.ItemRT import ItemRTSchema
from schema.UserQueryInfoV2 import UserQueryInfoSchema as UserQueryInfoV2Schema
#特征处理

from features.user_features_20240514 import create_user_feautres
from features.user_rt_features_20240514 import create_user_rt_feature
from features.query_feedback_features_20240514 import create_query_feedback
from features.suggest_query_20240514 import create_suggest_query_features
from features.context_20240514 import create_context_features
from features.item_features_20240514 import create_item_features
from features.item_rt_features_20240514 import create_item_rt_features
from features.user_cross_20240514 import (
    create_user_cross_query_feedback,create_user_rt_cross_query_feedback,
    create_user_cross_suggest_query,create_user_rt_cross_suggest_query
)
def tenhole_fepie_v1(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)
    #entity使用
    # user = UserSchema.entity_of(level=0, did=10000)
    user = UserSchema.entity_of(level=0, did=10060)
    # user_v2 = UserSchema.entity_of(level=0, did=10061)
    context = ContextSchema.entity_of(level=0, did=10049)
    # user_query_rt_v2 = UserQueryInfoV2Schema.entity_of(level=0, did=10075)
    # feedback = QueryFeedbackSchema.entity_of(level=1, did=10002)
    # query = SuggestQuerySchema.entity_of(level=1, did=10006)
    #20240524 change entity
    feedback = QueryFeedbackSchema.entity_of(level=1, did=10121)
    query = SuggestQuerySchema.entity_of(level=1, did=10122)
    item_rt = ItemRTSchema.entity_of(level=1, did=10068)
    item = ItemSchema.entity_of(level=1, did=10078)
    #特征操作
    #sparse_1到sparse_36+sparse_seq_user_qry+sparse_seq_prefer_sellpoint+sparse_seq_prefer_style
    create_user_feautres(user, fe)
    #sparse_201到sparse_211
    create_context_features(context, fe)
    #sparse_111和sparse_114
    create_query_feedback(feedback, fe)
    #sparse_4XX
    create_suggest_query_features(query, fe)
    #有3XX,6XX,8XX
    create_item_features(item, fe)
    create_item_rt_features(item_rt, item, fe)
    #特征交叉操作
    # create_user_cross_query_feedback(feedback, user, fe)
    # create_user_cross_suggest_query(query, user, fe)
    #返回抽取器
    return fe

if __name__ == '__main__':
    task_name = 'tenhole_fepie_hub_20240514'
    GenerateAgent(
        fe_nodes=[tenhole_fepie_v1(fe_name=task_name)],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()