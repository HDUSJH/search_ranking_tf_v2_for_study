from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.context_features import create_context_features
from features.item_features import create_item_features
from features.item_neg_features import create_item_neg_features
from features.query_features import create_query_features
from features.user_features import create_user_features
from schema.ItemEntity import ItemSchema as ISchema
from schema.UserEntity import UserSchema as USchema
from schema.context import ContextSchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema
from schema.userRT import UserRTSchema as URTSchema
from schema.search_item_statistic import SearchItemStaSchema


def recall_pair() -> FeatureExtract:
    fe = FeatureExtract("fe", hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    usr = USchema.entity_of(entity_type=1, level=0)
    urt = URTSchema.entity_of(entity_type=5, level=0)
    qp = QPSchema.entity_of(entity_type=3, level=0)
    qe = QESchema.entity_of(entity_type=8, level=0)
    context = ContextSchema.entity_of(entity_type=4, level=0)
    item = ISchema.entity_of(entity_type=2, level=1)
    qf = QueryFeedbackSchema.entity_of(entity_type=7, level=0)
    item_ext = IESchema.entity_of(entity_type=9, level=1)
    item_neg = ISchema.entity_of(entity_type=10, level=1)
    item_ext_neg = IESchema.entity_of(entity_type=11, level=1)
    item_statistic = SearchItemStaSchema.entity_of(entity_type=20, level=1)
    item_statistic_neg = SearchItemStaSchema.entity_of(entity_type=21, level=1)

    create_user_features(usr, urt, qp, fe)
    create_query_features(qp, qe, qf, fe)  # qp: QPSchema, qe: QESchema, qf:QueryFeedbackSchema,fe: FeatureExtract
    create_context_features(context, fe)
    create_item_features(item, item_ext, item_statistic, fe)  # item: ISchema, item_rt: ItemRTSchema, item_ext: IESchema, item_stat: SearchItemStaSchema, fe: FeatureExtract
    create_item_neg_features(item_neg, item_ext_neg, item_statistic_neg, fe)

    return fe


GenerateAgent(
    fe_nodes=[
        recall_pair()
    ],
    idl_base="./idls",
    path="recall_pair",
    so_name="recall_pair",
).generate()
