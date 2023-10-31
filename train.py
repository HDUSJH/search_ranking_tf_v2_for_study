from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.item_features import create_item_features
from features.query_features import create_query_features
from features.user_features import create_user_features
from schema.ItemEntity import ItemSchema as ISchema
from schema.UserEntity import UserSchema as USchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema
from schema.search_item_statistic import SearchItemStaSchema
from schema.userRT import UserRTSchema as URTSchema


def recall_pair(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name=fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)
    usr = USchema.entity_of(entity_type=4, level=0)
    urt = URTSchema.entity_of(entity_type=6, level=0)
    qp = QPSchema.entity_of(entity_type=5, level=0)
    qe = QESchema.entity_of(entity_type=3, level=0)

    item = ISchema.entity_of(entity_type=8, level=1)
    item_ext = IESchema.entity_of(entity_type=9, level=1)
    item_statistic = SearchItemStaSchema.entity_of(entity_type=10, level=1)

    hard_neg_1 = ISchema.entity_of(entity_type=11, level=1)
    hard_ext_neg_1 = IESchema.entity_of(entity_type=12, level=1)
    hard_statistic_neg_1 = SearchItemStaSchema.entity_of(entity_type=13, level=1)

    hard_neg_2 = ISchema.entity_of(entity_type=15, level=1)
    hard_ext_neg_2 = IESchema.entity_of(entity_type=16, level=1)
    hard_statistic_neg_2 = SearchItemStaSchema.entity_of(entity_type=17, level=1)

    hard_neg_3 = ISchema.entity_of(entity_type=19, level=1)
    hard_ext_neg_3 = IESchema.entity_of(entity_type=20, level=1)
    hard_statistic_neg_3 = SearchItemStaSchema.entity_of(entity_type=21, level=1)

    # easy_neg_1 = ISchema.entity_of(entity_type=23, level=1)
    # easy_ext_neg_1 = IESchema.entity_of(entity_type=24, level=1)
    # easy_statistic_neg_1 = SearchItemStaSchema.entity_of(entity_type=25, level=1)
    #
    # easy_neg_2 = ISchema.entity_of(entity_type=27, level=1)
    # easy_ext_neg_2 = IESchema.entity_of(entity_type=28, level=1)
    # easy_statistic_neg_2 = SearchItemStaSchema.entity_of(entity_type=29, level=1)
    #
    # easy_neg_3 = ISchema.entity_of(entity_type=31, level=1)
    # easy_ext_neg_3 = IESchema.entity_of(entity_type=32, level=1)
    # easy_statistic_neg_3 = SearchItemStaSchema.entity_of(entity_type=33, level=1)

    create_user_features(usr, urt, qp, fe)
    create_query_features(qp, qe, fe)
    create_item_features(item, item_ext, item_statistic, fe)
    create_item_features(hard_neg_1, hard_ext_neg_1, hard_statistic_neg_1, fe, tag='_hard1')
    create_item_features(hard_neg_2, hard_ext_neg_2, hard_statistic_neg_2, fe, tag='_hard2')
    create_item_features(hard_neg_3, hard_ext_neg_3, hard_statistic_neg_3, fe, tag='_hard3')

    # create_item_features(easy_neg_1, easy_ext_neg_1, easy_statistic_neg_1, fe, tag='_easy1')
    # create_item_features(easy_neg_2, easy_ext_neg_2, easy_statistic_neg_2, fe, tag='_easy2')
    # create_item_features(easy_neg_3, easy_ext_neg_3, easy_statistic_neg_3, fe, tag='_easy3')

    return fe


if __name__ == '__main__':
    task_name = 'train_20231030_heat'
    GenerateAgent(
        fe_nodes=[recall_pair(fe_name=task_name)],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()
