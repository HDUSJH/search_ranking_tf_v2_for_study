from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract

from schema.context import ContextSchema


def create_context_features(context: ContextSchema, fe: FeatureExtract):
    fea = {
        "sparse_301": sparse(context.weekday, col_id=301),
        "sparse_302": sparse(context.hh24, col_id=302),
        "sparse_303": sparse(context.city_id, col_id=303), # todo 要通过tess3
        "sparse_304": sparse(context.clothes_level, col_id=304),
        "sparse_305": sparse(context.week_clothes_level, col_id=305),
        "sparse_306": sparse(context.app_platform, col_id=306),
        "sparse_307": sparse(context.manufacturer, col_id=307),
        "sparse_308": sparse(context.phone_model, col_id=308)
    }
    fe.save_by_dict(fea)
