# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.primitive import F32
from fepie.frontend.ast.repeated import F32List, F64List, StringList, UI32List, UI64List
from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.search_item_statistic import SearchItemStaSchema


def create_item_neg_features(item: ISchema, item_ext: IESchema, item_stat: SearchItemStaSchema, fe: FeatureExtract):
    features = dict()

    # Item
    features_item = {
        # sparse
        "sparse_301_n": sparse(item.goods_id, col_id=301),  # goods_id
        "sparse_302_n": sparse(item.spu_info.spu_id, col_id=302),  # spu_id
        "sparse_303_n": sparse(item.cat1_id, col_id=303),  # 一级类目id
        "sparse_304_n": sparse(item.cat2_id, col_id=304),  # 二级类目id
        "sparse_305_n": sparse(item.cat3_id, col_id=305),  # 三级类目id
        "sparse_306_n": sparse(item.brandsn, col_id=306),  # 品牌sn
        "sparse_307_n": sparse(item.brandsn_level, col_id=307),  # 品牌等级
        "sparse_308_n": sparse(item.spu_info.is_new, col_id=308),  # 是否新款
        "sparse_309_n": sparse(item.spu_info.is_hot, col_id=309),  # 是否爆款
        "sparse_310_n": sparse(item.spu_info.is_vip_special, col_id=310),  # 是否唯品会专供
        "sparse_311_n": sparse(item.cd_level, col_id=311),  # 穿戴品牌等级
        "sparse_312_n": sparse(item.bp_level, col_id=312),  # 标品品牌等级
        "sparse_313_n": sparse(item.cat1_brand_label, col_id=313),  # 品牌聚类标签

        "sparse_320_n": sparse(
            item.cat2_id,
            segment(item.goods_price_info.arrival_price, bucket=[0.000001, 25.0, 36.0, 47.4, 59.0, 69.0, 80.0, 94.0, 107.0, 121.0, 139.0, 158.0, 179.0, 205.02, 241.0, 288.0, 349.0, 444.6, 599.0, 999.0]),
            col_id=320
        ),
        "sparse_321_n": sparse(
            item.cat2_id,
            segment(item.goods_appraise_info.comments_satisfied_ratio, bucket=[0.000001, 0.5, 0.67, 0.75, 0.86, 0.90, 0.95, 0.96, 0.97, 0.98, 0.99]),
            col_id=321
        ),
        "sparse_322_n": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_count_30d, bucket=[0, 1, 3, 7, 13, 22, 34, 51, 73, 102, 141, 193, 265, 365, 509, 724, 1065, 1664, 2879, 6245]),
            col_id=322
        ),
        "sparse_323_n": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.add_cart_count_30d, bucket=[0, 1, 3, 7, 14, 27, 51, 106, 281]),
            col_id=323
        ),
        "sparse_324_n": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_order_rate_30d, bucket=[0.000001, 0.001, 0.004, 0.006, 0.008, 0.01, 0.012, 0.015, 0.017, 0.021, 0.026, 0.032, 0.04, 0.052, 0.073, 0.114, 0.25]),
            col_id=324
        ),

        # sparse_seq
        "sparse_seq_spu_age_n": sparse_seq(item.spu_info.spu_age, col_id=330, fixed_length=50),  # 商品适用年龄
        "sparse_seq_spu_gender_n": sparse_seq(item.spu_info.gender, col_id=331, fixed_length=50),  # 商品适用性别
        "sparse_seq_spu_season_n": sparse_seq(item.spu_info.suit_season, col_id=332, fixed_length=50),  # 商品适用季节
        "sparse_seq_spu_words_n": sparse_seq(item.spu_info.spu_item, col_id=201, fixed_length=50),  # 商品物品词
        "sparse_seq_spu_sellpoint_n": sparse_seq(item.spu_info.spu_sellpoint, col_id=334, fixed_length=50),  # 商品卖点
        "sparse_seq_spu_main_prod_id_n": sparse_seq(item.spu_info.main_prod_id_st, col_id=335, fixed_length=50),  # 商品主产品词id
        "sparse_seq_spu_ext_prod_id_n": sparse_seq(item.spu_info.ext_prod_id_lst, col_id=335, fixed_length=50),  # 商品副产品词id
        "sparse_seq_spu_prop_id_n": sparse_seq(item.spu_info.property_id_lst, col_id=335, fixed_length=50),  # 商品属性词id
        "sparse_seq_item_pic_color_n": sparse_seq(item.pic_info.color, col_id=338, fixed_length=50),  # 商品颜色
        "sparse_seq_item_pic_size_n": sparse_seq(item.pic_info.size, col_id=339, fixed_length=50),  # 商品尺码
        "sparse_seq_item_crowd_n": sparse_seq(item.spu_applicable_gender, col_id=340, fixed_length=50),  # 商品适用性别/人群

        "sparse_seq_item_vkg_tags_g1_n": sparse_seq(item.tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g2_n": sparse_seq(item.mining_tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g3_n": sparse_seq(item.cat3_important_tag, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),

        #####################################################################################################################################
        #####################################################################################################################################
        # 新增特征 at 20230731
        "sparse_has_video_n": sparse(item.pic_info.has_video, col_id=342),
        "sparse_pic_num_n": sparse(segment(item.pic_info.pic_num, [0, 1, 2, 3, 4, 10, 20, 50, 100], start=-1), col_id=343),

        "sparse_pv_ctr_smooth_n": sparse(item_stat.bucket_pv_ctr_smooth, col_id=1001),
        "sparse_pv_car_smooth_n": sparse(item_stat.bucket_pv_car_smooth, col_id=1002),
        "sparse_pv_cvr_smooth_n": sparse(item_stat.bucket_pv_cvr_smooth, col_id=1003),
        "sparse_pv_ctcvr_smooth_n": sparse(item_stat.bucket_pv_ctcvr_smooth, col_id=1004),

        "sparse_uv_ctr_smooth_n": sparse(item_stat.bucket_uv_ctr_smooth, col_id=1005),
        "sparse_uv_car_smooth_n": sparse(item_stat.bucket_uv_car_smooth, col_id=1006),
        "sparse_uv_cvr_smooth_n": sparse(item_stat.bucket_uv_cvr_smooth, col_id=1007),
        "sparse_uv_ctcvr_smooth_n": sparse(item_stat.bucket_uv_ctcvr_smooth, col_id=1008),

        "sparse_pv_ctr_30d_n": sparse(item_stat.pv_ctr_30d, col_id=1009),
        "sparse_pv_car_30d_n": sparse(item_stat.pv_car_30d, col_id=1010),
        "sparse_pv_cvr_30d_n": sparse(item_stat.pv_cvr_30d, col_id=1011),
        "sparse_pv_ctcvr_30d_n": sparse(item_stat.pv_ctcvr_30d, col_id=1012),

        "sparse_pv_ctr_5d_n": sparse(item_stat.pv_ctr_5d, col_id=1013),
        "sparse_pv_car_5d_n": sparse(item_stat.pv_car_5d, col_id=1014),
        "sparse_pv_cvr_5d_n": sparse(item_stat.pv_cvr_5d, col_id=1015),
        "sparse_pv_ctcvr_5d_n": sparse(item_stat.pv_ctcvr_5d, col_id=1016),

        "sparse_pv_ctr_1d_n": sparse(item_stat.pv_ctr_1d, col_id=1017),
        "sparse_pv_car_1d_n": sparse(item_stat.pv_car_1d, col_id=1018),
        "sparse_pv_cvr_1d_n": sparse(item_stat.pv_cvr_1d, col_id=1019),
        "sparse_pv_ctcvr_1d_n": sparse(item_stat.pv_ctcvr_1d, col_id=1020),

        "sparse_uv_ctr_30d_n": sparse(item_stat.uv_ctr_30d, col_id=1021),
        "sparse_uv_car_30d_n": sparse(item_stat.uv_car_30d, col_id=1022),
        "sparse_uv_cvr_30d_n": sparse(item_stat.uv_cvr_30d, col_id=1023),
        "sparse_uv_ctcvr_30d_n": sparse(item_stat.uv_ctcvr_30d, col_id=1024),

        "sparse_uv_ctr_5d_n": sparse(item_stat.uv_ctr_5d, col_id=1025),
        "sparse_uv_car_5d_n": sparse(item_stat.uv_car_5d, col_id=1026),
        "sparse_uv_cvr_5d_n": sparse(item_stat.uv_cvr_5d, col_id=1027),
        "sparse_uv_ctcvr_5d_n": sparse(item_stat.uv_ctcvr_5d, col_id=1028),

        "sparse_uv_ctr_1d_n": sparse(item_stat.uv_ctr_1d, col_id=1029),
        "sparse_uv_car_1d_n": sparse(item_stat.uv_car_1d, col_id=1030),
        "sparse_uv_cvr_1d_n": sparse(item_stat.uv_cvr_1d, col_id=1031),
        "sparse_uv_ctcvr_1d_n": sparse(item_stat.uv_ctcvr_1d, col_id=1032),

        "dense_pv_ctr_smooth_n": cast(item_stat.pv_ctr_smooth, F32),
        "dense_pv_car_smooth_n": cast(item_stat.pv_car_smooth, F32),
        "dense_pv_cvr_smooth_n": cast(item_stat.pv_cvr_smooth, F32),
        "dense_pv_ctcvr_smooth_n": cast(item_stat.pv_ctcvr_smooth, F32),

        "dense_uv_ctr_smooth_n": cast(item_stat.uv_ctr_smooth, F32),
        "dense_uv_car_smooth_n": cast(item_stat.uv_car_smooth, F32),
        "dense_uv_cvr_smooth_n": cast(item_stat.uv_cvr_smooth, F32),
        "dense_uv_ctcvr_smooth_n": cast(item_stat.uv_ctcvr_smooth, F32),

        "dense_pv_ctr_30d_n": cast(item_stat.pv_ctr_30d, F32),
        "dense_pv_car_30d_n": cast(item_stat.pv_car_30d, F32),
        "dense_pv_cvr_30d_n": cast(item_stat.pv_cvr_30d, F32),
        "dense_pv_ctcvr_30d_n": cast(item_stat.pv_ctcvr_30d, F32),

        "dense_pv_ctr_5d_n": cast(item_stat.pv_ctr_5d, F32),
        "dense_pv_car_5d_n": cast(item_stat.pv_car_5d, F32),
        "dense_pv_cvr_5d_n": cast(item_stat.pv_cvr_5d, F32),
        "dense_pv_ctcvr_5d_n": cast(item_stat.pv_ctcvr_5d, F32),

        "dense_pv_ctr_1d_n": cast(item_stat.pv_ctr_1d, F32),
        "dense_pv_car_1d_n": cast(item_stat.pv_car_1d, F32),
        "dense_pv_cvr_1d_n": cast(item_stat.pv_cvr_1d, F32),
        "dense_pv_ctcvr_1d_n": cast(item_stat.pv_ctcvr_1d, F32),

        "dense_uv_ctr_30d_n": cast(item_stat.uv_ctr_30d, F32),
        "dense_uv_car_30d_n": cast(item_stat.uv_car_30d, F32),
        "dense_uv_cvr_30d_n": cast(item_stat.uv_cvr_30d, F32),
        "dense_uv_ctcvr_30d_n": cast(item_stat.uv_ctcvr_30d, F32),

        "dense_uv_ctr_5d_n": cast(item_stat.uv_ctr_5d, F32),
        "dense_uv_car_5d_n": cast(item_stat.uv_car_5d, F32),
        "dense_uv_cvr_5d_n": cast(item_stat.uv_cvr_5d, F32),
        "dense_uv_ctcvr_5d_n": cast(item_stat.uv_ctcvr_5d, F32),

        "dense_uv_ctr_1d_n": cast(item_stat.uv_ctr_1d, F32),
        "dense_uv_car_1d_n": cast(item_stat.uv_car_1d, F32),
        "dense_uv_cvr_1d_n": cast(item_stat.uv_cvr_1d, F32),
        "dense_uv_ctcvr_1d_n": cast(item_stat.uv_ctcvr_1d, F32),

        "sparse_click_pv_30d_n": sparse(item_stat.bucket_click_pv_30d, col_id=1033),
        "sparse_cart_pv_30d_n": sparse(item_stat.bucket_cart_pv_30d, col_id=1034),
        "sparse_order_pv_30d_n": sparse(item_stat.bucket_order_pv_30d, col_id=1035),
        "sparse_click_pv_5d_n": sparse(item_stat.bucket_click_pv_5d, col_id=1036),
        "sparse_cart_pv_5d_n": sparse(item_stat.bucket_cart_pv_5d, col_id=1037),
        "sparse_order_pv_5d_n": sparse(item_stat.bucket_order_pv_5d, col_id=1038),
        "sparse_click_pv_1d_n": sparse(item_stat.bucket_click_pv_1d, col_id=1039),
        "sparse_cart_pv_1d_n": sparse(item_stat.bucket_cart_pv_1d, col_id=1040),

        "sparse_click_uv_30d_n": sparse(item_stat.bucket_click_uv_30d, col_id=1041),
        "sparse_cart_uv_30d_n": sparse(item_stat.bucket_cart_uv_30d, col_id=1042),
        "sparse_order_uv_30d_n": sparse(item_stat.bucket_order_uv_30d, col_id=1043),
        "sparse_click_uv_5d_n": sparse(item_stat.bucket_click_uv_5d, col_id=1044),
        "sparse_cart_uv_5d_n": sparse(item_stat.bucket_cart_uv_5d, col_id=1045),
        "sparse_order_uv_5d_n": sparse(item_stat.bucket_order_uv_5d, col_id=1046),
        "sparse_click_uv_1d_n": sparse(item_stat.bucket_click_uv_1d, col_id=1047),
        "sparse_cart_uv_1d_n": sparse(item_stat.bucket_cart_uv_1d, col_id=1048),

        "sparse_click_uv_smooth_n": sparse(item_stat.bucket_click_uv_smooth, col_id=1049),
        "sparse_cart_uv_smooth_n": sparse(item_stat.bucket_cart_uv_smooth, col_id=1050),
        "sparse_order_uv_smooth_n": sparse(item_stat.bucket_order_uv_smooth, col_id=1051),

        "sparse_click_pv_smooth_n": sparse(item_stat.bucket_click_pv_smooth, col_id=1052),
        "sparse_cart_pv_smooth_n": sparse(item_stat.bucket_cart_pv_smooth, col_id=1053),
        "sparse_order_pv_smooth_n": sparse(item_stat.bucket_order_pv_smooth, col_id=1054)

        #####################################################################################################################################
        #####################################################################################################################################

    }

    # ItemExtra
    features_item_ext = {
        # sparse_seq
        "sparse_seq_item_ttl_segs_n": sparse_seq(item_ext.item_tags.title_words, col_id=342, fixed_length=50),  # 商品标题分词列表
        "sparse_seq_item_ttl_main_prods_n": sparse_seq(item_ext.item_tags.title_main_prods, col_id=342, fixed_length=50),  # 商品标题NER结果-主产品词
        "sparse_seq_item_ttl_vice_prods_n": sparse_seq(item_ext.item_tags.title_vice_prods, col_id=342, fixed_length=50),  # 商品标题NER结果-副产品词
        "sparse_seq_item_ttl_props_n": sparse_seq(item_ext.item_tags.title_props, col_id=342, fixed_length=50),  # 商品标题NER结果-属性词
        "sparse_seq_item_add_main_prods_n": sparse_seq(item_ext.item_tags.add_main_prods, col_id=342, fixed_length=50),  # 商品GU资料补充-主产品词
        "sparse_seq_item_add_vice_prods_n": sparse_seq(item_ext.item_tags.add_vice_prods, col_id=342, fixed_length=50),  # 商品GU资料补充-副产品词
        "sparse_seq_item_add_props_n": sparse_seq(item_ext.item_tags.add_props, col_id=342, fixed_length=50),  # 商品GU资料补充-属性词

        "sparse_seq_spu_clk_qry_terms_n": sparse_seq(item_ext.item_tags.clk_qry_terms, col_id=343, fixed_length=50),  # 商品热门query分词列表 (取高点击/加购Q-I数据, group by item得到query分词列表)
        "sparse_seq_item_wear_tags_mining_n": sparse_seq(item_ext.item_tags.wear_tags_mining, col_id=344, fixed_length=50),  # 穿戴类标签挖掘 (细粒度的颜色/版型/风格等标签)

        "sparse_seq_item_1gram_n": sparse_seq(item_ext.item_title_ngram.unigram_list, col_id=345, fixed_length=50),  # 商品标题 unigram列表
        "sparse_seq_item_2gram_n": sparse_seq(item_ext.item_title_ngram.bigram_list, col_id=345, fixed_length=50),  # 商品标题 bigram列表
        "sparse_seq_item_3gram_n": sparse_seq(item_ext.item_title_ngram.trigram_list, col_id=345, fixed_length=50),  # 商品标题 trigram列表

        # dense_list
        "dense_seq_361_n": F32List.variable(size=300).assign(item_ext.item_emb.emb_bert_rel).padding(0.0),  # 商品标题 BERT向量
        "dense_seq_362_n": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_word_mean).padding(0.0),  # 商品标题 W2V向量 词粒度mean
        "dense_seq_364_n": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_char_mean).padding(0.0),  # 商品标题 W2V向量 字粒度mean
    }

    features.update(features_item)
    features.update(features_item_ext)
    fe.save_by_dict(features)
