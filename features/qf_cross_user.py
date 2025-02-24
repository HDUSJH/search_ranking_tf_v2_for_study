from fepie.frontend.api import *
from fepie.frontend.ast.repeated import F32List, UI64List
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryFeedback import QueryFeedbackSchema
from schema.userRT import UserRTSchema
from schema.UserEntity import UserSchema


def qf_cross_user(feedback: QueryFeedbackSchema, user: UserSchema, fe: FeatureExtract):
    # max_score_cat3_male_id = feedback.v3_max_score_cat3_id_male
    max_score_cat3_id = feedback.v3_max_score_cat3_id
    v6_max_score_cat2_id = feedback.v6_max_score_cat2_id
    max_score_brandsn = feedback.v3_max_score_brandsn
    fe.save_by_dict(
        {
            # "qf_cross_user_sparse_seq_qf_same_cat3_cart_s": sparse_seq_in_cond(max_score_cat3_id, user.seq_cart, lambda x: x.ct3_id, lambda x: x.spu_id, 221, fixed_length=50),
            # "qf_cross_user_parse_seq_qf_same_cat3_cart_g": sparse_seq_in_cond(max_score_cat3_id, user.seq_cart,lambda x: x.ct3_id, lambda x: x.goods_id,222, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_cart_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_cart,lambda x: x.ct3_id, lambda x: x.brand_id,223, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_order_s": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id,lambda x: x.spu_id, 224, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_order_g": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id,lambda x: x.goods_id, 225, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_order_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id, lambda x: x.brand_id, 226, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_collect_s": sparse_seq_in_cond(max_score_cat3_id, user.seq_collect, lambda x: x.ct3_id,lambda x: x.spu_id, 227, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_collect_g": sparse_seq_in_cond(max_score_cat3_id, user.seq_collect, lambda x: x.ct3_id,lambda x: x.goods_id, 228, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_collect_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_collect, lambda x: x.ct3_id,lambda x: x.brand_id, 229, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_cart_s": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_cart,lambda x: x.ct2_id,lambda x: x.spu_id, 230,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_cart_g": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_cart,lambda x: x.ct2_id,lambda x: x.goods_id, 231,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_cart_b": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_cart,lambda x: x.ct2_id,lambda x: x.brand_id, 232,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_order_s": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_order,lambda x: x.ct2_id,lambda x: x.spu_id, 234,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_order_g": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_order,lambda x: x.ct2_id,lambda x: x.goods_id, 235,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_order_b": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_order,lambda x: x.ct2_id,lambda x: x.brand_id, 236,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_collect_s": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_collect,lambda x: x.ct2_id,lambda x: x.spu_id, 237,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_collect_g": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_collect,lambda x: x.ct2_id,lambda x: x.goods_id, 238,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_collect_b": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_collect,lambda x: x.ct2_id,lambda x: x.brand_id, 239,fixed_length=50),

            # 以上是特征没有精简过的版本，20250224更改
            "qf_cross_user_sparse_seq_qf_same_cat2_cart_b": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_cart,lambda x: x.ct2_id,lambda x: x.brand_id, 232,fixed_length=50),
            "qf_cross_user_sparse_seq_qf_same_cat2_collect_b": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_collect,lambda x: x.ct2_id,lambda x: x.brand_id, 239,fixed_length=50),
            "qf_cross_user_sparse_seq_qf_same_cat2_order_b": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_order,lambda x: x.ct2_id,lambda x: x.brand_id, 236,fixed_length=50),
            "qf_cross_user_sparse_seq_qf_same_cat3_order_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id, lambda x: x.brand_id, 226, fixed_length=50),

        }
    )


