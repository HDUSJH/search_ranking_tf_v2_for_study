from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType
from features.item_features_v1 import create_item_features
from features.query_features import create_query_features
from features.user_features import create_user_features
from schema.UserEntity import UserSchema as USchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema
from schema.userRT import UserRTSchema as URTSchema
from schema.search_item_extra import SearchItemExtraSchema


def recall_pair(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name=fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)
    usr = USchema.entity_of(entity_type=4, level=0)
    urt = URTSchema.entity_of(entity_type=6, level=0)
    qp = QPSchema.entity_of(entity_type=5, level=0)
    qe = QESchema.entity_of(entity_type=3, level=0)

    item = SearchItemExtraSchema.entity_of(entity_type=10, level=1)
    rel_non_expose_neg = SearchItemExtraSchema.entity_of(entity_type=11, level=1)
    rel_expose_neg = SearchItemExtraSchema.entity_of(entity_type=12, level=1)
    rel_click_neg = SearchItemExtraSchema.entity_of(entity_type=13, level=1)
    rel_cart_neg = SearchItemExtraSchema.entity_of(entity_type=14, level=1)
    rel_order_neg = SearchItemExtraSchema.entity_of(entity_type=15, level=1)

    rel_non_expose_easy_neg = SearchItemExtraSchema.entity_of(entity_type=16, level=1)
    rel_expose_easy_neg = SearchItemExtraSchema.entity_of(entity_type=17, level=1)

    non_expose_neg = SearchItemExtraSchema.entity_of(entity_type=18, level=1)
    expose_neg = SearchItemExtraSchema.entity_of(entity_type=19, level=1)
    click_neg = SearchItemExtraSchema.entity_of(entity_type=20, level=1)
    cart_neg = SearchItemExtraSchema.entity_of(entity_type=21, level=1)
    order_neg = SearchItemExtraSchema.entity_of(entity_type=22, level=1)

    create_user_features(usr, urt, qp, fe)
    create_query_features(qp, qe, fe)
    create_item_features(item, fe)
    create_item_features(rel_non_expose_neg, fe, tag='_rel_non_expose_neg')
    create_item_features(rel_expose_neg, fe, tag='_rel_expose_neg')
    create_item_features(rel_click_neg, fe, tag='_rel_click_neg')
    create_item_features(rel_cart_neg, fe, tag='_rel_cart_neg')
    create_item_features(rel_order_neg, fe, tag='_rel_order_neg')
    create_item_features(rel_non_expose_easy_neg, fe, tag='_rel_non_expose_easy_neg')
    create_item_features(rel_expose_easy_neg, fe, tag='_rel_expose_easy_neg')
    create_item_features(non_expose_neg, fe, tag='_non_expose_neg')
    create_item_features(expose_neg, fe, tag='_expose_neg')
    create_item_features(click_neg, fe, tag='_click_neg')
    create_item_features(cart_neg, fe, tag='_cart_neg')
    create_item_features(order_neg, fe, tag='_order_neg')

    return fe


if __name__ == '__main__':
    task_name = 'train_20231030_heat_v1'
    GenerateAgent(
        fe_nodes=[recall_pair(fe_name=task_name)],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()
