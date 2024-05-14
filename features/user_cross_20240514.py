
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract

from schema.suggest_query import SuggestQuerySchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.userRT import UserRTSchema
from schema.UserEntity import UserSchema
# from schema.common_user_entity import UserSchema
# from schema.context import ContextSchema


def create_user_cross_query_feedback(feedback: QueryFeedbackSchema, user: UserSchema, fe: FeatureExtract):
    # max_score_cat3_id = feedback.v3_max_score_cat3_id
    max_score_cat3_id = feedback.max_score_cat3_id
    # max_score_cat3_male_id = feedback.v3_max_score_cat3_id_male
    # max_score_cat3_female_id = feedback.v3_max_score_cat3_id_female
    # max_score_brandsn = feedback.v3_max_score_brandsn
    max_score_brandsn = feedback.max_score_brandsn

    fe.save_by_dict(
        {
            # "sparse_seq_fb_clk90_g": sparse_seq_in_cond(max_score_cat3_id, fetch_seq_time_interval(user.seq_click[:200], context.timestamp, 91), lambda x: x.ct3_id, lambda x: x.goods_id, 601, fixed_length=50),
            # "sparse_seq_fb_clk90_s": sparse_seq_in_cond(max_score_cat3_id, fetch_seq_time_interval(user.seq_click[:200], context.timestamp, 91), lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            "sparse_seq_fb_clk_2year_c": sparse_seq_in_cond(max_score_brandsn, user.seq_click[:200], lambda x: x.brand_id, lambda x: x.ct3_id, 609, fixed_length=50),
            "sparse_seq_fb_clk_2year_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_click[:200], lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),

            "sparse_seq_fb_cart_2yaer_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_cart[:200], lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),
            "sparse_seq_fb_cart_2yaer_c": sparse_seq_in_cond(max_score_brandsn, user.seq_cart[:200], lambda x: x.brand_id, lambda x: x.ct3_id, 609, fixed_length=50),

            "sparse_seq_fb_ord_2year_s": sparse_seq_in_cond(max_score_brandsn, user.seq_order,lambda x: x.brand_id, lambda x: x.ct3_id, 609, fixed_length=50),
            "sparse_seq_fb_ord_2year_c": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id, lambda x: x.ct3_id, 609, fixed_length=50),
            "sparse_seq_fb_ord_2year_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),

            # "sparse_seq_fb_clk_history_s": sparse_seq_in_cond(max_score_cat3_id, user.seq_history_click,lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            # "sparse_seq_fb_clk_history_c": sparse_seq_in_cond(max_score_cat3_id, user.seq_history_click, lambda x: x.ct3_id, lambda x: x.ct3_id, 609, fixed_length=50),
            # "sparse_seq_fb_clk_history_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_history_click, lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),

            # "sparse_seq_fb_ord_history_s": sparse_seq_in_cond(max_score_cat3_id, user.seq_history_order,lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            # "sparse_seq_fb_ord_history_c": sparse_seq_in_cond(max_score_cat3_id, user.seq_history_order, lambda x: x.ct3_id, lambda x: x.ct3_id, 609, fixed_length=50),
            # "sparse_seq_fb_ord_history_b": sparse_seq_in_cond(max_score_cat3_id, user.seq_history_order, lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),


            # "sparse_seq_query_feedback_same_cat3_clk_gid": sparse_seq_in_cond(max_score_cat3_id, user.seq_click, lambda x: x.ct3_id, lambda x: x.goods_id, 601, fixed_length=50),
            # "sparse_seq_query_feedback_same_cat3_clk_spu": sparse_seq_in_cond(max_score_cat3_id, user.seq_click, lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            # "sparse_seq_query_feedback_same_cat3_clk_brand": sparse_seq_in_cond(max_score_cat3_id, user.seq_click, lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),
            #
            # "sparse_seq_query_feedback_same_cat3_lik_spu": sparse_seq_in_cond(max_score_cat3_id, user.seq_cart, lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            # "sparse_seq_query_feedback_same_cat3_lik_brand": sparse_seq_in_cond(max_score_cat3_id, user.seq_cart, lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),
            #
            # "sparse_seq_query_feedback_same_cat3_cart_spu": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            # "sparse_seq_query_feedback_same_cat3_cart_brand": sparse_seq_in_cond(max_score_cat3_id, user.seq_order, lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),
        }
    )