def qf_cross_user_v2(feedback: QueryFeedbackSchema, user: UserSchema,fe: FeatureExtract):
    max_score_cat3_id = feedback.v3_max_score_cat3_id
    # max_score_cat3_male_id = feedback.v3_max_score_cat3_id_male
    max_score_brandsn = feedback.v3_max_score_brandsn
    v6_max_score_cat2_id = feedback.v6_max_score_cat2_id
    fe.save_by_dict(
        {
            # "qf_cross_user_sparse_seq_qf_same_cat3_clk_s": sparse_seq_in_cond(max_score_cat3_id, user.seq_click_v2,lambda x: x.ct3_id, lambda x: x.spu_id,240, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_clk_g": sparse_seq_in_cond(max_score_cat3_id, user.seq_click_v2, lambda x: x.ct3_id, lambda x: x.goods_id, 241, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat3_clk_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_click_v2, lambda x: x.ct3_id, lambda x: x.brand_id, 242, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_clk_s": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_click_v2,lambda x: x.ct2_id, lambda x: x.spu_id,243, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_clk_g": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_click_v2,lambda x: x.ct3_id, lambda x: x.goods_id,244, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_cat2_clk_b": sparse_seq_in_cond(v6_max_score_cat2_id, user.seq_click_v2,lambda x: x.ct3_id,lambda x: x.brand_id,245,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_brand_clk_cat3": sparse_seq_in_cond(max_score_brandsn, user.seq_click_v2, lambda x: x.brand_id, lambda x: x.ct3_id, 246, fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_brand_clk_cat2": sparse_seq_in_cond(max_score_brandsn, user.seq_click_v2,lambda x: x.brand_id,lambda x: x.ct2_id, 247,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_brand_clk_s": sparse_seq_in_cond(max_score_brandsn, user.seq_click_v2,lambda x: x.brand_id,lambda x: x.spu_id, 248,fixed_length=50),
            # "qf_cross_user_sparse_seq_qf_same_brand_clk_g": sparse_seq_in_cond(max_score_brandsn, user.seq_click_v2,lambda x: x.brand_id,lambda x: x.goods_id, 249,fixed_length=50),
            # 以上是特征没有精简过的版本，20250224更改
            "qf_cross_user_sparse_seq_qf_same_cat3_clk_g": sparse_seq_in_cond(max_score_cat3_id, user.seq_click_v2, lambda x: x.ct3_id, lambda x: x.goods_id, 241, fixed_length=50),
            "qf_cross_user_sparse_seq_qf_same_cat3_clk_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_click_v2, lambda x: x.ct3_id, lambda x: x.brand_id, 242, fixed_length=50),
            "qf_cross_user_sparse_seq_qf_same_brand_clk_cat3": sparse_seq_in_cond(max_score_brandsn, user.seq_click_v2, lambda x: x.brand_id, lambda x: x.ct3_id, 246, fixed_length=50),
            "qf_cross_user_sparse_seq_qf_same_brand_clk_cat2": sparse_seq_in_cond(max_score_brandsn, user.seq_click_v2,lambda x: x.brand_id,lambda x: x.ct2_id, 247,fixed_length=50),
        }
    )


