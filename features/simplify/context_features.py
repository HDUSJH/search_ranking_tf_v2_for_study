from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract

from schema.context import ContextSchema


def create_context_features(context: ContextSchema, fe: FeatureExtract):
    fea = {
        "sparse_weekday": sparse(context.weekday, col_id=1001),
        "sparse_hh24": sparse(context.hh24, col_id=1002),
        "sparse_clothes_level": sparse(context.clothes_level, col_id=1003),
        "sparse_week_clothes_level": sparse(context.week_clothes_level, col_id=1004)
    }
    fe.save_by_dict(fea)