def create_user_rt_cross_query_feedback(feedback: QueryFeedbackSchema, user_rt: UserRTSchema, fe: FeatureExtract):
    # max_score_cat3_id = feedback.v3_max_score_cat3_id
    max_score_cat3_id = feedback.max_score_cat3_id
    # max_score_cat3_male_id = feedback.v3_max_score_cat3_id_male
    # max_score_cat3_female_id = feedback.v3_max_score_cat3_id_female
    # max_score_brandsn = feedback.v3_max_score_brandsn
    fe.save_by_dict(
        {
            # "sparse_seq_fb_clkrt_g": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.goods_id, 601, fixed_length=50),
            # "sparse_seq_fb_clkrt_s": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            "sparse_seq_fb_clkrt_c": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.ct3_id, 609, fixed_length=50),
            "sparse_seq_fb_clkrt_b": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_click_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.brand_id, 611, fixed_length=50),

            "sparse_seq_fb_lkert_s": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_like_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            "sparse_seq_fb_lkert_c": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_like_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.ct3_id, 609, fixed_length=50),

            "sparse_seq_fb_crtrt_s": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            "sparse_seq_fb_crtrt_c": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_add_cart_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.ct3_id, 609, fixed_length=50),

            "sparse_seq_fb_ordrt_s": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_order_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.spu_id, 602, fixed_length=50),
            "sparse_seq_fb_ordrt_c": sparse_seq_in_cond(max_score_cat3_id, user_rt.user_order_item.item_info[:200], lambda x: x.ct3_id, lambda x: x.ct3_id, 609, fixed_length=50),

        }
    )

def create_user_cross_suggest_query(query: SuggestQuerySchema, user: UserSchema, fe: FeatureExtract):

    fe.save_by_dict(
        {

            "sparse_750": sparse(match_in(query.max_cat1_id, user.cat1_purchase_level), col_id=750),
            "sparse_751": sparse(match_in(query.max_cat2_id, user.prefer_cat2), col_id=751),
            "sparse_752": sparse(match_in(query.max_cat3_id, user.prefer_cat3), col_id=752),
            # "sparse_754": sparse(match_size(query.goods_1d_lst.to_set(), fetch_set(user.seq_click[:200], lambda x: x.goods_id, UI64Set)), col_id=754),
            # "sparse_755": sparse(match_size(query.goods_1d_lst.to_set(), fetch_set(user.seq_cart[:200], lambda x: x.goods_id, UI64Set)), col_id=755),
            # "sparse_756": sparse(match_size(query.goods_1d_lst.to_set(), fetch_set(user.seq_collect[:200], lambda x:x.goods_id, UI64Set)), col_id=756),
            # "sparse_757": sparse(match_size(query.goods_1d_lst.to_set(), fetch_set(user.seq_order[:200], lambda x: x.goods_id, UI64Set)), col_id=757),
            #
            # "sparse_758": sparse(match_size(query.spu_1d_lst.to_set(), fetch_set(user.seq_click[:200], lambda x: x.spu_id, UI64Set)), col_id=758),
            # "sparse_759": sparse( match_size(query.spu_1d_lst.to_set(), fetch_set(user.seq_cart[:200], lambda x: x.spu_id, UI64Set)), col_id=759),
            # "sparse_760": sparse(match_size(query.spu_1d_lst.to_set(), fetch_set(user.seq_collect[:200], lambda x: x.spu_id, UI64Set)), col_id=760),
            # "sparse_761": sparse(match_size(query.spu_1d_lst.to_set(), fetch_set(user.seq_order[:200], lambda x: x.spu_id, UI64Set)), col_id=761),

            "sparse_762": sparse(query.sex_flag, user.gender, col_id=762),
            # "sparse_763": sparse(query.sex_flag, user.city_level, col_id=763),
            # "sparse_764": sparse(query.sex_flag, user.constellation, col_id=764),
            "sparse_765": sparse(query.sex_flag, user.vmark_name, col_id=765),
            # "sparse_766": sparse(query.sex_flag, user.is_svip, col_id=766),
            "sparse_767": sparse(query.query_type_name, user.gender, col_id=767),
            "sparse_768": sparse(query.query_type_name, user.city_level, col_id=768),
            "sparse_769": sparse(query.query_type_name, user.constellation, col_id=769),
            "sparse_770": sparse(query.query_type_name, user.vmark_name, col_id=770),
            "sparse_771": sparse(query.query_type_name, user.is_svip, col_id=771),
            "sparse_772": sparse(query.max_cat1_name, user.gender, col_id=772),
            "sparse_773": sparse(query.max_cat1_name, user.city_level, col_id=773),
            "sparse_774": sparse(query.max_cat1_name, user.constellation, col_id=774),
            "sparse_775": sparse(query.max_cat1_name, user.vmark_name, col_id=775),
            "sparse_776": sparse(query.max_cat1_name, user.is_svip, col_id=776),
            "sparse_777": sparse(query.max_cat2_name, user.gender, col_id=777),
            "sparse_778": sparse(query.max_cat2_name, user.city_level, col_id=778),
            # "sparse_779": sparse(query.max_cat2_name, user.constellation, col_id=779),
            "sparse_780": sparse(query.max_cat2_name, user.vmark_name, col_id=780),
            # "sparse_781": sparse(query.max_cat2_name, user.is_svip, col_id=781),
            "sparse_782": sparse(query.max_cat3_name, user.gender, col_id=782),
            "sparse_783": sparse(query.max_cat3_name, user.city_level, col_id=783),
            "sparse_784": sparse(query.max_cat3_name, user.constellation, col_id=784),
            "sparse_785": sparse(query.max_cat3_name, user.vmark_name, col_id=785),
            "sparse_786": sparse(query.max_cat3_name, user.is_svip, col_id=786),
            # "sparse_787": sparse(query.query_cat, user.gender, col_id=787),
            "sparse_788": sparse(query.query_cat, user.city_level, col_id=788),
            "sparse_789": sparse(query.query_cat, user.constellation, col_id=789),
            "sparse_790": sparse(query.query_cat, user.vmark_name, col_id=790),
            # "sparse_791": sparse(query.query_cat, user.is_svip, col_id=791),
            "sparse_962": sparse(user.user_id, query.query, col_id=962),

        }
    )


