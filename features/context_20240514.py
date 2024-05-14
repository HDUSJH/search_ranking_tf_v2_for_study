# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Liwen Zhang (victor.zhang@vipshop.com)
# Author: Weiqi Kong (ike.kong@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from schema.context import ContextSchema


def create_context_features(context: ContextSchema, fe: FeatureExtract):
    fe.save_by_dict(
        {
            "sparse_201": sparse(context.weekday, col_id=201),
            "sparse_202": sparse(context.hh24, col_id=202),
            "sparse_203": sparse(context.city_id, col_id=203),
            "sparse_206": sparse(context.clothes_level, col_id=206),
            "sparse_208": sparse(context.week_clothes_level, col_id=208),
            "sparse_209": sparse(context.app_platform, col_id=209),
            "sparse_210": sparse(context.manufacturer, col_id=210),
            "sparse_211": sparse(context.phone_model, col_id=211),
        }
    )
