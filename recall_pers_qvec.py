from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.context_features import create_context_features
from features.query_features import create_query_features
from features.user_features import create_user_features
from schema.UserEntity import UserSchema as USchema
from schema.context import ContextSchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema
from schema.userRT import UserRTSchema as URTSchema
from schema.QueryFeedback import QueryFeedbackSchema

def recall_pair() -> FeatureExtract:
    fe = FeatureExtract("fe", hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    usr = USchema.entity_of(entity_type=1, level=0)
    urt = URTSchema.entity_of(entity_type=5, level=0)
    qp = QPSchema.entity_of(entity_type=3, level=0)
    qe = QESchema.entity_of(entity_type=8, level=0)
    qf = QueryFeedbackSchema.entity_of(entity_type=7, level=0)
    context = ContextSchema.entity_of(entity_type=4, level=0)

    create_user_features(usr, urt, qp, fe)
    create_query_features(qp, qe, qf, fe)
    create_context_features(context, fe)

    return fe


GenerateAgent(
    fe_nodes=[
        recall_pair()
    ],
    idl_base="./idls",
    path="recall_pair",
    so_name="recall_pair",
).generate()