def create_user_rt_cross_suggest_query(query: SuggestQuerySchema, user_rt: UserRTSchema, fe: FeatureExtract):
    fe.save_by_dict(
        {
            "sparse_801": sparse(match_in(query.max_cat3_id, user_rt.user_like_ct3.ct3_id), col_id=801),
            "sparse_802": sparse(match_in(query.max_cat2_id, user_rt.user_like_ct2.ct2_id), col_id=802),

            # "sparse_804": sparse(match_size(query.goods_1d_lst.to_set(), fetch_set(user_rt.user_click_item.item_info[:50],lambda x: x.goods_id, UI64Set)), col_id=804),
            "sparse_805": sparse(match_in(query.max_cat3_id, user_rt.user_click_item.item_info[:50], field_func=lambda x: x.ct3_id), col_id=805),
            # "sparse_807": sparse(match_size(query.goods_1d_lst.to_set(), fetch_set(user_rt.user_like_item.item_info[:50],lambda x: x.goods_id, UI64Set)), col_id=807),
            # "sparse_809": sparse(match_size(query.brandsn_1d_lst.to_set(), fetch_set(user_rt.user_like_item.item_info[:50],lambda x: x.brand_sn, UI32Set)), col_id=809),
            # "sparse_810": sparse(match_size(query.goods_1d_lst.to_set(), fetch_set(user_rt.user_add_cart_item.item_info[:50],lambda x: x.goods_id, UI64Set)), col_id=810),
            # "sparse_812": sparse(match_size(query.brandsn_1d_lst.to_set(), fetch_set(user_rt.user_add_cart_item.item_info[:50],lambda x: x.brand_sn, UI32Set)), col_id=812),
            "sparse_951": sparse(match_in(query.query, user_rt.user_query_info.query_info[:50], field_func=lambda x: x.query), col_id=951)

        }
    )

