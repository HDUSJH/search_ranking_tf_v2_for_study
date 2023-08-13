from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.item_features import create_item_features
from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.search_item_statistic import SearchItemStaSchema

def recall_pair() -> FeatureExtract:
    fe = FeatureExtract("fe", hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    item = ISchema.entity_of(entity_type=2, level=1)
    item_ext = IESchema.entity_of(entity_type=9, level=1)
    item_statistic = SearchItemStaSchema.entity_of(entity_type=20, level=1)

    create_item_features(item, item_ext, item_statistic, fe)

    return fe


GenerateAgent(
    fe_nodes=[
        recall_pair()
    ],
    idl_base="./idls",
    path="recall_pair",
    so_name="recall_pair",
).generate()
