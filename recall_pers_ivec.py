from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.item_features import create_item_features
from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema


def recall_pair() -> FeatureExtract:
    fe = FeatureExtract(fe_name="fe", hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    item = ISchema.entity_of(entity_type=8, level=1)
    item_ext = IESchema.entity_of(entity_type=9, level=1)

    create_item_features(item, item_ext, fe)

    return fe


GenerateAgent(
    fe_nodes=[
        recall_pair()
    ],
    idl_base="./idls",
    path="recall_item_vec",
    so_name="recall_item_vec",
).generate()
