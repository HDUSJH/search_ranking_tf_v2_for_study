from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.item_features import create_item_features
from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.search_item_statistic import SearchItemStaSchema


def recall_pair(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name=fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    item = ISchema.entity_of(entity_type=8, level=1)
    item_ext = IESchema.entity_of(entity_type=9, level=1)
    item_statistic = SearchItemStaSchema.entity_of(entity_type=10, level=1)

    create_item_features(item, item_ext, item_statistic, fe)

    return fe


if __name__ == '__main__':
    task_name = 'item_features_fixed'
    GenerateAgent(
        fe_nodes=[recall_pair(fe_name=task_name)],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()
