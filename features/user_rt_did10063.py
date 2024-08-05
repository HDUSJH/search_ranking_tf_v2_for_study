from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.userRT import UserRTSchema
def create_user_rt_feature(user_rt: UserRTSchema, fe: FeatureExtract):
    fe.save_by_dict(
        {
            # user rt click seq
            "sparse_seq_10063_clk_g": sparse_seq(user_rt.user_click_item.item_info[:50],68,fixed_length=50,field_func=lambda x: x.goods_id,),
            "sparse_seq_10063_clk_s": sparse_seq(user_rt.user_click_item.item_info[:50],69,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_clk_c": sparse_seq(user_rt.user_click_item.item_info[:50],70,fixed_length=50,field_func=lambda x: x.ct3_id,),
            "sparse_seq_10063_clk_b": sparse_seq(user_rt.user_click_item.item_info[:50],71,fixed_length=50,field_func=lambda x: x.brand_id,),
            "sparse_seq_10063_lke_s": sparse_seq(user_rt.user_like_item.item_info[:50],72,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_cart_c": sparse_seq(user_rt.user_add_cart_item.item_info[:50],73,fixed_length=50,field_func=lambda x: x.ct3_id,),
            "sparse_seq_10063_cart_b": sparse_seq(user_rt.user_add_cart_item.item_info[:50],74,fixed_length=50,field_func=lambda x: x.brand_id,),
            "sparse_seq_10063_cart_s": sparse_seq(user_rt.user_add_cart_item.item_info[:50],75,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_ord_s": sparse_seq(user_rt.user_order_item.item_info[:50],76,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_ord_c": sparse_seq(user_rt.user_order_item.item_info[:50],77,fixed_length=50,field_func=lambda x: x.ct3_id,),
            "sparse_seq_10063_ord_b": sparse_seq(user_rt.user_order_item.item_info[:50],78,fixed_length=50,field_func=lambda x: x.brand_id,),
            "sparse_seq_10063_lke_b": sparse_seq(user_rt.user_like_brand.brand_id[:50],79,fixed_length=50,),
            "sparse_seq_10063_lke_c": sparse_seq(user_rt.user_like_ct3.ct3_id[:50],80,fixed_length=50,),
            "sparse_seq_10063_qry": sparse_seq(user_rt.user_query_info.query_info[:50],81,fixed_length=50,field_func=lambda x: x.query,),
        }
    )
