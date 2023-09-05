from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract

from schema.context import ContextSchema


def create_context_features(context: ContextSchema, fe: FeatureExtract):
    fea = {
        "sparse_1001": sparse(context.weekday, col_id=1001),
        "sparse_1002": sparse(context.hh24, col_id=1002),
        "sparse_1003": sparse(context.clothes_level, col_id=1003),
        "sparse_1004": sparse(context.week_clothes_level, col_id=1004)
    }
    fe.save_by_dict(fea)
