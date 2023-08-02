# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.repeated import F32List, F64List, StringList, UI32List, UI64List
from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema


def create_item_features(item: ISchema, item_ext: IESchema, fe: FeatureExtract):
    features = dict()

    # Item
    features_item = {
        # sparse
        "sparse_301": sparse(item.goods_id, col_id=301),                 # goods_id
        "sparse_302": sparse(item.spu_info.spu_id, col_id=302),          # spu_id
        "sparse_303": sparse(item.cat1_id, col_id=303),                  # 一级类目id
        "sparse_304": sparse(item.cat2_id, col_id=304),                  # 二级类目id
        "sparse_305": sparse(item.cat3_id, col_id=305),                  # 三级类目id
        "sparse_306": sparse(item.brandsn, col_id=306),                  # 品牌sn
        "sparse_307": sparse(item.brandsn_level, col_id=307),            # 品牌等级
        "sparse_308": sparse(item.spu_info.is_new, col_id=308),          # 是否新款
        "sparse_309": sparse(item.spu_info.is_hot, col_id=309),          # 是否爆款
        "sparse_310": sparse(item.spu_info.is_vip_special, col_id=310),  # 是否唯品会专供
        "sparse_311": sparse(item.cd_level, col_id=311),                 # 穿戴品牌等级
        "sparse_312": sparse(item.bp_level, col_id=312),                 # 标品品牌等级
        "sparse_313": sparse(item.cat1_brand_label, col_id=313),         # 品牌聚类标签

        "sparse_320": sparse(
            item.cat2_id,
            segment(item.goods_price_info.arrival_price,bucket=[0.000001,25.0,36.0,47.4,59.0,69.0,80.0,94.0,107.0,121.0,139.0,158.0,179.0,205.02,241.0,288.0,349.0,444.6,599.0,999.0]),
            col_id=320
        ),
        "sparse_321": sparse(
            item.cat2_id,
            segment(item.goods_appraise_info.comments_satisfied_ratio,bucket=[0.000001,0.5,0.67,0.75,0.86,0.90,0.95,0.96,0.97,0.98,0.99]),
            col_id=321
        ),
        "sparse_322": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_count_30d,bucket=[0,1,3,7,13,22,34,51,73,102,141,193,265,365,509,724,1065,1664,2879,6245]),
            col_id=322
        ),
        "sparse_323": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.add_cart_count_30d,bucket=[0,1,3,7,14,27,51,106,281]),
            col_id=323
        ),
        "sparse_324": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_order_rate_30d,bucket=[0.000001,0.001,0.004,0.006,0.008,0.01,0.012,0.015,0.017,0.021,0.026,0.032,0.04,0.052,0.073,0.114,0.25]),
            col_id=324
        ),

        # sparse_seq
        "sparse_seq_spu_age": sparse_seq(item.spu_info.spu_age, col_id=330, fixed_length=50),                    # 商品适用年龄
        "sparse_seq_spu_gender": sparse_seq(item.spu_info.gender, col_id=331, fixed_length=50),                  # 商品适用性别
        "sparse_seq_spu_season": sparse_seq(item.spu_info.suit_season, col_id=332, fixed_length=50),             # 商品适用季节
        "sparse_seq_spu_words": sparse_seq(item.spu_info.spu_item, col_id=201, fixed_length=50),                 # 商品物品词
        "sparse_seq_spu_sellpoint": sparse_seq(item.spu_info.spu_sellpoint, col_id=334, fixed_length=50),        # 商品卖点
        "sparse_seq_spu_main_prod_id": sparse_seq(item.spu_info.main_prod_id_st, col_id=335, fixed_length=50),   # 商品主产品词id
        "sparse_seq_spu_ext_prod_id": sparse_seq(item.spu_info.ext_prod_id_lst, col_id=335, fixed_length=50),    # 商品副产品词id
        "sparse_seq_spu_prop_id": sparse_seq(item.spu_info.property_id_lst, col_id=335, fixed_length=50),        # 商品属性词id
        "sparse_seq_item_pic_color": sparse_seq(item.pic_info.color, col_id=338, fixed_length=50),               # 商品颜色
        "sparse_seq_item_pic_size": sparse_seq(item.pic_info.size, col_id=339, fixed_length=50),                 # 商品尺码
        "sparse_seq_item_crowd": sparse_seq(item.spu_applicable_gender, col_id=340, fixed_length=50),            # 商品适用性别/人群               

        "sparse_seq_item_vkg_tags_g1": sparse_seq(item.tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g2": sparse_seq(item.mining_tags, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g3": sparse_seq(item.cat3_important_tag, col_id=341, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),

        #####################################################################################################################################
        #####################################################################################################################################
        # 新增特征 at 20230731
        "sparse_has_video": sparse(item.pic_info.has_video, col_id=342),
        "sparse_pic_num": sparse(segment(item.pic_info.pic_num, [0, 1, 2, 3, 4, 10, 20, 50, 100], start=-1),col_id=343),
        "sparse_reputation_num": sparse(segment(item.goods_appraise_info.reputation_num, [0, 1, 2, 3, 4, 6, 10, 20, 50, 100], start=-1), col_id=344),
        "sparse_satisfied_ratio": sparse(segment(item.goods_appraise_info.comments_satisfied_ratio, [0.000001, 0.5, 0.67, 0.75, 0.86, 0.90, 0.95, 0.96, 0.97, 0.98, 0.99]), col_id=345),
        "sparse_goods_return_rate_30d": sparse(segment( item.goods_stat_info.goods_return_rate_30d,
                [0.000001, 0.02, 0.071, 0.114, 0.154, 0.2, 0.241, 0.286, 0.333, 0.389, 0.464, 0.514, 0.667], start=-1),col_id=346,
        ),
        "sparse_seq_spu_style": sparse_seq(item.spu_info.spu_style, 347, fixed_length=50),
        "sparse_brandsn_level_buck": sparse(item.brandsn_level, segment(item.goods_price_info.arrival_price / item.goods_price_info.external_price, bucket=[0.000001, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1], start=-1), col_id=348),
        "sparse_brandsn_buck": sparse(item.brandsn, item.cat3_id, segment(item.goods_price_info.arrival_price / item.goods_price_info.external_price, bucket=[0.000001, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1], start=-1), col_id=349),
        "sparse_cat3_brandsn": sparse(item.cat3_id, item.brandsn, col_id=350),
        "sparse_cat3_id_cd_level": sparse(item.cat3_id, item.cd_level, col_id=351),
        "sparse_brandsn_cd_level": sparse(item.brandsn, item.cd_level, col_id=352),
        "sparse_brandsn_bp_level": sparse(item.brandsn, item.bp_level, col_id=353),
        "sparse_brandsn_level_cd_level": sparse(item.brandsn_level, item.cd_level, col_id=354),
        "sparse_seq_sellpoint":sparse_seq(item.spu_info.spu_sellpoint, col_id=355, fixed_length=50)

        #####################################################################################################################################
        #####################################################################################################################################


    }

    # ItemExtra
    features_item_ext = {
        # sparse_seq
        "sparse_seq_item_ttl_segs": sparse_seq(item_ext.item_tags.title_words, col_id=342, fixed_length=50),               # 商品标题分词列表
        "sparse_seq_item_ttl_main_prods": sparse_seq(item_ext.item_tags.title_main_prods, col_id=342, fixed_length=50),    # 商品标题NER结果-主产品词
        "sparse_seq_item_ttl_vice_prods": sparse_seq(item_ext.item_tags.title_vice_prods, col_id=342, fixed_length=50),    # 商品标题NER结果-副产品词
        "sparse_seq_item_ttl_props": sparse_seq(item_ext.item_tags.title_props, col_id=342, fixed_length=50),              # 商品标题NER结果-属性词
        "sparse_seq_item_add_main_prods": sparse_seq(item_ext.item_tags.add_main_prods, col_id=342, fixed_length=50),      # 商品GU资料补充-主产品词
        "sparse_seq_item_add_vice_prods": sparse_seq(item_ext.item_tags.add_vice_prods, col_id=342, fixed_length=50),      # 商品GU资料补充-副产品词
        "sparse_seq_item_add_props": sparse_seq(item_ext.item_tags.add_props, col_id=342, fixed_length=50),                # 商品GU资料补充-属性词

        "sparse_seq_spu_clk_qry_terms": sparse_seq(item_ext.item_tags.clk_qry_terms, col_id=343, fixed_length=50),         # 商品热门query分词列表 (取高点击/加购Q-I数据, group by item得到query分词列表)
        "sparse_seq_item_wear_tags_mining": sparse_seq(item_ext.item_tags.wear_tags_mining, col_id=344, fixed_length=50),  # 穿戴类标签挖掘 (细粒度的颜色/版型/风格等标签)

        "sparse_seq_item_1gram": sparse_seq(item_ext.item_title_ngram.unigram_list, col_id=345, fixed_length=50),          # 商品标题 unigram列表
        "sparse_seq_item_2gram": sparse_seq(item_ext.item_title_ngram.bigram_list, col_id=345, fixed_length=50),           # 商品标题 bigram列表
        "sparse_seq_item_3gram": sparse_seq(item_ext.item_title_ngram.trigram_list, col_id=345, fixed_length=50),          # 商品标题 trigram列表

        # dense_list
        "dense_seq_361": F32List.variable(size=300).assign(item_ext.item_emb.emb_bert_rel).padding(0.0),       # 商品标题 BERT向量
        "dense_seq_362": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_word_mean).padding(0.0),  # 商品标题 W2V向量 词粒度mean
        "dense_seq_364": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_char_mean).padding(0.0),  # 商品标题 W2V向量 字粒度mean
    }

    features.update(features_item)
    features.update(features_item_ext)
    fe.save_by_dict(features)
