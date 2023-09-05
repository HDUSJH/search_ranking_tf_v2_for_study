# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.primitive import F32
from fepie.frontend.ast.repeated import F32List
from fepie.frontend.ast.save import FeatureExtract

from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.search_item_statistic import SearchItemStaSchema


def create_item_features(item: ISchema, item_ext: IESchema, item_stat: SearchItemStaSchema, fe: FeatureExtract):
    features = dict()

    # Item
    features_item = {
        # sparse
        "sparse_301": sparse(item.goods_id, col_id=301),  # goods_id
        "sparse_302": sparse(item.spu_info.spu_id, col_id=302),  # spu_id
        "sparse_303": sparse(item.cat1_id, col_id=303),  # 一级类目id
        "sparse_304": sparse(item.cat2_id, col_id=304),  # 二级类目id
        "sparse_305": sparse(item.cat3_id, col_id=305),  # 三级类目id
        "sparse_306": sparse(item.brandsn, col_id=306),  # 品牌sn
        "sparse_307": sparse(item.brandsn_level, col_id=307),  # 品牌等级
        "sparse_308": sparse(item.spu_info.is_new, col_id=308),  # 是否新款
        "sparse_309": sparse(item.spu_info.is_hot, col_id=309),  # 是否爆款
        "sparse_310": sparse(item.spu_info.is_vip_special, col_id=310),  # 是否唯品会专供
        "sparse_311": sparse(item.cd_level, col_id=311),  # 穿戴品牌等级
        "sparse_312": sparse(item.bp_level, col_id=312),  # 标品品牌等级
        "sparse_313": sparse(item.cat1_brand_label, col_id=313),  # 品牌聚类标签

        "sparse_320": sparse(
            item.cat2_id,
            segment(item.goods_price_info.arrival_price, bucket=[0.000001, 25.0, 36.0, 47.4, 59.0, 69.0, 80.0, 94.0, 107.0, 121.0, 139.0, 158.0, 179.0, 205.02, 241.0, 288.0, 349.0, 444.6, 599.0, 999.0], start=-1),
            col_id=320
        ),
        "sparse_321": sparse(
            item.cat2_id,
            segment(item.goods_appraise_info.comments_satisfied_ratio, bucket=[0.000001, 0.5, 0.67, 0.75, 0.86, 0.90, 0.95, 0.96, 0.97, 0.98, 0.99], start=-1),
            col_id=321
        ),
        "sparse_322": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_count_30d, bucket=[0, 1, 3, 7, 13, 22, 34, 51, 73, 102, 141, 193, 265, 365, 509, 724, 1065, 1664, 2879, 6245], start=-1),
            col_id=322
        ),
        "sparse_323": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.add_cart_count_30d, bucket=[0, 1, 3, 7, 14, 27, 51, 106, 281], start=-1),
            col_id=323
        ),
        "sparse_324": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_order_rate_30d, bucket=[0.000001, 0.001, 0.004, 0.006, 0.008, 0.01, 0.012, 0.015, 0.017, 0.021, 0.026, 0.032, 0.04, 0.052, 0.073, 0.114, 0.25], start=-1),
            col_id=324
        ),

        # sparse_seq
        "sparse_seq_spu_age": sparse_seq(item.spu_info.spu_age, col_id=330, fixed_length=50),  # 商品适用年龄
        "sparse_seq_spu_gender": sparse_seq(item.spu_info.gender, col_id=331, fixed_length=50),  # 商品适用性别
        "sparse_seq_spu_season": sparse_seq(item.spu_info.suit_season, col_id=332, fixed_length=50),  # 商品适用季节
        "sparse_seq_spu_words": sparse_seq(item.spu_info.spu_item, col_id=201, fixed_length=50),  # 商品物品词
        "sparse_seq_spu_sellpoint": sparse_seq(item.spu_info.spu_sellpoint, col_id=334, fixed_length=50),  # 商品卖点
        "sparse_seq_spu_main_prod_id": sparse_seq(item.spu_info.main_prod_id_st, col_id=335, fixed_length=50),  # 商品主产品词id
        "sparse_seq_spu_ext_prod_id": sparse_seq(item.spu_info.ext_prod_id_lst, col_id=335, fixed_length=50),  # 商品副产品词id
        "sparse_seq_spu_prop_id": sparse_seq(item.spu_info.property_id_lst, col_id=335, fixed_length=50),  # 商品属性词id
        "sparse_seq_item_pic_color": sparse_seq(item.pic_info.color, col_id=338, fixed_length=50),  # 商品颜色
        "sparse_seq_item_pic_size": sparse_seq(item.pic_info.size, col_id=339, fixed_length=50),  # 商品尺码
        "sparse_seq_item_crowd": sparse_seq(item.spu_applicable_gender, col_id=340, fixed_length=50),  # 商品适用性别/人群

        "sparse_seq_item_vkg_tags_g1": sparse_seq(item.tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g2": sparse_seq(item.mining_tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g3": sparse_seq(item.cat3_important_tag, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),

        #####################################################################################################################################
        #####################################################################################################################################
        # 新增特征 at 20230731
        "sparse_342": sparse(item.pic_info.has_video, col_id=342),
        "sparse_343": sparse(segment(item.pic_info.pic_num, [0, 1, 2, 3, 4, 10, 20, 50, 100], start=-1), col_id=343),

        "sparse_3001": sparse(item_stat.bucket_pv_ctr_smooth, col_id=3001),
        "sparse_3002": sparse(item_stat.bucket_pv_car_smooth, col_id=3002),
        "sparse_3003": sparse(item_stat.bucket_pv_cvr_smooth, col_id=3003),
        "sparse_3004": sparse(item_stat.bucket_pv_ctcvr_smooth, col_id=3004),

        "sparse_3005": sparse(item_stat.bucket_uv_ctr_smooth, col_id=3005),
        "sparse_3006": sparse(item_stat.bucket_uv_car_smooth, col_id=3006),
        "sparse_3007": sparse(item_stat.bucket_uv_cvr_smooth, col_id=3007),
        "sparse_3008": sparse(item_stat.bucket_uv_ctcvr_smooth, col_id=3008),

        "sparse_3009": sparse(item_stat.pv_ctr_30d, col_id=3009),
        "sparse_3010": sparse(item_stat.pv_car_30d, col_id=3010),
        "sparse_3011": sparse(item_stat.pv_cvr_30d, col_id=3011),
        "sparse_3012": sparse(item_stat.pv_ctcvr_30d, col_id=3012),

        "sparse_3013": sparse(item_stat.pv_ctr_5d, col_id=3013),
        "sparse_3014": sparse(item_stat.pv_car_5d, col_id=3014),
        "sparse_3015": sparse(item_stat.pv_cvr_5d, col_id=3015),
        "sparse_3016": sparse(item_stat.pv_ctcvr_5d, col_id=3016),

        "sparse_3017": sparse(item_stat.pv_ctr_1d, col_id=3017),
        "sparse_3018": sparse(item_stat.pv_car_1d, col_id=3018),
        "sparse_3019": sparse(item_stat.pv_cvr_1d, col_id=3019),
        "sparse_3020": sparse(item_stat.pv_ctcvr_1d, col_id=3020),

        "sparse_3021": sparse(item_stat.uv_ctr_30d, col_id=3021),
        "sparse_3022": sparse(item_stat.uv_car_30d, col_id=3022),
        "sparse_3023": sparse(item_stat.uv_cvr_30d, col_id=3023),
        "sparse_3024": sparse(item_stat.uv_ctcvr_30d, col_id=3024),

        "sparse_3025": sparse(item_stat.uv_ctr_5d, col_id=3025),
        "sparse_3026": sparse(item_stat.uv_car_5d, col_id=3026),
        "sparse_3027": sparse(item_stat.uv_cvr_5d, col_id=3027),
        "sparse_3028": sparse(item_stat.uv_ctcvr_5d, col_id=3028),

        "sparse_3029": sparse(item_stat.uv_ctr_1d, col_id=3029),
        "sparse_3030": sparse(item_stat.uv_car_1d, col_id=3030),
        "sparse_3031": sparse(item_stat.uv_cvr_1d, col_id=3031),
        "sparse_3032": sparse(item_stat.uv_ctcvr_1d, col_id=3032),

        "dense_3055": cast(item_stat.pv_ctr_smooth, F32),
        "dense_3056": cast(item_stat.pv_car_smooth, F32),
        "dense_3057": cast(item_stat.pv_cvr_smooth, F32),
        "dense_3058": cast(item_stat.pv_ctcvr_smooth, F32),

        "dense_3059": cast(item_stat.uv_ctr_smooth, F32),
        "dense_3060": cast(item_stat.uv_car_smooth, F32),
        "dense_3061": cast(item_stat.uv_cvr_smooth, F32),
        "dense_3062": cast(item_stat.uv_ctcvr_smooth, F32),

        "dense_3063": cast(item_stat.pv_ctr_30d, F32),
        "dense_3064": cast(item_stat.pv_car_30d, F32),
        "dense_3065": cast(item_stat.pv_cvr_30d, F32),
        "dense_3066": cast(item_stat.pv_ctcvr_30d, F32),

        "dense_3067": cast(item_stat.pv_ctr_5d, F32),
        "dense_3068": cast(item_stat.pv_car_5d, F32),
        "dense_3069": cast(item_stat.pv_cvr_5d, F32),
        "dense_3070": cast(item_stat.pv_ctcvr_5d, F32),

        "dense_3071": cast(item_stat.pv_ctr_1d, F32),
        "dense_3072": cast(item_stat.pv_car_1d, F32),
        "dense_3073": cast(item_stat.pv_cvr_1d, F32),
        "dense_3074": cast(item_stat.pv_ctcvr_1d, F32),

        "dense_3075": cast(item_stat.uv_ctr_30d, F32),
        "dense_3076": cast(item_stat.uv_car_30d, F32),
        "dense_3077": cast(item_stat.uv_cvr_30d, F32),
        "dense_3078": cast(item_stat.uv_ctcvr_30d, F32),

        "dense_3079": cast(item_stat.uv_ctr_5d, F32),
        "dense_3080": cast(item_stat.uv_car_5d, F32),
        "dense_3081": cast(item_stat.uv_cvr_5d, F32),
        "dense_3082": cast(item_stat.uv_ctcvr_5d, F32),

        "dense_3083": cast(item_stat.uv_ctr_1d, F32),
        "dense_3084": cast(item_stat.uv_car_1d, F32),
        "dense_3085": cast(item_stat.uv_cvr_1d, F32),
        "dense_3086": cast(item_stat.uv_ctcvr_1d, F32),

        "sparse_3033": sparse(item_stat.bucket_click_pv_30d, col_id=3033),
        "sparse_3034": sparse(item_stat.bucket_cart_pv_30d, col_id=3034),
        "sparse_3035": sparse(item_stat.bucket_order_pv_30d, col_id=3035),
        "sparse_3036": sparse(item_stat.bucket_click_pv_5d, col_id=3036),
        "sparse_3037": sparse(item_stat.bucket_cart_pv_5d, col_id=3037),
        "sparse_3038": sparse(item_stat.bucket_order_pv_5d, col_id=3038),
        "sparse_3039": sparse(item_stat.bucket_click_pv_1d, col_id=3039),
        "sparse_3040": sparse(item_stat.bucket_cart_pv_1d, col_id=3040),

        "sparse_3041": sparse(item_stat.bucket_click_uv_30d, col_id=3041),
        "sparse_3042": sparse(item_stat.bucket_cart_uv_30d, col_id=3042),
        "sparse_3043": sparse(item_stat.bucket_order_uv_30d, col_id=3043),
        "sparse_3044": sparse(item_stat.bucket_click_uv_5d, col_id=3044),
        "sparse_3045": sparse(item_stat.bucket_cart_uv_5d, col_id=3045),
        "sparse_3046": sparse(item_stat.bucket_order_uv_5d, col_id=3046),
        "sparse_3047": sparse(item_stat.bucket_click_uv_1d, col_id=3047),
        "sparse_3048": sparse(item_stat.bucket_cart_uv_1d, col_id=3048),

        "sparse_3049": sparse(item_stat.bucket_click_uv_smooth, col_id=3049),
        "sparse_3050": sparse(item_stat.bucket_cart_uv_smooth, col_id=3050),
        "sparse_3051": sparse(item_stat.bucket_order_uv_smooth, col_id=3051),

        "sparse_3052": sparse(item_stat.bucket_click_pv_smooth, col_id=3052),
        "sparse_3053": sparse(item_stat.bucket_cart_pv_smooth, col_id=3053),
        "sparse_3054": sparse(item_stat.bucket_order_pv_smooth, col_id=3054)

        #####################################################################################################################################
        #####################################################################################################################################

    }

    # ItemExtra
    features_item_ext = {
        # sparse_seq
        "sparse_seq_item_ttl_segs": sparse_seq(item_ext.item_tags.title_words, col_id=342, fixed_length=50),  # 商品标题分词列表
        "sparse_seq_item_ttl_main_prods": sparse_seq(item_ext.item_tags.title_main_prods, col_id=342, fixed_length=50),  # 商品标题NER结果-主产品词
        "sparse_seq_item_ttl_vice_prods": sparse_seq(item_ext.item_tags.title_vice_prods, col_id=342, fixed_length=50),  # 商品标题NER结果-副产品词
        "sparse_seq_item_ttl_props": sparse_seq(item_ext.item_tags.title_props, col_id=342, fixed_length=50),  # 商品标题NER结果-属性词
        "sparse_seq_item_add_main_prods": sparse_seq(item_ext.item_tags.add_main_prods, col_id=342, fixed_length=50),  # 商品GU资料补充-主产品词
        "sparse_seq_item_add_vice_prods": sparse_seq(item_ext.item_tags.add_vice_prods, col_id=342, fixed_length=50),  # 商品GU资料补充-副产品词
        "sparse_seq_item_add_props": sparse_seq(item_ext.item_tags.add_props, col_id=342, fixed_length=50),  # 商品GU资料补充-属性词

        "sparse_seq_spu_clk_qry_terms": sparse_seq(item_ext.item_tags.clk_qry_terms, col_id=343, fixed_length=50),  # 商品热门query分词列表 (取高点击/加购Q-I数据, group by item得到query分词列表)
        "sparse_seq_item_wear_tags_mining": sparse_seq(item_ext.item_tags.wear_tags_mining, col_id=344, fixed_length=50),  # 穿戴类标签挖掘 (细粒度的颜色/版型/风格等标签)

        "sparse_seq_item_1gram": sparse_seq(item_ext.item_title_ngram.unigram_list, col_id=345, fixed_length=50),  # 商品标题 unigram列表
        "sparse_seq_item_2gram": sparse_seq(item_ext.item_title_ngram.bigram_list, col_id=345, fixed_length=50),  # 商品标题 bigram列表
        "sparse_seq_item_3gram": sparse_seq(item_ext.item_title_ngram.trigram_list, col_id=345, fixed_length=50),  # 商品标题 trigram列表

        # dense_list
        "dense_seq_361": F32List.variable(size=300).assign(item_ext.item_emb.emb_bert_rel).padding(0.0),  # 商品标题 BERT向量
        "dense_seq_362": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_word_mean).padding(0.0),  # 商品标题 W2V向量 词粒度mean
        "dense_seq_364": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_char_mean).padding(0.0),  # 商品标题 W2V向量 字粒度mean
    }

    features.update(features_item)
    features.update(features_item_ext)
    fe.save_by_dict(features)
