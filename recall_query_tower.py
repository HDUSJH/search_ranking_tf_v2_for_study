from fepie.backend.generate_agent import GenerateAgent
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.sparse import FepieHashType

from features.query_features import create_query_features
from features.user_features import create_user_features
from schema.UserEntity import UserSchema as USchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.sea_recall_query_extra import SearchRecallQueryExtraSchema as QESchema
from schema.userRT import UserRTSchema as URTSchema


def recall_pair(fe_name) -> FeatureExtract:
    fe = FeatureExtract(fe_name=fe_name, hash_type=FepieHashType.FEPIE_HASH_LEGACY)

    usr = USchema.entity_of(entity_type=4, level=0)
    urt = URTSchema.entity_of(entity_type=6, level=0)
    qp = QPSchema.entity_of(entity_type=5, level=0)
    qe = QESchema.entity_of(entity_type=3, level=0)

    create_user_features(usr, urt, qp, fe)
    create_query_features(qp, qe, fe)

    return fe


if __name__ == '__main__':
    task_name = 'query_vec_base'
    GenerateAgent(
        fe_nodes=[
            recall_pair(fe_name=task_name)
        ],
        idl_base="./idls",
        path=task_name,
        so_name=task_name,
    ).generate()
