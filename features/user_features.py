# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from schema.UserEntity import UserSchema as USchema
from schema.userRT import UserRTSchema as URTSchema


def create_user_features(usr: USchema, urt: URTSchema, fe: FeatureExtract):
    features = dict()

    # User
    features_usr = {
        "sparse_101": sparse(usr.user_id, col_id=101),
    }

    # UserRT
    features_urt = {
        "sparse_seq_110": sparse_seq(urt.user_click_item.item_info, col_id=601, fixed_length=50, field_func=lambda x: x.goods_id),
    }

    features.update(features_usr)
    features.update(features_urt)
    fe.save_by_dict(features)
