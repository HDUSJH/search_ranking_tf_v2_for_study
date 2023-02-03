from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType
from fepie.backend.generate_agent import GenerateAgent

from features.query_features import create_query_features
from features.item_features import create_item_features

from schema.ItemEntity import ItemSchema as ISchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema


def recall_pair() -> FeatureExtract:
    fe = FeatureExtract("fe", hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    qp = QPSchema.entity_of(entity_type=3, level=0)
    qe = QESchema.entity_of(entity_type=8, level=0)
    item = ISchema.entity_of(entity_type=2, level=1)
    item_ext = IESchema.entity_of(entity_type=9, level=1)

    create_query_features(qp, qe, fe)
    create_item_features(item, item_ext, fe)

    return fe


GenerateAgent(
    fe_nodes=[
        recall_pair()
    ],
    idl_base="./idls",
    path="recall",
    so_name="recall",
).generate()
