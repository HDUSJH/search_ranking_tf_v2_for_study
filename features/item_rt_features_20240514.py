# Copyright 2022 Vipshop Inc. All Rights Reserved.
# Author: Weiqi Kong (ike.kong@vipshop.com)
#

from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.ItemRT import ItemRTSchema
from schema.ItemEntitySearch import ItemSchema


def create_item_rt_features(item_rt: ItemRTSchema, item: ItemSchema, fe: FeatureExtract):
    count_segment = [0, 10, 50, 100, 200, 500,
                     800, 1200, 1800, 3000, 5000, 10000]
    rate_segment = [0.0000001, 0.01, 0.02, 0.03, 0.04, 0.05, 0.075,
                    0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0]
    score_segment = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    total_number_segment = [0, 10, 50, 100, 500, 1000, 5000, 10000]
    hot_result_segment = [0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0,
                          55.0, 60.0, 65.0, 70.0, 75.0, 80.0, 85.0, 90.0, 95.0, 100.0, 105.0, 110.0, 115.0, 120.0]
    features = {
        "sparse_651": sparse(
            segment(item_rt.pv_count_3h, count_segment, start=-1),
            segment(item_rt.click_count_3h /
                    item_rt.pv_count_3h, rate_segment, start=-1),
            col_id=651,
        ),
        "sparse_653": sparse(
            segment(item_rt.add_cart_count_3h, count_segment, start=-1),
            segment(item_rt.order_count_3h /
                    item_rt.add_cart_count_3h, rate_segment, start=-1),
            col_id=653,
        ),
        "sparse_654": sparse(
            segment(item_rt.pv_count_24h, count_segment, start=-1),
            segment(item_rt.click_count_24h /
                    item_rt.pv_count_24h, rate_segment, start=-1),
            col_id=654,
        ),
        "sparse_657": sparse(
            segment(item_rt.pv_count_72h, count_segment, start=-1),
            segment(item_rt.click_count_72h /
                    item_rt.pv_count_72h, rate_segment, start=-1),
            col_id=657,
        ),
        "sparse_658": sparse(
            segment(item_rt.click_count_72h, count_segment, start=-1),
            segment(item_rt.add_cart_count_72h /
                    item_rt.click_count_72h, rate_segment, start=-1),
            col_id=658,
        ),
        "sparse_661": sparse(segment(item_rt.goods_completeness_score, score_segment, start=-1), col_id=661),
        "sparse_662": sparse(segment(item_rt.spu_completeness_score, score_segment, start=-1), col_id=662),
        "sparse_666": sparse(
            segment(item_rt.total_num, total_number_segment, start=-1),
            segment(item_rt.cart_hold_num / item_rt.total_num,
                    rate_segment, start=-1),
            col_id=666,
        ),
        "sparse_667": sparse(
            segment(item_rt.total_num, total_number_segment, start=-1),
            segment(item_rt.leaving_num / item_rt.total_num,
                    rate_segment, start=-1),
            col_id=667,
        ),
        "sparse_669": sparse(
            segment(item_rt.size_num, [0, 1, 2, 3, 4,
                    5, 6, 7, 8, 9, 10, 15, 20, 50, 100, 200], start=-1),
            col_id=669,
        ),
        "sparse_672": sparse(item.goods_id, item_rt.is_main_type_out_of_stock, col_id=672),
        "sparse_673": sparse(item.cat3_id, item_rt.is_main_type_out_of_stock, col_id=673),
        "sparse_675": sparse(segment(item_rt.out_of_stock_size_num / item_rt.size_num, rate_segment, start=-1), col_id=675),
        "sparse_676": sparse(segment(item_rt.search_goods_hot_result, hot_result_segment, start=-1), col_id=676),
        "dense_691": log(truncate(item_rt.search_goods_hot_result, 2, 1024), base=2),
        "dense_692": log(truncate(item_rt.search_spu_hot_result, 2, 1024), base=2),
        "sparse_seq_color": sparse_seq(item.pic_info.color[:50], 641, fixed_length=50),
        "sparse_seq_size": sparse_seq(item.pic_info.size[:50], 642, fixed_length=50),

        "sparse_305": sparse(
            segment(
                item_rt.last_3hours_price,
                [0.000001, 25.0, 36.0, 47.4, 59.0, 69.0, 80.0, 94.0, 107.0, 121.0,
                    139.0, 158.0, 179.0, 205.02, 241.0, 288.0, 349.0, 444.6, 599.0, 999.0],
                start=-1
            ),
            col_id=305,
        ),
        "sparse_308": sparse(
            segment(
                (item_rt.pay_price_rt - item_rt.last_3hours_price) /
                item_rt.last_3hours_price,
                [-0.2785, -0.2216, -0.1964, -0.1702, -0.1523, -0.1435, -0.1159, -0.1059, -0.1022, -
                    0.1006, -0.097, -0.0757, -0.0571, -0.0517, -0.05, -0.0307, -0.005, 0.005, 0.0531],
                start=-1
            ),
            col_id=308,
        ),
        "sparse_314": sparse(
            segment(
                (item_rt.pay_price_rt - item.goods_price_info.arrival_price_30d) /
                item.goods_price_info.arrival_price_30d,
                [-0.179, -0.133, -0.102, -0.083, -0.0672, -0.0544, -0.0438, -0.0287, -0.0104, -0.005,
                    0.005, 0.0165, 0.03, 0.0399, 0.0503, 0.0595, 0.0736, 0.0947, 0.123, 0.172, 0.278],
                start=-1
            ),
            col_id=314,
        ),

        "sparse_896": sparse(
            segment(
                (item_rt.click_count_3h + 1.) / (item_rt.pv_count_3h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=896
        ),
        "sparse_897": sparse(
            segment(
                (item_rt.add_cart_count_3h + 1.) /
                (item_rt.click_count_3h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=897
        ),
        "sparse_899": sparse(
            segment(
                (item_rt.click_count_24h + 1.) /
                (item_rt.pv_count_24h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=899
        ),
        "sparse_900": sparse(
            segment(
                (item_rt.add_cart_count_24h + 1.) /
                (item_rt.click_count_24h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=900
        ),
        "sparse_901": sparse(
            segment(
                (item_rt.order_count_24h + 1.) /
                (item_rt.add_cart_count_24h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=901
        ),
        "sparse_902": sparse(
            segment(
                (item_rt.click_count_72h + 1.) /
                (item_rt.pv_count_72h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=902
        ),
        "sparse_903": sparse(
            segment(
                (item_rt.add_cart_count_72h + 1.) /
                (item_rt.click_count_72h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=903
        ),
        "sparse_904": sparse(
            segment(
                (item_rt.order_count_72h + 1.) /
                (item_rt.add_cart_count_72h + 1000.),
                [0.0000001, 0.005, 0.007, 0.01, 0.015, 0.017, 0.02, 0.025, 0.03, 0.035, 0.04,
                    0.045, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0],
                start=-1
            ),
            col_id=904
        ),
    }
    fe.save_by_dict(features)
