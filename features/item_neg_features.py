# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Xin Wen (xin08.wen@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.primitive import F32
from fepie.frontend.ast.repeated import F32List
from fepie.frontend.ast.save import FeatureExtract

from schema.ItemEntity import ItemSchema as ISchema
from schema.sea_recall_item_extra import SearchRecallItemExtraSchema as IESchema
from schema.ItemRT import ItemRTSchema
from schema.search_item_statistic import SearchItemStaSchema


def create_item_neg_features(item: ISchema, item_rt: ItemRTSchema, item_ext: IESchema, item_stat: SearchItemStaSchema, fe: FeatureExtract):
    features = dict()

    # Item
    features_item = {
        # sparse
        "sparse_101_n": sparse(item.goods_id, col_id=101),  # goods_id
        "sparse_102_n": sparse(item.spu_info.spu_id, col_id=102),  # spu_id
        "sparse_103_n": sparse(item.cat3_id, col_id=103),  # 三级类目id
        "sparse_104_n": sparse(item.brandsn, col_id=104),  # 品牌sn

        "sparse_105_n": sparse(item.cat2_id, col_id=105),
        "sparse_106_n": sparse(item.brandsn_level, col_id=106),  # 品牌等级
        "sparse_107_n": sparse(segment(item.goods_price_info.arrival_price, [0.000001,25.0,36.0,47.4,59.0,69.0,80.0,94.0,107.0,121.0,139.0,158.0,179.0,205.02,241.0,288.0,349.0,444.6,599.0,999.0], start=-1), 107),
        "sparse_108_n": sparse(segment(item.goods_price_info.vipshop_price, [0.000001,29.0,39.1,55.0,69.0,81.0,99.0,116.0,129.0,149.0,169.0,198.0,228.0,259.0,299.0,367.0,449.0,588.0,799.0,1299.0], start=-1), 108),
        "sparse_109_n": sparse(item.pic_info.has_video, 109),
        "sparse_110_n": sparse(item.pic_info.pic_num, 110),
        "sparse_111_n": sparse(segment(item.goods_appraise_info.reputation_num, [0,1,2,3,4,6,10,20,50,100], start=-1), 111),
        "sparse_112_n": sparse(segment(item.goods_appraise_info.reputation_pic_num, [0,1,2,3,4,10,20,50,100], start=-1), 112),
        "sparse_113_n": sparse(segment(item.goods_appraise_info.comments_satisfied_ratio, [0.000001,0.5,0.67,0.75,0.86,0.90,0.95,0.96,0.97,0.98,0.99], start=-1), 113),
        "sparse_114_n": sparse(segment(item.goods_stat_info.click_count_30d, [0,1,3,7,13,22,34,51,73,102,141,193,265,365,509,724,1065,1664,2879,6245], start=-1), 114),
        "sparse_115_n": sparse(segment(item.goods_stat_info.add_cart_count_30d, [0,1,3,7,14,27,51,106,281], start=-1), 115),
        "sparse_116_n": sparse(segment(item.goods_stat_info.click_order_rate_30d, [0.000001,0.001,0.004,0.006,0.008,0.01,0.012,0.015,0.017,0.021,0.026,0.032,0.04,0.052,0.073,0.114,0.25], start=-1), 116),
        "sparse_117_n": sparse(segment(item.goods_stat_info.goods_return_rate_30d, [0.000001,0.02,0.071,0.114,0.154,0.2,0.241,0.286,0.333,0.389,0.464,0.514,0.667],start=-1), 117),

        "sparse_seq_items_n": sparse_seq(item.spu_info.spu_item, col_id=118, fixed_length=50),
        "sparse_seq_stype_n": sparse_seq(item.spu_info.spu_style, col_id=119, fixed_length=50),
        "sparse_seq_sell_point_n": sparse_seq(item.spu_info.spu_sellpoint, col_id=120, fixed_length=50),
        "sparse_121_n": sparse(segment(item_rt.pv_count_3h, [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000], start=-1), segment(item_rt.click_count_3h/item_rt.pv_count_3h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 121),
        "sparse_122_n": sparse(segment(item_rt.click_count_3h, [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000], start=-1), segment(item_rt.add_cart_count_3h/item_rt.click_count_3h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 122),
        "sparse_123_n": sparse(segment(item_rt.add_cart_count_3h, [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000],start=-1), segment(item_rt.order_count_3h/item_rt.add_cart_count_3h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 123),
        "sparse_124_n": sparse(segment(item_rt.pv_count_24h, [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000], start=-1), segment(item_rt.click_count_24h/item_rt.pv_count_24h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 124),
        "sparse_125_n": sparse(segment(item_rt.click_count_24h, [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000],start=-1), segment(item_rt.add_cart_count_24h/item_rt.click_count_24h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0],start=-1), 125),
        "sparse_126_n": sparse(segment(item_rt.pv_count_72h,  [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000], start=-1), segment(item_rt.click_count_72h/item_rt.pv_count_72h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 126),
        "sparse_127_n": sparse(segment(item_rt.click_count_72h, [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000], start=-1), segment(item_rt.add_cart_count_72h/item_rt.click_count_72h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0],start=-1), 127),
        "sparse_128_n": sparse(segment(item_rt.add_cart_count_72h, [0, 10, 50, 100, 200, 500, 800, 1200, 1800, 3000, 5000, 10000], start=-1), segment(item_rt.order_count_72h/item_rt.add_cart_count_72h, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0],start=-1), 128),

        "sparse_129_n": sparse(segment(item_rt.goods_completeness_score, [0, 10, 20, 30, 40, 50,60,70,80,90,100],start=-1), 129),
        "sparse_130_n": sparse(segment(item_rt.spu_completeness_score, [0, 10, 20, 30, 40, 50,60,70,80,90,100],start=-1), 130),
        "sparse_131_n": sparse(segment(item_rt.pay_price_rt, [0.000001,25.0,36.0,47.4,59.0,69.0,80.0,94.0,107.0,121.0,139.0,158.0,179.0,205.02,241.0,288.0,349.0,444.6,599.0,999.0],start=-1), 131),
        "sparse_132_n": sparse(segment(item_rt.total_num,  [0, 10, 50, 100, 500, 1000, 5000,10000],start=-1), segment(item_rt.cart_hold_num/item_rt.total_num, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 132),
        "sparse_133_n": sparse(segment(item_rt.total_num, [0, 10, 50, 100, 500, 1000, 5000,10000],start=-1), segment(item_rt.leaving_num/item_rt.total_num, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 133),
        "sparse_134_n": sparse(segment(item_rt.size_num, [0,1,2,3,4,5,6,7,8,9,10,15,20,50,100,200], start=-1), 134),
        "sparse_135_n": sparse(item_rt.is_main_type_out_of_stock, 135),
        "sparse_136_n": sparse(item.goods_id, item_rt.is_main_type_out_of_stock, 136),
        "sparse_137_n": sparse(item.cat3_id, item_rt.is_main_type_out_of_stock, 137),
        "sparse_138_n": sparse(item.brandsn, item_rt.is_main_type_out_of_stock, 138),
        "sparse_139_n": sparse(segment(item_rt.out_of_stock_size_num/item_rt.size_num, [0.0000001,0.01,0.02,0.03,0.04,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 139),
        "sparse_140_n": sparse(segment(item_rt.search_goods_hot_result, [0.0,5.0,10.0,15.0,20.0,25.0,30.0,35.0,40.0,45.0,50.0,55.0,60.0,65.0,70.0,75.0,80.0,85.0,90.0,95.0,100.0,105.0,110.0,115.0,120.0], start=-1), 140),
        "sparse_141_n": sparse(segment(item_rt.search_spu_hot_result, [0.0,5.0,10.0,15.0,20.0,25.0,30.0,35.0,40.0,45.0,50.0,55.0,60.0,65.0,70.0,75.0,80.0,85.0,90.0,95.0,100.0,105.0,110.0,115.0,120.0], start=-1), 141),

        "sparse_seq_color_n": sparse_seq(item.pic_info.color, fixed_length=50, col_id=142),
        "sparse_seq_size_n": sparse_seq(item.pic_info.size, fixed_length=50, col_id=143),

        "sparse_144_n": sparse(item.spu_info.is_new, 144),
        "sparse_145_n": sparse(item.spu_info.is_hot, 145),
        "sparse_146_n": sparse(segment(item_rt.last_3hours_price, [0.000001,25.0,36.0,47.4,59.0,69.0,80.0,94.0,107.0,121.0,139.0,158.0,179.0,205.02,241.0,288.0,349.0,444.6,599.0,999.0], start=-1), 146),
        "sparse_147_n": sparse(segment(item_rt.pay_price_rt - item_rt.last_3hours_price, [-90.0,-55.0,-40.0,-32.0,-27.0,-23.0,-20.0,-18.0,-16.0,-14.0,-12.0,-10.75,-10.0,-8.0,-7.0,-5.92,-4.0,-3.0,-0.5,0.5,5.0], start=-1), 147),
        "sparse_148_n": sparse(segment((item_rt.pay_price_rt - item_rt.last_3hours_price)/item_rt.last_3hours_price, [-0.2785,-0.2216,-0.1964,-0.1702,-0.1523,-0.1435,-0.1159,-0.1059,-0.1022,-0.1006,-0.097,-0.0757,-0.0571,-0.0517,-0.05,-0.0307,-0.005,0.005,0.0531], start=-1), 148),
        "saprse_149_n": sparse(segment(item_rt.pay_price_rt - item_rt.external_price, [-384.0,-216.7,-151.0,-115.0,-91.0,-74.0,-61.0,-51.0,-42.0,-36.0,-30.0,-24.95,-20.0,-16.0,-12.0,-9.0,-5.0,-1.0,-0.5,0.5,30.0], start=-1), 149),
        "sparse_150_n": sparse(segment((item_rt.pay_price_rt - item_rt.external_price)/item_rt.external_price, [-0.634,-0.531,-0.463,-0.4104,-0.3689,-0.333,-0.301,-0.2725,-0.2433,-0.2169,-0.1933,-0.1675,-0.1445,-0.1173,-0.1,-0.07,-0.0468,-0.002,-0.005,0.005,0.185], start=-1), 150),
        "sparse_151_n": sparse(segment(item_rt.pay_price_rt - item.goods_price_info.arrival_price_7d, [-26.5,-15.375,-10.375,-7.5,-5.4,-3.5,-1.987,-0.5,0.5,1.5,3.0,3.642,5.0,6.318,8.625,10.25,13.428,19.081,25.625,40.0,72.952], start=-1), 151),
        "sparse_152_n": sparse(segment((item_rt.pay_price_rt - item.goods_price_info.arrival_price_7d)/item.goods_price_info.arrival_price_7d, [-0.146,-0.1032,-0.0832,-0.056,-0.0442,-0.035,-0.0203,-0.005,0.005,0.0106,0.0237,0.0418,0.0535,0.0632,0.0737,0.088,0.1096,0.1294,0.1672,0.2284,0.356], start=-1), 152),
        "sparse_153_n": sparse(segment(item_rt.pay_price_rt - item.goods_price_info.arrival_price_30d, [-34.1,-20.8,-14.8,-11.2,-8.5,-6.4,-4.5,-2.9,-1.4,-0.5,0.5,1.8,2.8,3.8,5.1,7.0,9.6,12.9,19.3,30.0,59.6], start=-1), 153),
        "sparse_154_n": sparse(segment((item_rt.pay_price_rt - item.goods_price_info.arrival_price_30d)/item.goods_price_info.arrival_price_30d, [-0.179,-0.133,-0.102,-0.083,-0.0672,-0.0544,-0.0438,-0.0287,-0.0104,-0.005,0.005,0.0165,0.03,0.0399,0.0503,0.0595,0.0736,0.0947,0.123,0.172,0.278], start=-1)),

        "sparse_155_n": sparse(segment((item_rt.click_count_3h+1)/(item_rt.pv_count_3h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 155),
        "sparse_156_n": sparse(segment((item_rt.add_cart_count_3h + 1)/(item_rt.click_count_3h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 156),
        "sparse_157_n": sparse(segment((item_rt.order_count_3h + 1)/(item_rt.add_cart_count_3h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 157),
        "saprse_158_n": sparse(segment((item_rt.click_count_24h + 1)/(item_rt.pv_count_24h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 158),
        "sparse_159_n": sparse(segment((item_rt.add_cart_count_24h + 1)/(item_rt.pv_count_24h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1),159),
        "sparse_160_n": sparse(segment((item_rt.order_count_24h + 1)/(item_rt.add_cart_count_24h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 160),
        "sparse_161_n": sparse(segment((item_rt.click_count_72h + 1)/(item_rt.pv_count_72h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 161),
        "sparse_162_n": sparse(segment((item_rt.add_cart_count_72h + 1)/(item_rt.click_count_72h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 162),
        "sparse_163_n": sparse(segment((item_rt.order_count_72h + 1)/(item_rt.add_cart_count_72h + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 163),
        "sparse_164_n": sparse(segment((item.goods_stat_info.add_cart_count_30d + 1)/(item.goods_stat_info.click_count_30d + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 164),
        "sparse_165_n": sparse(segment((item.goods_stat_info.order_count_30d + 1)/(item.goods_stat_info.click_count_30d + 1000), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0], start=-1), 165),
        "sparse_166_n": sparse(segment((item.goods_stat_info.order_count_30d + 1)/(item.goods_stat_info.add_cart_count_30d + 500), [0.0000001,0.005,0.007,0.01,0.015,0.017,0.02,0.025,0.03,0.035,0.04,0.045,0.05,0.075,0.1,0.125,0.15,0.175,0.2,0.25,0.3,0.4,0.5,1.0],start=-1), 166),


        "sparse_167_n": sparse(
            item.cat2_id,
            segment(item.goods_price_info.arrival_price, bucket=[0.000001, 25.0, 36.0, 47.4, 59.0, 69.0, 80.0, 94.0, 107.0, 121.0, 139.0, 158.0, 179.0, 205.02, 241.0, 288.0, 349.0, 444.6, 599.0, 999.0], start=-1),
            col_id=167
        ),
        "sparse_168_n": sparse(
            item.cat2_id,
            segment(item.goods_appraise_info.comments_satisfied_ratio, bucket=[0.000001, 0.5, 0.67, 0.75, 0.86, 0.90, 0.95, 0.96, 0.97, 0.98, 0.99], start=-1),
            col_id=168
        ),
        "sparse_169_n": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_count_30d, bucket=[0, 1, 3, 7, 13, 22, 34, 51, 73, 102, 141, 193, 265, 365, 509, 724, 1065, 1664, 2879, 6245], start=-1),
            col_id=169
        ),
        "sparse_170_n": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.add_cart_count_30d, bucket=[0, 1, 3, 7, 14, 27, 51, 106, 281], start=-1),
            col_id=170
        ),
        "sparse_171_n": sparse(
            item.cat2_id,
            segment(item.goods_stat_info.click_order_rate_30d, bucket=[0.000001, 0.001, 0.004, 0.006, 0.008, 0.01, 0.012, 0.015, 0.017, 0.021, 0.026, 0.032, 0.04, 0.052, 0.073, 0.114, 0.25], start=-1),
            col_id=171
        ),

        # sparse_seq
        "sparse_seq_spu_gender_n": sparse_seq(item.spu_info.gender, col_id=105, fixed_length=50),  # 商品适用性别,这里和用户的性别保持一致
        "sparse_seq_spu_season_n": sparse_seq(item.spu_info.suit_season, col_id=332, fixed_length=50),  # 商品适用季节
        "sparse_seq_spu_main_prod_id_n": sparse_seq(item.spu_info.main_prod_id_st, col_id=335, fixed_length=50),  # 商品主产品词id

        "sparse_seq_spu_ext_prod_id_n": sparse_seq(item.spu_info.ext_prod_id_lst, col_id=335, fixed_length=50),  # 商品副产品词id
        "sparse_seq_spu_prop_id_n": sparse_seq(item.spu_info.property_id_lst, col_id=335, fixed_length=50),  # 商品属性词id
        "sparse_seq_item_pic_color_n": sparse_seq(item.pic_info.color, col_id=338, fixed_length=50),  # 商品颜色
        "sparse_seq_item_pic_size_n": sparse_seq(item.pic_info.size, col_id=339, fixed_length=50),  # 商品尺码
        "sparse_seq_item_crowd_n": sparse_seq(item.spu_applicable_gender, col_id=340, fixed_length=50),  # 商品适用性别/人群

        # 如下的特征并不明确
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
