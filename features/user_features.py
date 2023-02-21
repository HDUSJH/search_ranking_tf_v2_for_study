# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.repeated import F32List, F64List, StringList, UI32List, UI64List
from schema.UserEntity import UserSchema as USchema
from schema.userRT import UserRTSchema as URTSchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema


def create_user_features(usr: USchema, urt: URTSchema, qp: QPSchema, fe: FeatureExtract):

    def _fetch_seq_in_seq(
        seq_search, seq_cond, search_func, fetch_func, len_search=100, res_type=UI64List
    ):
        var_list = res_type.variable()
        vat_list_ret = loop(
            seq_search,
            cond_func=lambda i: logical_and(i < len_search, i < seq_search.size()),
            loop_func=lambda i: cond(
                seq_cond.contain(search_func(seq_search[i])),
                lambda: var_list.append(fetch_func(seq_search[i]))
            )
        )
        return vat_list_ret

    features = dict()

    # User
    features_usr = {
        # sparse
        "sparse_101": sparse(usr.user_id, col_id=101),
        "saprse_102": sparse(usr.gender, segment(usr.age, [0,20,25,30,35,40,45,50,60]), col_id=102),
        "sparse_103": sparse(usr.city_id, col_id=103),

        # sparse_seq
        "sparse_seq_usr_clk_spu": sparse_seq(usr.seq_click, col_id=302, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_usr_clk_cat3": sparse_seq(usr.seq_click, col_id=305, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_usr_clk_brand": sparse_seq(usr.seq_click, col_id=306, fixed_length=50, field_func=lambda x: x.brand_id),
        "sparse_seq_usr_cart_spu": sparse_seq(usr.seq_cart, col_id=302, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_usr_cart_cat3": sparse_seq(usr.seq_cart, col_id=305, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_usr_cart_brand": sparse_seq(usr.seq_cart, col_id=306, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_qu_usr_clk_spu": sparse_seq(
            _fetch_seq_in_seq(
                usr.seq_click, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List
            ),
            col_id=302,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_clk_cat3": sparse_seq(
            _fetch_seq_in_seq(
                usr.seq_click, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List
            ),
            col_id=305,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_clk_brand": sparse_seq(
            _fetch_seq_in_seq(
                usr.seq_click, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List
            ),
            col_id=306,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_cart_spu": sparse_seq(
            _fetch_seq_in_seq(
                usr.seq_cart, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List
            ),
            col_id=302,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_cart_cat3": sparse_seq(
            _fetch_seq_in_seq(
                usr.seq_cart, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List
            ),
            col_id=305,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_cart_brand": sparse_seq(
            _fetch_seq_in_seq(
                usr.seq_cart, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List
            ),
            col_id=306,
            fixed_length=50
        ),
    }

    # UserRT
    features_urt = {
        # sparse_seq
        "sparse_seq_urt_clk_spu": sparse_seq(urt.user_click_item.item_info, col_id=302, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_urt_clk_cat3": sparse_seq(urt.user_click_item.item_info, col_id=305, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_urt_clk_brand": sparse_seq(urt.user_click_item.item_info, col_id=306, fixed_length=50, field_func=lambda x: x.brand_id),
        "sparse_seq_urt_cart_spu": sparse_seq(urt.user_add_cart_item.item_info, col_id=302, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_urt_cart_cat3": sparse_seq(urt.user_add_cart_item.item_info, col_id=305, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_urt_cart_brand": sparse_seq(urt.user_add_cart_item.item_info, col_id=306, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_qu_urt_clk_spu": sparse_seq(
            _fetch_seq_in_seq(
                urt.user_click_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List
            ),
            col_id=302,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_clk_cat3": sparse_seq(
            _fetch_seq_in_seq(
                urt.user_click_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List
            ),
            col_id=305,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_clk_brand": sparse_seq(
            _fetch_seq_in_seq(
                urt.user_click_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List
            ),
            col_id=306,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_cart_spu": sparse_seq(
            _fetch_seq_in_seq(
                urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List
            ),
            col_id=302,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_cart_cat3": sparse_seq(
            _fetch_seq_in_seq(
                urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List
            ),
            col_id=305,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_cart_brand": sparse_seq(
            _fetch_seq_in_seq(
                urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List
            ),
            col_id=306,
            fixed_length=50
        ),
    }

    features.update(features_usr)
    features.update(features_urt)
    fe.save_by_dict(features)
