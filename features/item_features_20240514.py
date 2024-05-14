# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Liwen Zhang (victor.zhang@vipshop.com)
# Author: Weiqi Kong (ike.kong@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.repeated import UI32List
from fepie.frontend.ast.save import FeatureExtract
from schema.ItemEntitySearch import ItemSchema


def create_item_features(item: ItemSchema, fe: FeatureExtract):
    features = {
        "sparse_302": sparse(item.spu_info.is_new, col_id=302),
        "sparse_601": sparse(item.goods_id, col_id=601),
        "sparse_602": sparse(item.spu_info.spu_id, col_id=602),
        "sparse_seq_spu_gender": sparse_seq(item.spu_info.gender[:50], 604, fixed_length=50),
        "sparse_609": sparse(item.cat3_id, col_id=609),
        "sparse_610": sparse(item.cat2_id, col_id=610),
        "sparse_611": sparse(item.brandsn, col_id=611),
        "sparse_612": sparse(item.brandsn_level, col_id=612),
        "sparse_614": sparse(
            segment(
                item.goods_price_info.vipshop_price,
                [0.000001, 29.0, 39.1, 55.0, 69.0, 81.0, 99.0, 116.0, 129.0, 149.0,
                    169.0, 198.0, 228.0, 259.0, 299.0, 367.0, 449.0, 588.0, 799.0, 1299.0],
                start=-1
            ),
            col_id=614,
        ),
        "sparse_619": sparse(
            segment(item.goods_appraise_info.reputation_num,
                    [0, 1, 2, 3, 4, 6, 10, 20, 50, 100], start=-1),
            col_id=619,
        ),
        "sparse_620": sparse(
            segment(item.goods_appraise_info.reputation_pic_num,
                    [0, 1, 2, 3, 4, 10, 20, 50, 100], start=-1),
            col_id=620,
        ),
        "sparse_622": sparse(
            segment(
                item.goods_stat_info.click_count_30d,
                [0, 1, 3, 7, 13, 22, 34, 51, 73, 102, 141, 193,
                    265, 365, 509, 724, 1065, 1664, 2879, 6245], start=-1,
            ),
            col_id=622,
        ),
        "sparse_624": sparse(
            segment(item.goods_stat_info.add_cart_count_30d,
                    [0, 1, 3, 7, 14, 27, 51, 106, 281], start=-1),
            col_id=624,
        ),
        "sparse_626": sparse(
            segment(
                item.goods_stat_info.click_order_rate_30d,
                [0.000001, 0.001, 0.004, 0.006, 0.008, 0.01, 0.012, 0.015,
                    0.017, 0.021, 0.026, 0.032, 0.04, 0.052, 0.073, 0.114, 0.25],
                start=-1
            ),
            col_id=626,
        ),
        "dense_637": log(truncate(item.goods_price_info.arrival_price, 2, 2000), base=2),
        "sparse_seq_spu_sellpoint": sparse_seq(item.spu_info.spu_sellpoint[:50], 640, fixed_length=50),

        "sparse_801": sparse(segment(item.goods_price_info.market_price, bucket=[0, 30, 50, 70, 87.999, 120, 160, 200, 300, 400, 550, 700, 850, 1000, 1500, 2000, 2500, 3000, 5000, 10000], start=-1), col_id=801),

        "sparse_802": sparse(segment(item.goods_stat_info.click_count_90d, bucket=[1, 3, 5, 10, 20, 30, 50, 80, 100, 200, 300, 500, 800, 1000, 2000, 3000, 5000, 8000, 10000], start=-1), col_id=802),
        "sparse_803": sparse(segment(item.goods_stat_info.add_cart_count_90d, bucket=[0, 2, 6, 14, 28, 58, 128, 200, 300, 353, 400, 600, 800, 1000, 1500, 2000, 2500, 3000, 5000, 8000, 10000], start=-1), col_id=803),
        "sparse_804": sparse(segment(item.goods_stat_info.click_order_rate_90d, bucket=[0.000001, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.15, 0.2, 0.25, 0.30, 0.35, 0.5, 0.75], start=-1), col_id=804),
        "sparse_806": sparse(segment(item.goods_stat_info.cart_order_rate_90d, bucket=[0.000001, 0.005, 0.01, 0.012, 0.015, 0.017, 0.019, 0.021, 0.023, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.10, 0.15, 0.2, 0.25, 0.30, 0.35, 0.5, 0.75], start=-1), col_id=806),
        "sparse_808": sparse(segment(item.goods_stat_info.history_order_price_90d, bucket=[0, 30, 50, 80, 100, 120, 150, 180, 200, 300, 350, 400, 500, 1000, 3000, 5000, 10000], start=-1), col_id=808),
        "sparse_809": sparse(segment(item.goods_price_info.arrival_price / item.goods_price_info.vipshop_price, bucket=[0.000001, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.62, 0.64, 0.66, 0.68, 0.7, 0.72, 0.74, 0.76, 0.78, 0.8, 0.82, 0.84, 0.86, 0.88, 0.9, 0.92, 0.94, 0.96, 0.98, 1.0, 1.1], start=-1), col_id=809),
        "sparse_813": sparse(item.cd_level, col_id=813),
        "sparse_816": sparse(item.spu_info.is_new, item.brandsn, col_id=816),
        "sparse_820": sparse(item.brandsn, item.cat3_id, segment(item.goods_price_info.arrival_price / item.goods_price_info.external_price, bucket=[0.000001, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1], start=-1), col_id=820),

        "sparse_866": sparse(item.cat3_id, item.brandsn, col_id=866),
        "sparse_868": sparse(item.brandsn, item.cd_level, col_id=868),
        "sparse_870": sparse(item.brandsn_level, item.cd_level, col_id=870),

        "sparse_905": sparse(segment((item.goods_stat_info.add_cart_count_30d + 1) / (item.goods_stat_info.click_count_30d + 1000), bucket=[0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0], start=-1), col_id=905),
        "sparse_907": sparse(segment((item.goods_stat_info.order_count_30d + 1) / (item.goods_stat_info.add_cart_count_30d + 500), bucket=[0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0], start=-1), col_id=907),

    }
    fe.save_by_dict(features)
