from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.UserEntity import UserSchema
def create_user_feautres(user: UserSchema, fe: FeatureExtract):
    fe.save_by_dict(
        {
            # user
            # "user_10060_sparse_user_id": sparse(user.user_id, col_id=1),
            # "user_10060_sparse_gender": sparse(user.gender, col_id=2),
            # "user_10060_sparse_age": sparse(segment(user.age, [0, 20, 25, 30, 35, 40, 45, 50, 60], start=-1), col_id=3),
            # "user_10060_sparse_constellation": sparse(user.constellation, col_id=4),
            # "user_10060_sparse_province_id": sparse(user.province_id, col_id=5),
            # "user_10060_sparse_city_id": sparse(user.city_id, col_id=6),
            # "user_10060_sparse_area_id": sparse(user.area_id, col_id=7),
            # "user_10060_sparse_city_level": sparse(user.city_level, col_id=8),
            # "user_10060_sparse_register_days": sparse(segment(user.register_days, [0, 7, 30, 60, 180, 360, 720, 1080, 1440, 1800, 2160], start=-1), col_id=9,),
            # "user_10060_sparse_vmark": sparse(segment(user.vmark,[0, 100, 150, 200, 250, 470, 690, 950, 1335,1840, 2580, 3750, 5970, 11090, 16120, 31120],start=-1),col_id=10,),
            # "user_10060_sparse_vmark_name": sparse(user.vmark_name, col_id=11),
            # "user_10060_sparse_is_svip": sparse(user.is_svip, col_id=12),
            # "user_10060_sparse_v_coin": sparse(segment(user.v_coin, [0, 3, 5, 7, 9, 19, 47, 103, 436], start=-1), col_id=13),
            # "user_10060_sparse_visit_days": sparse(segment(user.visit_days, [0, 1, 2, 5, 10, 20, 30, 60, 120], start=-1), col_id=14),
            # "user_10060_sparse_buy_days": sparse(segment(user.buy_days, [0, 7, 14, 30, 45, 90, 120, 180, 360], start=-1), col_id=15),
            # "user_10060_sparse_active_days": sparse(segment(user.active_days, [0,1,6,13,26,45,78,136,267,360], start=-1), col_id=16),
            # "user_10060_sparse_sign_days": sparse(segment(user.sign_days, [0, 1, 2, 3, 4, 5, 6, 7], start=-1), col_id=17),
            # "user_10060_sparse_browse_goods_cnt_30d": sparse(segment(user.browse_goods_cnt_30d, [0, 1, 3, 5, 8, 13, 21, 33, 55, 106], start=-1),col_id=18),
            # "user_10060_sparse_collect_goods_cnt_30d": sparse(segment(user.collect_goods_cnt_30d, [0, 1, 2, 3, 5, 7, 12, 25], start=-1),col_id=19),
            # "user_10060_sparse_collect_brandsn_cnt": sparse(segment(user.collect_brandsn_cnt, [0, 1, 2, 3, 4, 7, 11, 19, 40], start=-1),col_id=20),
            # "user_10060_sparse_order_amt_90d": sparse(segment(user.order_amt_90d,[0.000001, 27.1, 41.0, 59.2, 75.0, 89.4, 106.5,128.6, 160.0, 196, 228.0, 500.0, 1000.0],start=-1),col_id=21,),
            # "user_10060_sparse_cart_amt_90d": sparse(segment(user.cart_amt_90d,[0.000001, 27.1, 41.0, 59.2, 75.0, 89.4, 106.5, 128.6, 160.0, 196, 228.0, 500.0, 1000.0],start=-1),col_id=22,),
            # "user_10060_sparse_collect_amt_90d": sparse(segment(user.collect_amt_90d,[0.000001, 27.1, 41.0, 59.2, 75.0, 89.4,106.5, 128.6, 160.0, 196, 228.0, 500.0, 1000.0],start=-1),col_id=24,),
            # "user_10060_sparse_click2order_rate_90d": sparse(segment(user.click2order_rate_90d,[0.000001, 0.0061, 0.0087, 0.014, 0.019, 0.026,0.035, 0.046, 0.062, 0.086, 0.13, 0.25],start=-1),col_id=28,),
            # "user_10060_sparse_cart2order_rate_90d": sparse(segment(user.cart2order_rate_90d, [0.000001, 0.05, 0.10, 0.15, 0.2, 0.25, 0.30, 0.35, 0.5, 0.75], start=-1),col_id=30,),
            # "user_10060_sparse_reject_rate_90d": sparse(segment(user.reject_rate_90d, [0.000001, 0.03, 0.06, 0.08, 0.12, 0.25, 0.30, 0.4, 0.6], start=-1),col_id=32),
            # "user_10060_sparse_order_cnt_90d": sparse(segment(user.order_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1),col_id=34),
            # "user_10060_sparse_coupon_cnt_90d": sparse(segment(user.coupon_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1),col_id=36),
            # # user_prefer
            # "user_10060_sparse_seq_prefer_cat3": sparse_seq(user.prefer_cat3[:50], 51, fixed_length=50),
            # # sparse_seq
            # "user_10060_sparse_seq_user_qry": sparse_seq(user.seq_query, 52, fixed_length=50, field_func=lambda x: x.query_text),
            # # user
            # # "sparse_seq_10060_clk_spuid_long": sparse_seq(user.seq_click, 53, fixed_length=50, field_func=lambda x: x.spu_id),
            # # "sparse_seq_10060_clk_cat3_long": sparse_seq(user.seq_click, 54, fixed_length=50, field_func=lambda x: x.ct3_id),
            # # "sparse_seq_10060_clk_brsn_long": sparse_seq(user.seq_click, 55, fixed_length=50, field_func=lambda x: x.brand_id),
            # "user_10060_sparse_seq_cart_spuid_long": sparse_seq(user.seq_cart, 56, fixed_length=50, field_func=lambda x: x.spu_id),
            # "user_10060_sparse_seq_cart_cat3_long": sparse_seq(user.seq_cart, 57, fixed_length=50, field_func=lambda x: x.ct3_id),
            # "user_10060_sparse_seq_cart_brsn_long": sparse_seq(user.seq_cart, 58, fixed_length=50, field_func=lambda x: x.brand_id),
            # "user_10060_sparse_seq_col_spuid_long": sparse_seq(user.seq_collect, 59, fixed_length=50, field_func=lambda x: x.spu_id),
            # "user_10060_sparse_seq_col_cat3_long": sparse_seq(user.seq_collect, 60, fixed_length=50, field_func=lambda x: x.ct3_id),
            # "user_10060_sparse_seq_col_brand_long": sparse_seq(user.seq_collect, 61, fixed_length=50, field_func=lambda x: x.brand_id),
            # "user_10060_sparse_seq_ord_spuid_long": sparse_seq(user.seq_order, 62, fixed_length=50, field_func=lambda x: x.spu_id),
            # "user_10060_sparse_seq_ord_cat3_long": sparse_seq(user.seq_order, 63, fixed_length=50, field_func=lambda x: x.ct3_id),
            # "user_10060_sparse_seq_ord_brsn_long": sparse_seq(user.seq_order, 64, fixed_length=50, field_func=lambda x: x.brand_id),
            # # basic cross
            # "user_10060_sparse_coupon_odd": sparse(segment(user.coupon_cnt_90d / user.order_cnt_90d, [0.000001, 0.25, 0.363, 0.492, 0.5, 0.6, 0.666, 0.75, 0.818, 0.92, 1.0, 1.142, 1.333, 1.625, 2.0], start=-1), col_id=301),
            # "user_10060_dense_order_amt_90d": truncate(user.order_amt_90d, 2, 2000)
            # 以上是特征没有精简过的版本，20250224更改
            "user_10060_sparse_age": sparse(segment(user.age, [0, 20, 25, 30, 35, 40, 45, 50, 60], start=-1), col_id=3),
            "user_10060_sparse_user_id": sparse(user.user_id, col_id=1),
            "user_10060_sparse_browse_goods_cnt_30d": sparse(segment(user.browse_goods_cnt_30d, [0, 1, 3, 5, 8, 13, 21, 33, 55, 106], start=-1),col_id=18),
            "user_10060_sparse_buy_days": sparse(segment(user.buy_days, [0, 7, 14, 30, 45, 90, 120, 180, 360], start=-1), col_id=15),
            "user_10060_sparse_cart2order_rate_90d": sparse(segment(user.cart2order_rate_90d, [0.000001, 0.05, 0.10, 0.15, 0.2, 0.25, 0.30, 0.35, 0.5, 0.75], start=-1),col_id=30,),
            "user_10060_sparse_constellation": sparse(user.constellation, col_id=4),
            "user_10060_sparse_coupon_cnt_90d": sparse(segment(user.coupon_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1),col_id=36),
            "user_10060_sparse_is_svip": sparse(user.is_svip, col_id=12),
            "user_10060_sparse_order_cnt_90d": sparse(segment(user.order_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1),col_id=34),
            "user_10060_sparse_register_days": sparse(segment(user.register_days, [0, 7, 30, 60, 180, 360, 720, 1080, 1440, 1800, 2160], start=-1), col_id=9,),
            "user_10060_sparse_reject_rate_90d": sparse(segment(user.reject_rate_90d, [0.000001, 0.03, 0.06, 0.08, 0.12, 0.25, 0.30, 0.4, 0.6], start=-1),col_id=32),
            "user_10060_sparse_vmark": sparse(segment(user.vmark,[0, 100, 150, 200, 250, 470, 690, 950, 1335,1840, 2580, 3750, 5970, 11090, 16120, 31120],start=-1),col_id=10,),

            "user_10060_sparse_seq_cart_brsn_long": sparse_seq(user.seq_cart, 58, fixed_length=50, field_func=lambda x: x.brand_id),
            "user_10060_sparse_seq_cart_cat3_long": sparse_seq(user.seq_cart, 57, fixed_length=50, field_func=lambda x: x.ct3_id),
            "user_10060_sparse_seq_ord_brsn_long": sparse_seq(user.seq_order, 64, fixed_length=50, field_func=lambda x: x.brand_id),
            "user_10060_sparse_seq_ord_cat3_long": sparse_seq(user.seq_order, 63, fixed_length=50, field_func=lambda x: x.ct3_id),
            "user_10060_sparse_seq_prefer_cat3": sparse_seq(user.prefer_cat3[:50], 51, fixed_length=50),
            "user_10060_sparse_seq_user_qry": sparse_seq(user.seq_query, 52, fixed_length=50, field_func=lambda x: x.query_text),

        }
    )
def create_user_feautres_v2(user: UserSchema, fe: FeatureExtract):
    fe.save_by_dict(
        {
            # user
            # "user_10061_sparse_seq_clk_spuid_long": sparse_seq(user.seq_click_v2[:50], 65, fixed_length=50, field_func=lambda x: x.spu_id),
            "user_10061_sparse_seq_clk_cat3_long": sparse_seq(user.seq_click_v2[:50], 66, fixed_length=50, field_func=lambda x: x.ct3_id),
            "user_10061_sparse_seq_clk_brsn_long": sparse_seq(user.seq_click_v2[:50], 67, fixed_length=50, field_func=lambda x: x.brand_id),
            # 20250508为了验证线上线下一致性 uint64 user_id
            'user_id': user.user_id
        }
    )