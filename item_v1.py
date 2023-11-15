from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.item_features_v1 import create_item_features
from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.search_item_extra import SearchItemExtraSchema


def recall_pair(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name=fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)
    item = SearchItemExtraSchema.entity_of(entity_type=10, level=1)
    create_item_features(item, fe)

    return fe


if __name__ == '__main__':
    task_name = 'item_20231009_heat'
    GenerateAgent(
        fe_nodes=[recall_pair(fe_name=task_name)],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()
