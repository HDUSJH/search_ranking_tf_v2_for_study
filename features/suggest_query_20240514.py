
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.suggest_query import SuggestQuerySchema


def create_suggest_query_features(query: SuggestQuerySchema, fe: FeatureExtract):
    spu_cnt = F32.variable()
    dense_spu_cnt = cond(query.filter_spu_cnt==0, cond_true=lambda:spu_cnt.set(-1.0), cond_false=lambda:spu_cnt.set(cast(query.filter_spu_cnt, F32)))
    features = {
        "sparse_401_query": sparse(query.query, col_id=401),
        "sparse_seq_402_query_seg_lst": sparse_seq(query.query_seg_lst, col_id=402, fixed_length=50),
        "sparse_seq_403_query_type": sparse_seq(query.query_type, col_id=403, fixed_length=50),
        "sparse_404_query_type_name": sparse(query.query_type_name, col_id=404),
        "sparse_405_main_product_num": sparse(query.main_product_num, col_id=405),
        "sparse_406_ext_product_num": sparse(query.ext_product_num, col_id=406),
        "sparse_407_brandsn_num": sparse(query.brandsn_num, col_id=407),
        "sparse_408_property_num": sparse(query.property_num, col_id=408),
        "sparse_409_cat_num": sparse(query.cat_num, col_id=409),
        "sparse_seq_410_lst_main_prods": sparse_seq(query.lst_main_prods, col_id=410, fixed_length=50),
        "sparse_seq_411_lst_ext_prods": sparse_seq(query.lst_ext_prods, col_id=411, fixed_length=50),
        "sparse_seq_412_lst_brandsn": sparse_seq(query.lst_brandsn, col_id=412, fixed_length=50),
        "sparse_seq_413_lst_properties": sparse_seq(query.lst_properties, col_id=413, fixed_length=50),
        "sparse_seq_414_lst_cate3": sparse_seq(query.lst_cate3, col_id=414, fixed_length=50),
        "sparse_seq_415_lst_cate3_name": sparse_seq(query.lst_cate3_name, col_id=415, fixed_length=50),
        "sparse_seq_416_lst_cate2": sparse_seq(query.lst_cate2, col_id=416, fixed_length=50),
        "sparse_seq_417_lst_cate2_name": sparse_seq(query.lst_cate2_name, col_id=417, fixed_length=50),
        "sparse_seq_418_lst_cate1": sparse_seq(query.lst_cate1, col_id=418, fixed_length=50),
        "sparse_seq_419_lst_cate1_name": sparse_seq(query.lst_cate1_name, col_id=419, fixed_length=50),
        "dense_420_max_cat3_score": max_value(get_map_values(query.cat3_score_map).to_list(), 0.001),  # 意图类目的相关性分数
        "sparse_421_max_cat1_name": sparse(query.max_cat1_name, col_id=421),
        "sparse_422_max_cat1_id": sparse(query.max_cat1_id, col_id=422),
        "sparse_423_max_cat2_name": sparse(query.max_cat2_name, col_id=423),
        "sparse_424_max_cat2_id": sparse(query.max_cat2_id, col_id=424),
        "sparse_425_max_cat3_name": sparse(query.max_cat3_name, col_id=425),
        "sparse_426_max_cat3_id": sparse(query.max_cat3_id, col_id=426),
        "sparse_427_query_cat": sparse(query.query_cat, col_id=427),
        "sparse_428_result_num": sparse(segment(query.result_num, [5,56,214,527,966,1303,1479,1617,1820,2194,2722,3200], start=-1), col_id=428),
        "sparse_429_result_num_type": sparse(query.result_num_type, col_id=429),
        "sparse_430_recall_total": sparse(segment(query.recall_total, [0,2,60,1028,4326,7149,8909,12468,16939,29965], start=-1), col_id=430),
        "sparse_433_imp_cnt_90d": sparse(segment(query.imp_cnt_90d, [4, 14, 37, 74, 133, 227, 383, 665, 1268, 3217, 7481, 54061], start=-1),col_id=433),
        "sparse_434_clk_cnt_90d": sparse(segment(query.clk_cnt_90d, [0, 1, 2, 4, 8, 14, 24, 47, 122, 288, 2146], start=-1),col_id=434),
        "sparse_435_cart_cnt_90d": sparse(segment(query.cart_cnt_90d, [0, 1, 2, 3, 5, 7, 12, 29, 67, 209], start=-1), col_id=435),
        "sparse_436_order_cnt_90d": sparse(segment(query.order_cnt_90d, [0, 1, 2, 3, 4, 6, 13, 32, 45], start=-1), col_id=436),
        "sparse_439_imp_cnt_30d": sparse(segment(query.imp_cnt_30d, [4, 8, 18, 35, 60, 98, 160, 273, 516, 1273, 2845, 19007], start=-1), col_id=439),
        "sparse_440_clk_cnt_30d": sparse(segment(query.clk_cnt_30d, [0, 1, 2, 3, 6, 11, 21, 52, 118, 808], start=-1), col_id=440),
        "sparse_441_cart_cnt_30d": sparse(segment(query.cart_cnt_30d, [0, 1, 2, 3, 5, 8, 17, 37, 78, 93], start=-1), col_id=441),
        "sparse_442_order_cnt_30d": sparse(segment(query.order_cnt_30d, [0, 1, 2, 3, 4, 9, 17, 20, 32], start=-1), col_id=442),
        "sparse_443_uv_30d": sparse(segment(query.uv_30d, [1, 2, 3, 4, 7, 18, 41, 292], start=-1), col_id=443),
        "sparse_444_pv_30d": sparse(segment(query.pv_30d, [1, 2, 3, 4, 7, 10, 17, 32, 77, 171, 1163], start=-1), col_id=444),
        "sparse_445_imp_cnt_15d": sparse(segment(query.imp_cnt_15d, [4, 6, 14, 26, 42, 66, 103, 168, 303, 722, 1567, 9980], start=-1), col_id=445),
        "sparse_446_clk_cnt_15d": sparse(segment(query.clk_cnt_15d, [0, 1, 2, 4, 6, 12, 30, 67, 434], start=-1), col_id=446),
        "sparse_447_cart_cnt_15d": sparse(segment(query.cart_cnt_15d, [1, 2, 3, 4, 6, 12, 26, 193], start=-1), col_id=447),
        "sparse_448_order_cnt_15d": sparse(segment(query.order_cnt_15d, [0, 1, 2, 3, 4, 7, 9, 16, 20], start=-1), col_id=448),
        "sparse_449_uv_15d": sparse(segment(query.uv_15d, [1, 2, 4, 10, 22, 155], start=-1), col_id=449),
        "sparse_450_pv_15d": sparse(segment(query.pv_15d, [1, 2, 3, 4, 7, 11, 19, 43, 94, 610], start=-1), col_id=450),
        "sparse_451_imp_cnt_7d": sparse(segment(query.imp_cnt_7d, [4, 6, 12, 20, 31, 48, 72, 110, 183, 388, 779, 4508], start=-1),col_id=451),
        "sparse_452_clk_cnt_7d": sparse(segment(query.clk_cnt_7d, [0, 1, 2, 4, 7, 16, 34, 197], start=-1), col_id=452),
        "sparse_453_cart_cnt_7d": sparse(segment(query.cart_cnt_7d, [0, 1, 2, 3, 4, 8, 16, 20], start=-1), col_id=453),
        "sparse_454_order_cnt_7d": sparse(segment(query.order_cnt_7d, [0, 1, 2, 3, 4, 5, 11, 18], start=-1), col_id=454),
        "sparse_455_uv_7d": sparse(segment(query.uv_7d, [1, 2, 5, 10, 71], start=-1), col_id=455),
        "sparse_456_pv_7d": sparse(segment(query.pv_7d, [1, 2, 3, 5, 7, 11, 23, 46, 275], start=-1), col_id=456),
        "sparse_457_imp_cnt_3d": sparse(segment(query.imp_cnt_3d, [4, 6, 10, 17, 26, 40, 58, 86, 135, 256, 455, 2052], start=-1),col_id=457),
        "sparse_458_clk_cnt_3d": sparse(segment(query.clk_cnt_3d, [0, 1, 2, 3, 5, 11, 20, 91], start=-1), col_id=458),
        "sparse_459_cart_cnt_3d": sparse(segment(query.cart_cnt_3d, [0, 1, 2, 3, 5, 10, 63], start=-1), col_id=459),
        "sparse_460_order_cnt_3d": sparse(segment(query.order_cnt_3d, [0, 1, 2, 3, 7, 41], start=-1), col_id=460),
        "sparse_461_uv_3d": sparse(segment(query.uv_3d, [1, 2, 5, 32], start=-1), col_id=461),
        "sparse_462_pv_3d": sparse(segment(query.pv_3d, [1, 1, 2, 3, 4, 5, 8, 15, 27, 125], start=-1), col_id=462),
        "sparse_463_imp_cnt": sparse(segment(query.imp_cnt, [4, 6, 8, 13, 20, 30, 44, 64, 98, 175, 284, 856], start=-1),col_id=463),
        "sparse_464_clk_cnt": sparse(segment(query.clk_cnt, [0, 1, 2, 4, 8, 13, 39], start=-1), col_id=464),
        "sparse_465_cart_cnt": sparse(segment(query.cart_cnt, [0, 1, 2, 3, 4, 6, 26], start=-1), col_id=465),
        "sparse_466_order_cnt": sparse(segment(query.order_cnt, [0, 1, 2, 3, 4, 5, 18], start=-1), col_id=466),
        "sparse_467_item_cnt_7d": sparse(segment(query.item_cnt_7d, [4, 6, 10, 18, 29, 44, 64, 96, 153, 289, 500, 1589], start=-1),col_id=467),
        "sparse_468_spu_cnt_7d": sparse(segment(query.spu_cnt_7d, [4, 6, 10, 16, 24, 36, 53, 78, 123, 232, 402, 1270], start=-1),col_id=468),
        "sparse_469_brandsn_counts": sparse(segment(query.brandsn_counts, [1, 3, 6, 9, 13, 18, 25, 38, 54, 104], start=-1),col_id=469),
        "sparse_470_sales_amount": sparse(segment(query.sales_amount,[0, 148, 3003, 7830, 14784, 24876, 39852, 63910, 106708, 200186, 503808, 1205711],start=-1), col_id=470),
        "sparse_471_filter_item_cnt": sparse(segment(query.filter_item_cnt, [5, 7, 12, 19, 29, 42, 61, 92, 160, 251, 618], start=-1),col_id=471),
        "sparse_472_filter_spu_cnt": sparse(segment(query.filter_spu_cnt, [5, 7, 11, 17, 24, 35, 50, 76, 131, 207, 510], start=-1),col_id=472),
        "sparse_473_sex_flag": sparse(query.sex_flag, col_id=473),
        "sparse_seq_474_season_flag": sparse_seq(query.season_flag, col_id=624, fixed_length=474),
        "sparse_482_query_seg_num": sparse(query.query_seg_num, col_id=482),
        "sparse_483_query_length": sparse(query.query_length, col_id=483),
        # dense -- 新增 by phoenion01.qiu 2023.08.29 用于排序公式打分
        "dense_spu_cnt": dense_spu_cnt,  # 具体截断和加权方式在模型里实现
    }
    fe.save_by_dict(features)
