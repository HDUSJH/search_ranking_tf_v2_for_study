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
        "sparse_101": sparse(item.goods_id, col_id=101),  # goods_id, 单天的goods_id 数量 4810575
        "sparse_102": sparse(item.spu_info.spu_id, col_id=102),  # spu_id  2551991
        "sparse_103": sparse(item.cat3_id, col_id=103),  # 三级类目id  1973
        "sparse_104": sparse(item.brandsn, col_id=104),  # 品牌sn 11143

        "sparse_105": sparse(item.cat2_id, col_id=105),
        "sparse_106": sparse(item.brandsn_level, col_id=106),  # 品牌等级
        "sparse_107": sparse(segment(item.goods_price_info.arrival_price, [0.000001,25.0,36.0,47.4,59.0,69.0,80.0,94.0,107.0,121.0,139.0,158.0,179.0,205.02,241.0,288.0,349.0,444.6,599.0,999.0], start=-1), 107),
        "sparse_108": sparse(segment(item.goods_price_info.vipshop_price, [0.000001,29.0,39.1,55.0,69.0,81.0,99.0,116.0,129.0,149.0,169.0,198.0,228.0,259.0,299.0,367.0,449.0,588.0,799.0,1299.0], start=-1), 108),
        "sparse_109": sparse(item.pic_info.has_video, 109),
        "sparse_110": sparse(item.pic_info.pic_num, 110),
        "sparse_111": sparse(segment(item.goods_appraise_info.reputation_num, [0,1,2,3,4,6,10,20,50,100], start=-1), 111),
        "sparse_112": sparse(segment(item.goods_appraise_info.reputation_pic_num, [0,1,2,3,4,10,20,50,100], start=-1), 112),
        "sparse_113": sparse(segment(item.goods_appraise_info.comments_satisfied_ratio, [0.000001,0.5,0.67,0.75,0.86,0.90,0.95,0.96,0.97,0.98,0.99], start=-1), 113),
        "sparse_114": sparse(segment(item.goods_stat_info.click_count_30d, [0,1,3,7,13,22,34,51,73,102,141,193,265,365,509,724,1065,1664,2879,6245], start=-1), 114),
        "sparse_115": sparse(segment(item.goods_stat_info.add_cart_count_30d, [0,1,3,7,14,27,51,106,281], start=-1), 115),
        "sparse_116": sparse(segment(item.goods_stat_info.click_order_rate_30d, [0.000001,0.001,0.004,0.006,0.008,0.01,0.012,0.015,0.017,0.021,0.026,0.032,0.04,0.052,0.073,0.114,0.25], start=-1), 116),
        "sparse_117": sparse(segment(item.goods_stat_info.goods_return_rate_30d, [0.000001,0.02,0.071,0.114,0.154,0.2,0.241,0.286,0.333,0.389,0.464,0.514,0.667], start=-1), 117),

        "sparse_seq_items": sparse_seq(item.spu_info.spu_item, col_id=118, fixed_length=50),
        "sparse_seq_stype": sparse_seq(item.spu_info.spu_style, col_id=119, fixed_length=50),
        "sparse_seq_sell_point": sparse_seq(item.spu_info.spu_sellpoint, col_id=120, fixed_length=50),

        "sparse_seq_color": sparse_seq(item.pic_info.color, fixed_length=50, col_id=142),
        "sparse_seq_size": sparse_seq(item.pic_info.size, fixed_length=50, col_id=143),

        "sparse_144": sparse(item.spu_info.is_new, 144),
        "sparse_145": sparse(item.spu_info.is_hot, 145),

        "sparse_164": sparse(segment((item.goods_stat_info.add_cart_count_30d + 1)/(item.goods_stat_info.click_count_30d + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 164),
        "sparse_165": sparse(segment((item.goods_stat_info.order_count_30d + 1)/(item.goods_stat_info.click_count_30d + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 165),
        "sparse_166": sparse(segment((item.goods_stat_info.order_count_30d + 1)/(item.goods_stat_info.add_cart_count_30d + 500), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0],start=-1), 166),


        "sparse_167": sparse(
            item.cat2_id,
            segment(item.goods_price_info.arrival_price, bucket=[0.000001, 25.0, 36.0, 47.4, 59.0, 69.0, 80.0, 94.0, 107.0, 121.0, 139.0, 158.0, 179.0, 205.02, 241.0, 288.0, 349.0, 444.6, 599.0, 999.0], start=-1),
            col_id=167
        ),
        "sparse_168": sparse(
            item.cat2_id,
            segment(item.goods_appraise_info.comments_satisfied_ratio, bucket=[0.000001, 0.5, 0.67, 0.75, 0.86, 0.90, 0.95, 0.96, 0.97, 0.98, 0.99], start=-1),
            col_id=168
        ),
        "sparse_169": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_count_30d, bucket=[0, 1, 3, 7, 13, 22, 34, 51, 73, 102, 141, 193, 265, 365, 509, 724, 1065, 1664, 2879, 6245], start=-1),
            col_id=169
        ),
        "sparse_170": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.add_cart_count_30d, bucket=[0, 1, 3, 7, 14, 27, 51, 106, 281], start=-1),
            col_id=170
        ),
        "sparse_171": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_order_rate_30d, bucket=[0.000001, 0.001, 0.004, 0.006, 0.008, 0.01, 0.012, 0.015, 0.017, 0.021, 0.026, 0.032, 0.04, 0.052, 0.073, 0.114, 0.25], start=-1),
            col_id=171
        ),

        "sparse_seq_brand_id": sparse_seq(item.brand_list, col_id=172, fixed_length=50),

        # sparse_seq
        "sparse_seq_spu_gender": sparse_seq(item.spu_info.gender, col_id=105, fixed_length=50),  # 商品适用性别,这里和用户的性别保持一致
        "sparse_seq_spu_season": sparse_seq(item.spu_info.suit_season, col_id=173, fixed_length=50),  # 商品适用季节
        "sparse_seq_spu_main_prod_id": sparse_seq(item.spu_info.main_prod_id_st, col_id=174, fixed_length=50),  # 商品主产品词id

        "sparse_seq_spu_ext_prod_id": sparse_seq(item.spu_info.ext_prod_id_lst, col_id=175, fixed_length=50),  # 商品副产品词id
        "sparse_seq_spu_prop_id": sparse_seq(item.spu_info.property_id_lst, col_id=176, fixed_length=50),  # 商品属性词id
        "sparse_seq_item_pic_color": sparse_seq(item.pic_info.color, col_id=177, fixed_length=50),  # 商品颜色
        "sparse_seq_item_pic_size": sparse_seq(item.pic_info.size, col_id=178, fixed_length=50),  # 商品尺码
        "sparse_seq_item_crowd": sparse_seq(item.spu_applicable_gender, col_id=179, fixed_length=50),  # 商品适用性别/人群

        # 如下的特征并不明确
        "sparse_seq_item_vkg_tags_g1": sparse_seq(item.tags, col_id=180, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g2": sparse_seq(item.mining_tags, col_id=181, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),
        "sparse_seq_item_vkg_tags_g3": sparse_seq(item.cat3_important_tag, col_id=182, fixed_length=50, field_func=lambda x: str_join_items([x.tag_group_id, x.tag_id], "_")),

        #####################################################################################################################################
        #####################################################################################################################################
        # 新增特征 at 20230731
        "sparse_342": sparse(item.pic_info.has_video, col_id=183),
        "sparse_343": sparse(segment(item.pic_info.pic_num, [0, 1, 2, 3, 4, 10, 20, 50, 100]), col_id=184),

        "sparse_1001": sparse(item_stat.bucket_pv_ctr_smooth, col_id=1001),
        "sparse_1002": sparse(item_stat.bucket_pv_car_smooth, col_id=1002),
        "sparse_1003": sparse(item_stat.bucket_pv_cvr_smooth, col_id=1003),
        "sparse_1004": sparse(item_stat.bucket_pv_ctcvr_smooth, col_id=1004),

        "sparse_1005": sparse(item_stat.bucket_uv_ctr_smooth, col_id=1005),
        "sparse_1006": sparse(item_stat.bucket_uv_car_smooth, col_id=1006),
        "sparse_1007": sparse(item_stat.bucket_uv_cvr_smooth, col_id=1007),
        "sparse_1008": sparse(item_stat.bucket_uv_ctcvr_smooth, col_id=1008),

        "sparse_1009": sparse(item_stat.pv_ctr_30d, col_id=1009),
        "sparse_1010": sparse(item_stat.pv_car_30d, col_id=1010),
        "sparse_1011": sparse(item_stat.pv_cvr_30d, col_id=1011),
        "sparse_1012": sparse(item_stat.pv_ctcvr_30d, col_id=1012),

        "sparse_1013": sparse(item_stat.pv_ctr_5d, col_id=1013),
        "sparse_1014": sparse(item_stat.pv_car_5d, col_id=1014),
        "sparse_1015": sparse(item_stat.pv_cvr_5d, col_id=1015),
        "sparse_1016": sparse(item_stat.pv_ctcvr_5d, col_id=1016),

        "sparse_1017": sparse(item_stat.pv_ctr_1d, col_id=1017),
        "sparse_1018": sparse(item_stat.pv_car_1d, col_id=1018),
        "sparse_1019": sparse(item_stat.pv_cvr_1d, col_id=1019),
        "sparse_1020": sparse(item_stat.pv_ctcvr_1d, col_id=1020),

        "sparse_1021": sparse(item_stat.uv_ctr_30d, col_id=1021),
        "sparse_1022": sparse(item_stat.uv_car_30d, col_id=1022),
        "sparse_1023": sparse(item_stat.uv_cvr_30d, col_id=1023),
        "sparse_1024": sparse(item_stat.uv_ctcvr_30d, col_id=1024),

        "sparse_1025": sparse(item_stat.uv_ctr_5d, col_id=1025),
        "sparse_1026": sparse(item_stat.uv_car_5d, col_id=1026),
        "sparse_1027": sparse(item_stat.uv_cvr_5d, col_id=1027),
        "sparse_1028": sparse(item_stat.uv_ctcvr_5d, col_id=1028),

        "sparse_1029": sparse(item_stat.uv_ctr_1d, col_id=1029),
        "sparse_1030": sparse(item_stat.uv_car_1d, col_id=1030),
        "sparse_1031": sparse(item_stat.uv_cvr_1d, col_id=1031),
        "sparse_1032": sparse(item_stat.uv_ctcvr_1d, col_id=1032),

        "dense_1055": cast(item_stat.pv_ctr_smooth, F32),
        "dense_1056": cast(item_stat.pv_car_smooth, F32),
        "dense_1057": cast(item_stat.pv_cvr_smooth, F32),
        "dense_1058": cast(item_stat.pv_ctcvr_smooth, F32),

        "dense_1059": cast(item_stat.uv_ctr_smooth, F32),
        "dense_1060": cast(item_stat.uv_car_smooth, F32),
        "dense_1061": cast(item_stat.uv_cvr_smooth, F32),
        "dense_1062": cast(item_stat.uv_ctcvr_smooth, F32),

        "dense_1063": cast(item_stat.pv_ctr_30d, F32),
        "dense_1064": cast(item_stat.pv_car_30d, F32),
        "dense_1065": cast(item_stat.pv_cvr_30d, F32),
        "dense_1066": cast(item_stat.pv_ctcvr_30d, F32),

        "dense_1067": cast(item_stat.pv_ctr_5d, F32),
        "dense_1068": cast(item_stat.pv_car_5d, F32),
        "dense_1069": cast(item_stat.pv_cvr_5d, F32),
        "dense_1070": cast(item_stat.pv_ctcvr_5d, F32),

        "dense_1071": cast(item_stat.pv_ctr_1d, F32),
        "dense_1072": cast(item_stat.pv_car_1d, F32),
        "dense_1073": cast(item_stat.pv_cvr_1d, F32),
        "dense_1074": cast(item_stat.pv_ctcvr_1d, F32),

        "dense_1075": cast(item_stat.uv_ctr_30d, F32),
        "dense_1076": cast(item_stat.uv_car_30d, F32),
        "dense_1077": cast(item_stat.uv_cvr_30d, F32),
        "dense_1078": cast(item_stat.uv_ctcvr_30d, F32),

        "dense_1079": cast(item_stat.uv_ctr_5d, F32),
        "dense_1080": cast(item_stat.uv_car_5d, F32),
        "dense_1081": cast(item_stat.uv_cvr_5d, F32),
        "dense_1082": cast(item_stat.uv_ctcvr_5d, F32),

        "dense_1083": cast(item_stat.uv_ctr_1d, F32),
        "dense_1084": cast(item_stat.uv_car_1d, F32),
        "dense_1085": cast(item_stat.uv_cvr_1d, F32),
        "dense_1086": cast(item_stat.uv_ctcvr_1d, F32),

        "sparse_1033": sparse(item_stat.bucket_click_pv_30d, col_id=1033),
        "sparse_1034": sparse(item_stat.bucket_cart_pv_30d, col_id=1034),
        "sparse_1035": sparse(item_stat.bucket_order_pv_30d, col_id=1035),
        "sparse_1036": sparse(item_stat.bucket_click_pv_5d, col_id=1036),
        "sparse_1037": sparse(item_stat.bucket_cart_pv_5d, col_id=1037),
        "sparse_1038": sparse(item_stat.bucket_order_pv_5d, col_id=1038),
        "sparse_1039": sparse(item_stat.bucket_click_pv_1d, col_id=1039),
        "sparse_1040": sparse(item_stat.bucket_cart_pv_1d, col_id=1040),

        "sparse_1041": sparse(item_stat.bucket_click_uv_30d, col_id=1041),
        "sparse_1042": sparse(item_stat.bucket_cart_uv_30d, col_id=1042),
        "sparse_1043": sparse(item_stat.bucket_order_uv_30d, col_id=1043),
        "sparse_1044": sparse(item_stat.bucket_click_uv_5d, col_id=1044),
        "sparse_1045": sparse(item_stat.bucket_cart_uv_5d, col_id=1045),
        "sparse_1046": sparse(item_stat.bucket_order_uv_5d, col_id=1046),
        "sparse_1047": sparse(item_stat.bucket_click_uv_1d, col_id=1047),
        "sparse_1048": sparse(item_stat.bucket_cart_uv_1d, col_id=1048),

        "sparse_1049": sparse(item_stat.bucket_click_uv_smooth, col_id=1049),
        "sparse_1050": sparse(item_stat.bucket_cart_uv_smooth, col_id=1050),
        "sparse_1051": sparse(item_stat.bucket_order_uv_smooth, col_id=1051),

        "sparse_1052": sparse(item_stat.bucket_click_pv_smooth, col_id=1052),
        "sparse_1053": sparse(item_stat.bucket_cart_pv_smooth, col_id=1053),
        "sparse_1054": sparse(item_stat.bucket_order_pv_smooth, col_id=1054)

        #####################################################################################################################################
        #####################################################################################################################################

    }

    # ItemExtra
    features_item_ext = {
        # sparse_seq
        "sparse_seq_item_ttl_segs": sparse_seq(item_ext.item_tags.title_words, col_id=1055, fixed_length=50),  # 商品标题分词列表
        "sparse_seq_item_ttl_main_prods": sparse_seq(item_ext.item_tags.title_main_prods, col_id=1056, fixed_length=50),  # 商品标题NER结果-主产品词
        "sparse_seq_item_ttl_vice_prods": sparse_seq(item_ext.item_tags.title_vice_prods, col_id=1057, fixed_length=50),  # 商品标题NER结果-副产品词
        "sparse_seq_item_ttl_props": sparse_seq(item_ext.item_tags.title_props, col_id=1058, fixed_length=50),  # 商品标题NER结果-属性词
        "sparse_seq_item_add_main_prods": sparse_seq(item_ext.item_tags.add_main_prods, col_id=1059, fixed_length=50),  # 商品GU资料补充-主产品词
        "sparse_seq_item_add_vice_prods": sparse_seq(item_ext.item_tags.add_vice_prods, col_id=1060, fixed_length=50),  # 商品GU资料补充-副产品词
        "sparse_seq_item_add_props": sparse_seq(item_ext.item_tags.add_props, col_id=1061, fixed_length=50),  # 商品GU资料补充-属性词

        "sparse_seq_spu_clk_qry_terms": sparse_seq(item_ext.item_tags.clk_qry_terms, col_id=1062, fixed_length=50),  # 商品热门query分词列表 (取高点击/加购Q-I数据, group by item得到query分词列表)
        "sparse_seq_item_wear_tags_mining": sparse_seq(item_ext.item_tags.wear_tags_mining, col_id=1063, fixed_length=50),  # 穿戴类标签挖掘 (细粒度的颜色/版型/风格等标签)

        "sparse_seq_item_1gram": sparse_seq(item_ext.item_title_ngram.unigram_list, col_id=1064, fixed_length=50),  # 商品标题 unigram列表
        "sparse_seq_item_2gram": sparse_seq(item_ext.item_title_ngram.bigram_list, col_id=1065, fixed_length=50),  # 商品标题 bigram列表
        "sparse_seq_item_3gram": sparse_seq(item_ext.item_title_ngram.trigram_list, col_id=1066, fixed_length=50),  # 商品标题 trigram列表

        # dense_list
        "dense_seq_1067": F32List.variable(size=300).assign(item_ext.item_emb.emb_bert_rel).padding(0.0),  # 商品标题 BERT向量
        "dense_seq_1068": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_word_mean).padding(0.0),  # 商品标题 W2V向量 词粒度mean
        "dense_seq_10679": F32List.variable(size=128).assign(item_ext.item_emb.emb_w2v_char_mean).padding(0.0),  # 商品标题 W2V向量 字粒度mean
    }

    features.update(features_item)
    features.update(features_item_ext)
    fe.save_by_dict(features)