def qf_cross_user_rt(feedback: QueryFeedbackSchema, user_rt: UserRTSchema,fe: FeatureExtract):
    max_score_cat3_id = feedback.v3_max_score_cat3_id
    max_score_cat3_male_id = feedback.v3_max_score_cat3_id_male
    max_score_cat3_female_id = feedback.v3_max_score_cat3_id_female
    max_score_brandsn = feedback.v3_max_score_brandsn
    v6_max_score_cat2_id = feedback.v6_max_score_cat2_id

    fe.save_by_dict(
        {
            # "qf_cross_user_rt_sparse_seq_same_cat3_clk_s": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.spu_id, 250, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3_clk_g": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.goods_id, 251, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3_clk_b": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.brand_id, 252, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3_cart_s": sparse_seq_in_cond(max_score_cat3_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.spu_id, 253, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3_cart_g": sparse_seq_in_cond(max_score_cat3_id,user_rt.user_add_cart_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.goods_id, 254,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3_cart_b": sparse_seq_in_cond(max_score_cat3_id,user_rt.user_add_cart_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.brand_id, 255,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3m_clk_s": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.spu_id,256, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3m_clk_g": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.goods_id,257, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3m_clk_b": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.brand_id,258, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3m_cart_s": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.spu_id, 259,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3m_cart_g": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.goods_id, 260,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3m_cart_b": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.brand_id, 261,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3f_clk_s": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.spu_id,262, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3f_clk_g": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.goods_id,263, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3f_clk_b": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.brand_id,264, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3f_cart_s": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.spu_id, 265,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3f_cart_g": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.goods_id, 266,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat3f_cart_b": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.brand_id, 267,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat2_clk_s": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct2_id, lambda x: x.spu_id,268, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat2_clk_g": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct2_id, lambda x: x.goods_id,269, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat2_clk_b": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct2_id, lambda x: x.brand_id,270, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat2_cart_s": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct2_id,lambda x: x.spu_id, 271,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat2_cart_g": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct2_id,lambda x: x.goods_id, 272,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_cat2_cart_b": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct2_id,lambda x: x.brand_id, 273,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_clk_cat3": sparse_seq_in_cond(max_score_brandsn,user_rt.user_click_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct3_id,274, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_clk_cat2": sparse_seq_in_cond(max_score_brandsn,user_rt.user_click_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct2_id,275, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_clk_s": sparse_seq_in_cond(max_score_brandsn,user_rt.user_click_item.item_info[:200],lambda x: x.brand_id,lambda x: x.spu_id,276,fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_clk_g": sparse_seq_in_cond(max_score_brandsn,user_rt.user_click_item.item_info[:200], lambda x: x.brand_id,lambda x: x.goods_id,277, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_cart_cat3": sparse_seq_in_cond(max_score_brandsn,user_rt.user_add_cart_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct3_id,278, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_cart_cat2": sparse_seq_in_cond(max_score_brandsn,user_rt.user_add_cart_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct2_id,279, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_cart_s": sparse_seq_in_cond(max_score_brandsn,user_rt.user_add_cart_item.item_info[:200],lambda x: x.brand_id,lambda x: x.spu_id,280, fixed_length=50),
            # "qf_cross_user_rt_sparse_seq_same_b_cart_g": sparse_seq_in_cond(max_score_brandsn,user_rt.user_add_cart_item.item_info[:200],lambda x: x.brand_id,lambda x: x.goods_id,281,fixed_length=50),
            # 以上是特征没有精简过的版本，20250224更改
            "qf_cross_user_rt_sparse_seq_same_b_cart_cat2": sparse_seq_in_cond(max_score_brandsn,user_rt.user_add_cart_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct2_id,279, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_b_cart_cat3": sparse_seq_in_cond(max_score_brandsn,user_rt.user_add_cart_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct3_id,278, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_b_clk_cat2": sparse_seq_in_cond(max_score_brandsn,user_rt.user_click_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct2_id,275, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_b_clk_cat3": sparse_seq_in_cond(max_score_brandsn,user_rt.user_click_item.item_info[:200],lambda x: x.brand_id,lambda x: x.ct3_id,274, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_b_clk_s": sparse_seq_in_cond(max_score_brandsn,user_rt.user_click_item.item_info[:200],lambda x: x.brand_id,lambda x: x.spu_id,276,fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat2_cart_b": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct2_id,lambda x: x.brand_id, 273,fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat2_clk_b": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct2_id, lambda x: x.brand_id,270, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat2_clk_s": sparse_seq_in_cond(v6_max_score_cat2_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct2_id, lambda x: x.spu_id,268, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3_clk_b": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.brand_id, 252, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3_clk_g": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.goods_id, 251, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3_clk_s": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.spu_id, 250, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3f_cart_b": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.brand_id, 267,fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3f_clk_s": sparse_seq_in_cond(max_score_cat3_female_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.spu_id,262, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3m_cart_b": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id,lambda x: x.brand_id, 261,fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3m_clk_b": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.brand_id,258, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3m_clk_g": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.goods_id,257, fixed_length=50),
            "qf_cross_user_rt_sparse_seq_same_cat3m_clk_s": sparse_seq_in_cond(max_score_cat3_male_id,user_rt.user_click_item.item_info[:200],lambda x: x.ct3_id, lambda x: x.spu_id,256, fixed_length=50),

        }
    )

