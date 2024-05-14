from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.UserEntity import UserSchema
def create_user_feautres(user: UserSchema, fe: FeatureExtract):
    fe.save_by_dict(
        {
            # user
            "sparse_1": sparse(user.user_id, col_id=1),
            "sparse_2": sparse(user.gender, col_id=2),
            "sparse_3": sparse(segment(user.age, [0, 20, 25, 30, 35, 40, 45, 50, 60], start=-1), col_id=3),
            "sparse_4": sparse(user.constellation, col_id=4),
            "sparse_5": sparse(user.province_id, col_id=5),
            "sparse_6": sparse(user.city_id, col_id=6),
            # "sparse_7": sparse(user.area_id, col_id=7),
            "sparse_8": sparse(user.city_level, col_id=8),
            "sparse_9": sparse(
                segment(user.register_days, [0, 7, 30, 60, 180, 360, 720, 1080, 1440, 1800, 2160], start=-1), col_id=9,
            ),
            "sparse_10": sparse(
                segment(
                    user.vmark,
                    [0, 100, 150, 200, 250, 470, 690, 950, 1335,
                     1840, 2580, 3750, 5970, 11090, 16120, 31120],
                    start=-1
                ),
                col_id=10,
            ),
            "sparse_11": sparse(user.vmark_name, col_id=11),
            "sparse_12": sparse(user.is_svip, col_id=12),
            "sparse_13": sparse(segment(user.v_coin, [0, 3, 5, 7, 9, 19, 47, 103, 436], start=-1), col_id=13),
            "sparse_14": sparse(segment(user.visit_days, [0, 1, 2, 5, 10, 20, 30, 60, 120], start=-1), col_id=14),
            "sparse_15": sparse(segment(user.buy_days, [0, 7, 14, 30, 45, 90, 120, 180, 360], start=-1), col_id=15),
            "sparse_16": sparse(segment(user.active_days, [0,1,6,13,26,45,78,136,267,360], start=-1), col_id=16),
            "sparse_17": sparse(segment(user.sign_days, [0, 1, 2, 3, 4, 5, 6, 7], start=-1), col_id=17),
            "sparse_18": sparse(segment(user.browse_goods_cnt_30d, [0, 1, 3, 5, 8, 13, 21, 33, 55, 106], start=-1),
                                col_id=18),
            "sparse_19": sparse(segment(user.collect_goods_cnt_30d, [0, 1, 2, 3, 5, 7, 12, 25], start=-1),
                                col_id=19),
            "sparse_20": sparse(segment(user.collect_brandsn_cnt, [0, 1, 2, 3, 4, 7, 11, 19, 40], start=-1),
                                col_id=20),
            "sparse_21": sparse(
                segment(
                    user.order_amt_90d,
                    [0.000001, 27.1, 41.0, 59.2, 75.0, 89.4, 106.5,
                     128.6, 160.0, 196, 228.0, 500.0, 1000.0],
                    start=-1
                ),
                col_id=21,
            ),
            "sparse_22": sparse(
                segment(
                    user.cart_amt_90d,
                    [0.000001, 27.1, 41.0, 59.2, 75.0, 89.4, 106.5,
                     128.6, 160.0, 196, 228.0, 500.0, 1000.0],
                    start=-1
                ),
                col_id=22,
            ),
            "sparse_24": sparse(
                segment(
                    user.collect_amt_90d,
                    [0.000001, 27.1, 41.0, 59.2, 75.0, 89.4, 106.5,
                     128.6, 160.0, 196, 228.0, 500.0, 1000.0],
                    start=-1
                ),
                col_id=24,
            ),
            "sparse_28": sparse(
                segment(
                    user.click2order_rate_90d,
                    [0.000001, 0.0061, 0.0087, 0.014, 0.019, 0.026,
                     0.035, 0.046, 0.062, 0.086, 0.13, 0.25],
                    start=-1
                ),
                col_id=28,
            ),
            "sparse_30": sparse(
                segment(user.cart2order_rate_90d, [
                    0.000001, 0.05, 0.10, 0.15, 0.2, 0.25, 0.30, 0.35, 0.5, 0.75], start=-1),
                col_id=30,
            ),
            "sparse_32": sparse(
                segment(user.reject_rate_90d, [
                    0.000001, 0.03, 0.06, 0.08, 0.12, 0.25, 0.30, 0.4, 0.6], start=-1),
                col_id=32
            ),
            "sparse_34": sparse(segment(user.order_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1),
                                col_id=34),
            "sparse_36": sparse(segment(user.coupon_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1),
                                col_id=36),

            # sparse_seq
            "sparse_seq_user_qry": sparse_seq(user.seq_query, 211, fixed_length=50, field_func=lambda x: x.query_text),

            # user_prefer
            "sparse_seq_prefer_sellpoint": sparse_seq(user.prefer_sellpoint, 58, fixed_length=50),
            "sparse_seq_prefer_style": sparse_seq(user.prefer_style, 59, fixed_length=50),
            # "sparse_seq_prefer_cat3": sparse_seq(user.prefer_cat3, 609, fixed_length=50),

            # user
            ## "sparse_seq_clk_spuid_long": sparse_seq(user.seq_click, 602, fixed_length=50, field_func=lambda x: x.spu_id),
            # "sparse_seq_clk_cat3_long": sparse_seq(user.seq_click, 609, fixed_length=50, field_func=lambda x: x.ct3_id),
            # "sparse_seq_clk_brsn_long": sparse_seq(user.seq_click, 611, fixed_length=50, field_func=lambda x: x.brand_id),

            ## "sparse_seq_cart_spuid_long": sparse_seq(user.seq_cart, 602, fixed_length=50, field_func=lambda x: x.spu_id),
            # "sparse_seq_cart_cat3_long": sparse_seq(user.seq_cart, 609, fixed_length=50, field_func=lambda x: x.ct3_id),
            # "sparse_seq_cart_brsn_long": sparse_seq(user.seq_cart, 611, fixed_length=50, field_func=lambda x: x.brand_id),

            ## "sparse_seq_col_spuid_long": sparse_seq(user.seq_collect, 602, fixed_length=50, field_func=lambda x: x.spu_id),
            # "sparse_seq_col_cat3_long": sparse_seq(user.seq_collect, 609, fixed_length=50, field_func=lambda x: x.ct3_id),
            # "sparse_seq_col_brsn_long": sparse_seq(user.seq_collect, 611, fixed_length=50, field_func=lambda x: x.brand_id),

            # "sparse_seq_lk_sn_brsn_recent": sparse_seq(user.seq_collect_brandsn, 611, fixed_length=50, field_func=lambda x: x.brand_id),

            ## "sparse_seq_ord_spuid_long": sparse_seq(user.seq_order, 602, fixed_length=50, field_func=lambda x: x.spu_id),
            # "sparse_seq_ord_cat3_long": sparse_seq(user.seq_order, 609, fixed_length=50, field_func=lambda x: x.ct3_id),
            # "sparse_seq_ord_brsn_long": sparse_seq(user.seq_order, 611, fixed_length=50, field_func=lambda x: x.brand_id),

            # basic cross
            # "sparse_301": sparse(segment(user.coupon_cnt_90d / user.order_cnt_90d, [0.000001, 0.25, 0.363, 0.492, 0.5, 0.6, 0.666, 0.75, 0.818, 0.92, 1.0, 1.142, 1.333, 1.625, 2.0], start=-1), col_id=301),
            # "dense_501": truncate(user.order_amt_90d, 2, 2000)
        }
    )
