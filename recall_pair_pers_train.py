from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType
from fepie.backend.generate_agent import GenerateAgent

from features.user_features import create_user_features
from features.query_features import create_query_features
from features.item_features import create_item_features
from features.item_neg_features import create_item_neg_features
from features.context_features import create_context_features

from schema.UserEntity import UserSchema as USchema
from schema.userRT import UserRTSchema as URTSchema
from schema.ItemEntity import ItemSchema as ISchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.sea_recall_query_extra_ol import SearchRecallQueryExtraSchema as QESchema
from schema.context import ContextSchema


def recall_pair() -> FeatureExtract:
    fe = FeatureExtract("fe", hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    usr = USchema.entity_of(entity_type=1, level=0)
    urt = URTSchema.entity_of(entity_type=5, level=0)
    qp = QPSchema.entity_of(entity_type=3, level=0)
    qe = QESchema.entity_of(entity_type=8, level=0)
    context = ContextSchema.entity_of(entity_type=4, level=0)
    item = ISchema.entity_of(entity_type=2, level=1)
    item_ext = IESchema.entity_of(entity_type=9, level=1)
    item_neg = ISchema.entity_of(entity_type=10, level=1)
    item_ext_neg = IESchema.entity_of(entity_type=11, level=1)

    create_user_features(usr, urt, qp, fe)
    create_query_features(qp, qe, fe)
    create_context_features(context, fe)
    create_item_features(item, item_ext, fe)
    create_item_neg_features(item_neg, item_ext_neg, fe)

    return fe


GenerateAgent(
    fe_nodes=[
        recall_pair()
    ],
    idl_base="./idls",
    path="recall_pair",
    so_name="recall_pair",
).generate()
