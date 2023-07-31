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
        "saprse_102": sparse(usr.gender, segment(usr.age, [0, 20, 25, 30, 35, 40, 45, 50, 60]), col_id=102),
        "sparse_103": sparse(usr.city_id, col_id=103),

        ########################################################################################################################
        ########################################################################################################################
        # 新增
        "sparse_user_age": sparse(segment(usr.age, [0, 20, 25, 30, 35, 40, 45, 50, 60], start=-1), col_id=104),
        "sparse_city_level": sparse(usr.city_level, col_id=105),
        "sparse_user_register_days": sparse(segment(usr.register_days, [0, 7, 30, 60, 180, 360, 720, 1080, 1440, 1800, 2160], start=-1), col_id=106),
        "sparse_vmark": sparse(segment(usr.vmark, [0, 100, 150, 200, 250, 470, 690, 950, 1335, 1840, 2580, 3750, 5970, 11090, 16120, 31120], start=-1), col_id=107),
        "sparse_vmark_name": sparse(usr.vmark_name, col_id=108),
        "sparse_is_svip": sparse(usr.is_svip, col_id=109),
        "sparse_v_coin": sparse(segment(usr.v_coin, [0, 3, 5, 7, 9, 19, 47, 103, 436], start=-1), col_id=110),
        "sparse_visit_days": sparse(segment(usr.visit_days, [0, 1, 2, 5, 10, 20, 30, 60, 120], start=-1), col_id=111),
        "sparse_buy_days": sparse(segment(usr.buy_days, [0, 7, 14, 30, 45, 90, 120, 180, 360], start=-1), col_id=112),
        "sparse_browse_goods_cnt_30d": sparse(segment(usr.browse_goods_cnt_30d, [0, 1, 3, 5, 8, 13, 21, 33, 55, 106], start=-1), col_id=113),
        "sparse_collect_goods_cnt_30d": sparse(segment(usr.collect_goods_cnt_30d, [0, 1, 2, 3, 5, 7, 12, 25], start=-1), col_id=114),
        "sparse_collect_brandsn_cnt": sparse(segment(usr.collect_brandsn_cnt, [0, 1, 2, 3, 4, 7, 11, 19, 40], start=-1), col_id=115),
        "sparse_order_amt_90d": sparse(segment(usr.order_amt_90d, [0.000001, 27.1, 41.0, 59.2, 75.0, 89.4, 106.5, 128.6, 160.0, 196, 228.0, 500.0, 1000.0], start=-1), col_id=116),
        "sparse_cart_amt_90d": sparse(segment(usr.cart_amt_90d, [0.000001, 27.1, 41.0, 59.2, 75.0, 89.4, 106.5, 128.6, 160.0, 196, 228.0, 500.0, 1000.0], start=-1), col_id=117),
        "sparse_click2order_rate_90d": sparse(segment(usr.click2order_rate_90d, [0.000001, 0.0061, 0.0087, 0.014, 0.019, 0.026, 0.035, 0.046, 0.062, 0.086, 0.13, 0.25], start=-1), col_id=118),
        "sparse_cart2order_rate_90d": sparse(segment(usr.cart2order_rate_90d, [0.000001, 0.05, 0.10, 0.15, 0.2, 0.25, 0.30, 0.35, 0.5, 0.75], start=-1), col_id=119),
        "sparse_reject_rate_90d": sparse(segment(usr.reject_rate_90d, [0.000001, 0.03, 0.06, 0.08, 0.12, 0.25, 0.30, 0.4, 0.6], start=-1), col_id=120),
        "sparse_order_cnt_90d": sparse(segment(usr.order_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1), col_id=121),
        "sparse_coupon_cnt_90d": sparse(segment(usr.coupon_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1), col_id=122),
        # user_prefer
        "sparse_seq_prefer_sellpoint": sparse_seq(usr.prefer_sellpoint, col_id=123, fixed_length=123),
        "sparse_seq_prefer_style": sparse_seq(usr.prefer_style, col_id=124, fixed_length=124),
        "sparse_seq_prefer_cat3": sparse_seq(usr.prefer_cat3, col_id=125, fixed_length=125),

        "sparse_seq_col_spuid_long": sparse_seq(usr.seq_collect, col_id=126, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_col_cat3_long": sparse_seq(usr.seq_collect, col_id=127, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_col_brsn_long": sparse_seq(usr.seq_collect, col_id=128, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_lk_sn_brsn_recent": sparse_seq(usr.seq_collect_brandsn, col_id=129, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_ord_spuid_long": sparse_seq(usr.seq_order, col_id=130, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_ord_cat3_long": sparse_seq(usr.seq_order, col_id=131, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_ord_brsn_long": sparse_seq(usr.seq_order, col_id=132, fixed_length=50, field_func=lambda x: x.brand_id),

        # basic cross
        "sparse_coupon_rate": sparse(segment(usr.coupon_cnt_90d / usr.order_cnt_90d, [0.000001, 0.25, 0.363, 0.492, 0.5, 0.6, 0.666, 0.75, 0.818, 0.92, 1.0, 1.142, 1.333, 1.625, 2.0], start=-1), col_id=133),
        "dense_order_amt_90d": truncate(usr.order_amt_90d, 2, 2000),

        ########################################################################################################################
        ########################################################################################################################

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
