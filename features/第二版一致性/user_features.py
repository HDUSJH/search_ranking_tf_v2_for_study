# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.repeated import UI32List, UI64List
from fepie.frontend.ast.primitive import UI64, F32
from fepie.frontend.ast.save import FeatureExtract

from schema.UserEntity import UserSchema as USchema
from schema.query_process_info import QueryProcessInfoSchema as QPSchema
from schema.userRT import UserRTSchema as URTSchema


def create_user_features(usr: USchema, urt: URTSchema, qp: QPSchema, fe: FeatureExtract):
    def _fetch_seq_in_seq(seq_search, seq_cond, search_func, fetch_func, len_search=100, res_type=UI64List):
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
        # sparse，对应的用户底表：vipvw.v_ads_tess_user_entity
        "sparse_1": sparse(usr.user_id, col_id=1),  # 用户ID
        "sparse_2": sparse(usr.gender, col_id=2),  # 用户性别. 1：男(20%)，2：女(69%)，NULL：未知(11%)
        "sparse_3": sparse(segment(usr.age, [0, 14, 25, 30, 35, 40, 45, 50, 60], start=-1), col_id=3),  # 用户年龄，从15~70岁的范围， [0,20,25,30,35,40,45,50,60]
        "sparse_4": sparse(usr.province_id, 4),  # 省份ID。共有37个（包括了0和NULL）
        "sparse_5": sparse(usr.city_id, 5),  # 城市ID，共有 366个ID
        "sparse_6": sparse(usr.area_id, 6),  # 城市ID，共有 516个ID
        "sparse_7": sparse(usr.city_level, 7),  # 城市等级，共有6种类型
        "sparse_8": sparse(segment(usr.register_days, [0, 7, 30, 60, 180, 360, 720, 1080, 1440, 1800, 2160], start=-1), 8),  # 注册天数，做了10个分桶
        "sparse_9": sparse(segment(usr.vmark, [0, 100, 150, 200, 250, 470, 690, 950, 1335, 1840, 2580, 3750, 5970, 11090, 16120, 31120], start=-1), 9),  # vmark 分桶，15个桶
        "sparse_10": sparse(usr.vmark_name, 10),  # vmark name 共有三种类型：白金卡会员，金卡会员，银卡会员
        "sparse_11": sparse(usr.is_svip, 11),  # 两种值类型：0和1
        "sparse_12": sparse(segment(usr.v_coin, [0, 3, 5, 7, 9, 19, 47, 103, 436], start=-1), 12),  # 共有 8 个分桶
        "sparse_13": sparse(segment(usr.visit_days, [0, 1, 2, 5, 10, 20, 30, 60, 120], start=-1), 13),  # 共有 9 个分桶
        "sparse_14": sparse(segment(usr.buy_days, [0,7,14,30,45,90,120,180,360], start=-1), 14), # 这里是距离上次购买过去的天数，共有 8 个分桶
        "sparse_15": sparse(segment(usr.browse_goods_cnt_30d, [0,1,3,5,8,13,21,33,55,106], start=-1), 15), # 足迹的商品数据， 共有 10 个分桶
        "sparse_16": sparse(segment(usr.collect_goods_cnt_30d, [0,1,2,3,5,7,12,25], start=-1), 16), # 在售商品收藏数， 共有 8 个分桶
        "sparse_17": sparse(segment(usr.collect_brandsn_cnt, [0,1,2,3,4,7,11,19,40], start=-1), 17),  # 品牌收藏数， 共有8 个分桶
        "sparse_18": sparse(segment(usr.order_amt_90d, [0.000001,27.1,41.0,59.2,75.0,89.4,106.5,128.6,160.0,196,228.0,500.0,1000.0], start=-1), 18),
        "sparse_19": sparse(segment(usr.cart_amt_90d, [0.000001,27.1,41.0,59.2,75.0,89.4,106.5,128.6,160.0,196,228.0,500.0,1000.0], start=-1), 19),
        "sparse_20": sparse(segment(usr.click2order_rate_90d, [0.000001,0.0061,0.0087,0.014,0.019,0.026,0.035,0.046,0.062,0.086,0.13,0.25], start=-1), 20),
        "sparse_21": sparse(segment(usr.cart2order_rate_90d, [0.000001,0.05,0.10,0.15,0.2,0.25,0.30,0.35,0.5,0.75], start=-1), 21),
        "sparse_22": sparse(segment(usr.reject_rate_90d, [0.000001,0.03,0.06,0.08,0.12,0.25,0.30,0.4,0.6], start=-1), 22),
        "sparse_23": sparse(segment(usr.order_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1), 23),
        "sparse_24": sparse(segment(usr.coupon_cnt_90d, [0, 1, 2, 3, 4, 5, 8, 10, 20, 30], start=-1), 24),
        "saprse_25": sparse(usr.gender, segment(usr.age, [0, 20, 25, 30, 35, 40, 45, 50, 60], start=-1), col_id=25),
        "sparse_26": sparse(segment(usr.coupon_cnt_90d/usr.order_cnt_90d, [0.000001,0.25,0.363,0.492,0.5,0.6,0.666,0.75,0.818,0.92,1.0,1.142,1.333,1.625,2.0], start=-1), 26),
        # sparse_seq
        "sparse_seq_usr_clk_spu": sparse_seq(usr.seq_click, col_id=102, fixed_length=50, field_func=lambda x: x.spu_id),  # spuId 的数量：2567609
        "sparse_seq_usr_clk_cat3": sparse_seq(usr.seq_click, col_id=103, fixed_length=50, field_func=lambda x: x.ct3_id),  # cat3的数量： 1973
        "sparse_seq_usr_clk_brand_id": sparse_seq(usr.seq_click, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),  # brand_id 的数量： 11143
        "sparse_seq_collect_brandsn": sparse_seq(usr.seq_collect_brandsn, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),  # 用户最近收藏品牌序列(截断50个)，缺失25.5%，平均长度16

        "sparse_seq_usr_cart_spu": sparse_seq(usr.seq_cart, col_id=102, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_usr_cart_cat3": sparse_seq(usr.seq_cart, col_id=103, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_usr_cart_brand": sparse_seq(usr.seq_cart, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),
        "sparse_seq_usr_prefer_cat3": sparse_seq(usr.prefer_cat3, col_id=103, fixed_length=50),

        "sparse_seq_usr_collect_spu": sparse_seq(usr.seq_collect, col_id=102, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_usr_collect_cat3": sparse_seq(usr.seq_collect, col_id=103, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_usr_collect_brand": sparse_seq(usr.seq_collect, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_usr_order_spu": sparse_seq(usr.seq_order, col_id=102, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_usr_order_cat3": sparse_seq(usr.seq_order, col_id=103, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_usr_order_brand": sparse_seq(usr.seq_order, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),

        # 用户消费习惯
        "sparse_seq_usr_prefer_sellpoint": sparse_seq(usr.prefer_sellpoint, col_id=110, fixed_length=50),  # 9个分桶
        "sparse_seq_user_prefer_style": sparse_seq(usr.prefer_style, col_id=111, fixed_length=50),

        # the above is new added
        ################################################################################################################

        # hard search的用户行为序列
        "sparse_seq_qu_usr_clk_spu": sparse_seq(
            _fetch_seq_in_seq(usr.seq_click, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List),
            col_id=102,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_clk_cat3": sparse_seq(
            _fetch_seq_in_seq(usr.seq_click, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List),
            col_id=103,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_clk_brand": sparse_seq(
            _fetch_seq_in_seq(usr.seq_click, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List),
            col_id=104,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_cart_spu": sparse_seq(
            _fetch_seq_in_seq(usr.seq_cart, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List),
            col_id=102,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_cart_cat3": sparse_seq(
            _fetch_seq_in_seq(usr.seq_cart, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List),
            col_id=103,
            fixed_length=50
        ),
        "sparse_seq_qu_usr_cart_brand": sparse_seq(
            _fetch_seq_in_seq(usr.seq_cart, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List),
            col_id=104,
            fixed_length=50
        ),

        "dense_1": cast(truncate(usr.order_amt_90d, 2, 2000), F32),

    }

    # UserRT
    features_urt = {
        "sparse_seq_urt_clk_goods": sparse_seq(urt.user_click_item.item_info, col_id=101, fixed_length=50, field_func=lambda x: x.goods_id),
        "sparse_seq_urt_clk_spu": sparse_seq(urt.user_click_item.item_info, col_id=102, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_urt_clk_cat3": sparse_seq(urt.user_click_item.item_info, col_id=103, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_urt_clk_brand": sparse_seq(urt.user_click_item.item_info, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_urt_cart_goods": sparse_seq(urt.user_add_cart_item.item_info, col_id=101, fixed_length=50, field_func=lambda x: x.goods_id),
        "sparse_seq_urt_cart_spu": sparse_seq(urt.user_add_cart_item.item_info, col_id=102, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_urt_cart_cat3": sparse_seq(urt.user_add_cart_item.item_info, col_id=103, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_urt_cart_brand": sparse_seq(urt.user_add_cart_item.item_info, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_urt_order_goods": sparse_seq(urt.user_order_item.item_info, col_id=101, fixed_length=50, field_func=lambda x: x.goods_id),
        "sparse_seq_urt_order_spu": sparse_seq(urt.user_order_item.item_info, col_id=102, fixed_length=50, field_func=lambda x: x.spu_id),
        "sparse_seq_urt_order_cat3": sparse_seq(urt.user_order_item.item_info, col_id=103, fixed_length=50, field_func=lambda x: x.ct3_id),
        "sparse_seq_urt_order_brand": sparse_seq(urt.user_order_item.item_info, col_id=104, fixed_length=50, field_func=lambda x: x.brand_id),

        "sparse_seq_urt_prefer_brand": sparse_seq(urt.user_like_brand.brand_id, col_id=104, fixed_length=50),
        "sparse_seq_prefer_ct3": sparse_seq(urt.user_like_ct3.ct3_id, col_id=103, fixed_length=50),
        "user_seq_query": sparse_seq(urt.user_query_info.query_info, col_id=201, fixed_length=50, field_func=lambda x: x.query),

        "sparse_seq_qu_urt_clk_goods": sparse_seq(
            _fetch_seq_in_seq(urt.user_click_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.goods_id, len_search=100, res_type=UI64List),
            col_id=101,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_clk_spu": sparse_seq(
            _fetch_seq_in_seq(urt.user_click_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List),
            col_id=102,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_clk_cat3": sparse_seq(
            _fetch_seq_in_seq(urt.user_click_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List),
            col_id=103,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_clk_brand": sparse_seq(
            _fetch_seq_in_seq(urt.user_click_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List),
            col_id=104,
            fixed_length=50
        ),

        "sparse_seq_qu_urt_cart_goods": sparse_seq(
            _fetch_seq_in_seq(urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.goods_id, len_search=100, res_type=UI64List),
            col_id=101,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_cart_spu": sparse_seq(
            _fetch_seq_in_seq(urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List),
            col_id=102,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_cart_cat3": sparse_seq(
            _fetch_seq_in_seq(urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.ct3_id, len_search=100, res_type=UI32List),
            col_id=103,
            fixed_length=50
        ),
        "sparse_seq_qu_urt_cart_brand": sparse_seq(
            _fetch_seq_in_seq(urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.brand_id, len_search=100, res_type=UI32List),
            col_id=104,
            fixed_length=50
        ),

        "sparse_seq_qu_urt_like_spu": sparse_seq(
            _fetch_seq_in_seq(urt.user_like_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List),
            col_id=102,
            fixed_length=50
        ),

        "sparse_seq_qu_urt_cart_spu": sparse_seq(
            _fetch_seq_in_seq(urt.user_add_cart_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List),
            col_id=102,
            fixed_length=50
        ),

        "sparse_seq_qu_urt_order_spu": sparse_seq(
            _fetch_seq_in_seq(urt.user_order_item.item_info, qp.query_process_result.cat3, lambda x: x.ct3_id, lambda x: x.spu_id, len_search=100, res_type=UI64List),
            col_id=102,
            fixed_length=50
        ),

    }

    features.update(features_usr)
    features.update(features_urt)
    fe.save_by_dict(features)
