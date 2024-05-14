
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.userRT import UserRTSchema


def create_user_rt_feature(user_rt: UserRTSchema, fe: FeatureExtract):
    fe.save_by_dict(
        {
            # user rt click seq
            # "sparse_seq_clkrt_g": sparse_seq(
            #     user_rt.user_click_item.item_info,
            #     201,
            #     fixed_length=50,
            #     field_func=lambda x: x.goods_id,
            # ),
            # "sparse_seq_clkrt_s": sparse_seq(
            #     user_rt.user_click_item.item_info,
            #     202,
            #     fixed_length=50,
            #     field_func=lambda x: x.spu_id,
            # ),
            "sparse_seq_clkrt_c": sparse_seq(
                user_rt.user_click_item.item_info,
                203,
                fixed_length=50,
                field_func=lambda x: x.ct3_id,
            ),
            "sparse_seq_clkrt_b": sparse_seq(
                user_rt.user_click_item.item_info,
                204,
                fixed_length=50,
                field_func=lambda x: x.brand_id,
            ),
            # "sparse_seq_lkert_s": sparse_seq(
            #     user_rt.user_like_item.item_info,
            #     205,
            #     fixed_length=50,
            #     field_func=lambda x: x.spu_id,
            # ),
            "sparse_seq_rt_cart_ct3id": sparse_seq(
                user_rt.user_add_cart_item.item_info[:50],
                206,
                fixed_length=50,
                field_func=lambda x: x.ct3_id,
            ),
            "sparse_seq_rt_cart_brid": sparse_seq(
                user_rt.user_add_cart_item.item_info[:50],
                212,
                fixed_length=50,
                field_func=lambda x: x.brand_id,
            ),
            # "sparse_seq_rt_cart_spuid": sparse_seq(
            #     user_rt.user_add_cart_item.item_info[:50],
            #     213,
            #     fixed_length=50,
            #     field_func=lambda x: x.spu_id,
            # ),
            # "sparse_seq_ordrt_s": sparse_seq(
            #     user_rt.user_order_item.item_info,
            #     207,
            #     fixed_length=50,
            #     field_func=lambda x: x.spu_id,
            # ),
            "sparse_seq_ordrt_c": sparse_seq(
                user_rt.user_order_item.item_info,
                208,
                fixed_length=50,
                field_func=lambda x: x.ct3_id,
            ),
            "sparse_seq_ordrt_b": sparse_seq(
                user_rt.user_order_item.item_info,
                214,
                fixed_length=50,
                field_func=lambda x: x.brand_id,
            ),

            # user rt prefer brand, cat3
            "sparse_seq_lke_b": sparse_seq(
                user_rt.user_like_brand.brand_id,
                209,
                fixed_length=50,
            ),
            "sparse_seq_lke_c": sparse_seq(
                user_rt.user_like_ct3.ct3_id,
                210,
                fixed_length=50,
            ),

            # user rt query seq
            "sparse_seq_qry": sparse_seq(
                user_rt.user_query_info.query_info,
                211,
                fixed_length=50,
                field_func=lambda x: x.query,
            ),
        }
    )
