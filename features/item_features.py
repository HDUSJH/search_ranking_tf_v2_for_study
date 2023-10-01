# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.repeated import F32List
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.repeated import F32List, F64List, StringList, UI32List, UI64List
from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.search_item_statistic import SearchItemStaSchema


def create_item_features(item: ISchema, item_ext: IESchema, item_stat:SearchItemStaSchema, fe: FeatureExtract, tag=''):
    features = dict()

    # Item
    features_item = {
        # sparse
        f"sparse_301{tag}": sparse(item.goods_id, col_id=301),                 # goods_id
        f"sparse_302{tag}": sparse(item.spu_info.spu_id, col_id=302),          # spu_id
        f"sparse_303{tag}": sparse(item.cat1_id, col_id=303),                  # 一级类目id
        f"sparse_304{tag}": sparse(item.cat2_id, col_id=304),                  # 二级类目id
        f"sparse_305{tag}": sparse(item.cat3_id, col_id=305),                  # 三级类目id
        f"sparse_306{tag}": sparse(item.brandsn, col_id=306),                  # 品牌sn
        f"sparse_307{tag}": sparse(item.brandsn_level, col_id=307),            # 品牌等级
        f"sparse_308{tag}": sparse(item.spu_info.is_new, col_id=308),          # 是否新款
        f"sparse_309{tag}": sparse(item.spu_info.is_hot, col_id=309),          # 是否爆款
        f"sparse_310{tag}": sparse(item.spu_info.is_vip_special, col_id=310),  # 是否唯品会专供
        f"sparse_311{tag}": sparse(item.cd_level, col_id=311),                 # 穿戴品牌等级
        f"sparse_312{tag}": sparse(item.bp_level, col_id=312),                 # 标品品牌等级
        f"sparse_313{tag}": sparse(item.cat1_brand_label, col_id=313),         # 品牌聚类标签

        f"sparse_320{tag}": sparse(
            item.cat2_id,
            segment(
                item.goods_price_info.arrival_price,
                bucket=[0.000001,25.0,36.0,47.4,59.0,69.0,80.0,94.0,107.0,121.0,139.0,158.0,179.0,205.02,241.0,288.0,349.0,444.6,599.0,999.0]
            ),
            col_id=320
        ),
        f"sparse_321{tag}": sparse(
            item.cat2_id,
            segment(
                item.goods_appraise_info.comments_satisfied_ratio,
                bucket=[0.000001,0.5,0.67,0.75,0.86,0.90,0.95,0.96,0.97,0.98,0.99]
            ),
            col_id=321
        ),
        f"sparse_322{tag}": sparse(
            item.cat2_id,
            segment(
                item.goods_stat_info.click_count_30d,
                bucket=[0,1,3,7,13,22,34,51,73,102,141,193,265,365,509,724,1065,1664,2879,6245]
            ),
            col_id=322
        ),
        f"sparse_323{tag}": sparse(
            item.cat2_id,
            segment(
                item.goods_stat_info.add_cart_count_30d,
                bucket=[0,1,3,7,14,27,51,106,281]
            ),
            col_id=323
        ),
        f"sparse_324{tag}": sparse(
            item.cat2_id,
            segment(
                item.goods_stat_info.click_order_rate_30d,
                bucket=[0.000001,0.001,0.004,0.006,0.008,0.01,0.012,0.015,0.017,0.021,0.026,0.032,0.04,0.052,0.073,0.114,0.25]
            ),
            col_id=324
        ),

        # sparse_seq
        f"sparse_seq_spu_age{tag}": sparse_seq(item.spu_info.spu_age, col_id=330, fixed_length=50),                    # 商品适用年龄
        f"sparse_seq_spu_gender{tag}": sparse_seq(item.spu_info.gender, col_id=331, fixed_length=50),                  # 商品适用性别
        f"sparse_seq_spu_season{tag}": sparse_seq(item.spu_info.suit_season, col_id=332, fixed_length=50),             # 商品适用季节
        f"sparse_seq_spu_words{tag}": sparse_seq(item.spu_info.spu_item, col_id=201, fixed_length=50),                 # 商品物品词
        f"sparse_seq_spu_sellpoint{tag}": sparse_seq(item.spu_info.spu_sellpoint, col_id=334, fixed_length=50),        # 商品卖点
        f"sparse_seq_spu_main_prod_id{tag}": sparse_seq(item.spu_info.main_prod_id_st, col_id=335, fixed_length=50),   # 商品主产品词id
        f"sparse_seq_spu_ext_prod_id{tag}": sparse_seq(item.spu_info.ext_prod_id_lst, col_id=335, fixed_length=50),    # 商品副产品词id
        f"sparse_seq_spu_prop_id{tag}": sparse_seq(item.spu_info.property_id_lst, col_id=335, fixed_length=50),        # 商品属性词id
        f"sparse_seq_item_pic_color{tag}": sparse_seq(item.pic_info.color, col_id=338, fixed_length=50),               # 商品颜色
        f"sparse_seq_item_pic_size{tag}": sparse_seq(item.pic_info.size, col_id=339, fixed_length=50),                 # 商品尺码
        f"sparse_seq_item_crowd{tag}": sparse_seq(item.spu_applicable_gender, col_id=340, fixed_length=50),            # 商品适用性别/人群

        f"sparse_seq_item_vkg_tags_g1{tag}": sparse_seq(item.tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        f"sparse_seq_item_vkg_tags_g2{tag}": sparse_seq(item.mining_tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        f"sparse_seq_item_vkg_tags_g3{tag}": sparse_seq(item.cat3_important_tag, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),


        f"sparse_3001{tag}": sparse(item_stat.bucket_pv_ctr_smooth, col_id=3001),
        f"sparse_3002{tag}": sparse(item_stat.bucket_pv_car_smooth, col_id=3002),
        f"sparse_3003{tag}": sparse(item_stat.bucket_pv_cvr_smooth, col_id=3003),
        f"sparse_3004{tag}": sparse(item_stat.bucket_pv_ctcvr_smooth, col_id=3004),

        f"sparse_3005{tag}": sparse(item_stat.bucket_uv_ctr_smooth, col_id=3005),
        f"sparse_3006{tag}": sparse(item_stat.bucket_uv_car_smooth, col_id=3006),
        f"sparse_3007{tag}": sparse(item_stat.bucket_uv_cvr_smooth, col_id=3007),
        f"sparse_3008{tag}": sparse(item_stat.bucket_uv_ctcvr_smooth, col_id=3008),

        f"sparse_3009{tag}": sparse(item_stat.bucket_pv_ctr_30d, col_id=3009),
        f"sparse_3010{tag}": sparse(item_stat.bucket_pv_car_30d, col_id=3010),
        f"sparse_3011{tag}": sparse(item_stat.bucket_pv_cvr_30d, col_id=3011),
        f"sparse_3012{tag}": sparse(item_stat.bucket_pv_ctcvr_30d, col_id=3012),

        f"sparse_3013{tag}": sparse(item_stat.bucket_pv_ctr_5d, col_id=3013),
        f"sparse_3014{tag}": sparse(item_stat.bucket_pv_car_5d, col_id=3014),
        f"sparse_3015{tag}": sparse(item_stat.bucket_pv_cvr_5d, col_id=3015),
        f"sparse_3016{tag}": sparse(item_stat.bucket_pv_ctcvr_5d, col_id=3016),

        f"sparse_3017{tag}": sparse(item_stat.bucket_pv_ctr_1d, col_id=3017),
        f"sparse_3018{tag}": sparse(item_stat.bucket_pv_car_1d, col_id=3018),
        f"sparse_3019{tag}": sparse(item_stat.bucket_pv_cvr_1d, col_id=3019),
        f"sparse_3020{tag}": sparse(item_stat.bucket_pv_ctcvr_1d, col_id=3020)
    }

    # ItemExtra
    features_item_ext = {
        # sparse_seq
        f"sparse_seq_item_ttl_segs{tag}": sparse_seq(item_ext.item_tags.title_words, col_id=342, fixed_length=50),               # 商品标题分词列表
        f"sparse_seq_item_ttl_main_prods{tag}": sparse_seq(item_ext.item_tags.title_main_prods, col_id=342, fixed_length=50),    # 商品标题NER结果-主产品词
        f"sparse_seq_item_ttl_vice_prods{tag}": sparse_seq(item_ext.item_tags.title_vice_prods, col_id=342, fixed_length=50),    # 商品标题NER结果-副产品词
        f"sparse_seq_item_ttl_props{tag}": sparse_seq(item_ext.item_tags.title_props, col_id=342, fixed_length=50),              # 商品标题NER结果-属性词
        f"sparse_seq_item_add_main_prods{tag}": sparse_seq(item_ext.item_tags.add_main_prods, col_id=342, fixed_length=50),      # 商品GU资料补充-主产品词
        f"sparse_seq_item_add_vice_prods{tag}": sparse_seq(item_ext.item_tags.add_vice_prods, col_id=342, fixed_length=50),      # 商品GU资料补充-副产品词
        f"sparse_seq_item_add_props{tag}": sparse_seq(item_ext.item_tags.add_props, col_id=342, fixed_length=50),                # 商品GU资料补充-属性词

        f"sparse_seq_spu_clk_qry_terms{tag}": sparse_seq(item_ext.item_tags.clk_qry_terms, col_id=343, fixed_length=50),         # 商品热门query分词列表 (取高点击/加购Q-I数据, group by item得到query分词列表)
        f"sparse_seq_item_wear_tags_mining{tag}": sparse_seq(item_ext.item_tags.wear_tags_mining, col_id=344, fixed_length=50),  # 穿戴类标签挖掘 (细粒度的颜色/版型/风格等标签)

        f"sparse_seq_item_1gram{tag}": sparse_seq(item_ext.item_title_ngram.unigram_list, col_id=345, fixed_length=50),          # 商品标题 unigram列表
        f"sparse_seq_item_2gram{tag}": sparse_seq(item_ext.item_title_ngram.bigram_list, col_id=345, fixed_length=50),           # 商品标题 bigram列表
        f"sparse_seq_item_3gram{tag}": sparse_seq(item_ext.item_title_ngram.trigram_list, col_id=345, fixed_length=50),          # 商品标题 trigram列表

        # dense_list
        f"dense_seq_361{tag}": F32List.variable(size=300).assign(item_ext.item_emb.emb_bert_rel).padding(0.0),       # 商品标题 BERT向量
        f"dense_seq_362{tag}": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_word_mean).padding(0.0),  # 商品标题 W2V向量 词粒度mean
        f"dense_seq_364{tag}": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_char_mean).padding(0.0),  # 商品标题 W2V向量 字粒度mean
    }

    features.update(features_item)
    features.update(features_item_ext)
    fe.save_by_dict(features)
