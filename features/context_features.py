from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.repeated import F32List, F64List, StringList, UI32List, UI64List
from schema.UserEntity import UserSchema as USchema
from schema.userRT import UserRTSchema as URTSchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.context import ContextSchema


def create_context_features(context: ContextSchema, fe: FeatureExtract):
    fea = {
        "sparse_weekday": sparse(context.weekday, col_id=1001),
        "sparse_hh24": sparse(context.hh24, col_id=1002),
        "sparse_clothes_level": sparse(context.clothes_level, col_id=1003),
        "sparse_week_clothes_level": sparse(context.week_clothes_level, col_id=1004)
    }
    fe.save_by_dict(fea)
