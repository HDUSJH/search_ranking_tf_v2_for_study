from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryPrice import QueryPriceSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.query_process_info import QueryProcessInfoSchema
from schema.QueryAvgPrice import QueryAvgPriceSchema


def create_query_price_feature(query_price: QueryPriceSchema,feedback:QueryFeedbackSchema,qp: QueryProcessInfoSchema, query_avg_price: QueryAvgPriceSchema,fe: FeatureExtract):
    # 公共
    qf_cat2_14_bucket = [32.974926, 45.199923, 56.505969, 68.245384, 88.595839, 113.761649, 133.157380, 181.129581,
                         346.000000]
    qf_cat2_30_bucket = [33.772348, 46.869278, 56.597208, 67.936551, 86.147771, 113.005021, 133.451224, 179.722047,
                         342.714286]
    qf_cat2_90_bucket = [33.350290, 46.129718, 54.995696, 66.803919, 84.634096, 111.295808, 139.667938, 183.226976,
                         326.159167]
    qf_cat3_14_bucket = [25.858000, 34.696910, 44.123177, 55.798857, 72.855875, 97.496875, 138.196589, 190.549679,
                         345.523077]
    qf_cat3_30_bucket = [26.666564, 35.352716, 44.603510, 55.554436, 72.743024, 97.600000, 136.264880, 190.604975,
                         351.688691]
    qf_cat3_90_bucket = [26.546177, 34.770909, 43.657531, 55.453052, 72.728066, 98.226347, 136.744337, 189.000000,
                         352.238679]
    qf_brand_14_bucket = [27.947914, 40.149167, 54.229245, 69.464724, 89.430000, 117.205405, 154.196828, 220.654536,
                          384.234043]
    qf_brand_30_bucket = [27.883876, 39.785297, 53.745660, 68.985538, 88.970734, 116.509615, 155.670565, 223.422449,
                          396.920000]
    qf_brand_90_bucket = [27.297686, 38.373125, 51.511611, 66.829481, 86.515128, 112.866667, 150.544994, 220.355000,
                          399.139811]
    # query
    query_cat1_price_14_bucket = [51.074670, 64.115522, 68.630389, 72.332376, 82.204261, 118.926232, 137.449418,
                                  174.881056,
                                  198.724034]
    query_cat2_price_14_bucket = [38.535043, 53.416684, 62.887718, 71.743525, 88.104589, 121.681033, 151.886965,
                                  190.271378,
                                  254.834196]
    query_cat3_price_14_bucket = [31.250651, 40.930628, 51.672959, 65.770321, 84.695917, 110.454324, 139.818570,
                                  183.931483,
                                  293.672478]
    query_cat1_price_30_bucket = [45.150000, 57.643858, 68.088397, 68.917446, 83.289943, 113.369006, 132.771361,
                                  169.339380,
                                  255.122937]
    query_cat2_price_30_bucket = [40.196199, 50.679241, 60.945283, 71.229754, 87.435173, 115.335990, 154.431311,
                                  190.890087,
                                  264.000000]
    query_cat3_price_30_bucket = [31.313367, 41.038876, 51.965887, 65.936231, 83.924345, 109.226344, 137.442983,
                                  183.951828,
                                  294.730928]
    query_cat1_price_90_bucket = [47.127897, 62.896665, 66.793751, 71.766667, 84.894974, 110.001032, 134.768221,
                                  175.047652,
                                  223.981031]
    query_cat2_price_90_bucket = [40.188519, 53.344756, 60.586649, 70.392031, 89.390455, 121.134660, 147.644765,
                                  192.396013,
                                  268.904355]
    query_cat3_price_90_bucket = [31.694557, 41.274953, 52.328512, 66.015841, 84.250000, 108.759168, 139.706282,
                                  185.333195,
                                  293.906654]
    query_brand_price_14_bucket = [30.400000, 45.675235, 60.451538, 78.989005, 103.319753, 134.883117, 184.380000,
                                   269.283019, 459.000000]
    query_brand_price_30_bucket = [30.815000, 45.000000, 59.833333, 77.811347, 102.444444, 132.557251, 182.000000,
                                   269.400000, 459.821429]
    query_brand_price_90_bucket = [29.520000, 43.500000, 57.930311, 75.000000, 98.087849, 129.000000, 179.000000,
                                   262.528571, 451.525000]
    query_prop_price_14_bucket = [21.700000, 32.716250, 42.825000, 56.000000, 72.617500, 94.600000, 126.454054,
                                  175.000000,
                                  289.500000]
    query_prop_price_30_bucket = [21.900000, 32.900000, 42.991059, 56.134103, 73.000000, 95.000000, 127.492105,
                                  175.888889,
                                  290.218405]
    query_prop_price_90_bucket = [21.633333, 32.866667, 43.100000, 56.928571, 74.000000, 96.000000, 128.000000,
                                  175.714286,
                                  288.333333]
    query_seg_price_14_bucket = [24.092222, 35.250000, 47.925488, 63.138556, 82.666667, 107.500000, 141.728276,
                                 198.194805,
                                 328.000000]
    query_seg_price_30_bucket = [25.100000, 36.791271, 49.850000, 66.083735, 86.260870, 111.577201, 147.250000,
                                 205.200000,
                                 339.000000]
    query_seg_price_90_bucket = [26.813841, 39.000000, 54.333333, 71.550000, 93.000000, 120.610000, 158.000000,
                                 219.000000,
                                 353.364865]
    query_main_price_14_bucket = [19.000000, 26.837500, 33.625000, 41.200000, 53.318519, 71.110000, 12729.000000,
                                  142.841250, 246.130909]
    query_main_price_30_bucket = [19.000000, 26.900000, 34.061149, 41.635714, 53.600000, 71.285714, 97.800000,
                                  140.846154,
                                  246.000000]
    query_main_price_90_bucket = [18.800000, 26.700000, 33.465714, 41.437143, 53.100000, 69.875000, 96.479008,
                                  139.755128,
                                  242.807143]
    query_ext_price_14_bucket = [24.764167, 33.898685, 40.357857, 49.743621, 62.123656, 84.666667, 118.600000,
                                 160.132165,
                                 11169.000000]
    query_ext_price_30_bucket = [24.525000, 33.794964, 40.250000, 49.900000, 62.000000, 83.919111, 117.261988,
                                 159.110000,
                                 213.545472]
    query_ext_price_90_bucket = [23.757050, 32.907586, 39.476667, 48.991054, 60.616062, 81.765714, 114.372051,
                                 155.000000,
                                 216.566308]
    query_nerw_price_14_bucket = [24.620000, 35.800000, 48.215000, 63.500000, 83.000000, 108.000000, 142.736364,
                                  199.071429,
                                  333.139665]
    query_nerw_price_30_bucket = [25.633333, 37.000000, 50.000000, 66.206250, 86.028571, 111.566667, 147.666667,
                                  205.500000,
                                  341.666667]
    query_nerw_price_90_bucket = [26.900000, 39.000000, 53.855242, 70.404500, 91.071429, 118.866667, 155.000000,
                                  215.100000,
                                  351.000000]
    query_nerm_price_14_bucket = [18.888750, 26.476624, 33.382075, 40.721154, 53.000000, 70.480000, 97.450000,
                                  144.687143,
                                  251.426000]
    query_nerm_price_30_bucket = [18.910000, 26.712500, 33.810000, 41.134000, 53.000000, 70.813333, 98.000000,
                                  142.364587,
                                  250.666667]
    query_nerm_price_90_bucket = [18.690200, 26.337256, 33.213002, 41.087500, 52.959637, 69.842315, 96.898889,
                                  140.931250,
                                  249.000000]
    query_nerp_price_14_bucket = [21.660000, 32.605000, 42.750000, 56.000000, 72.735000, 94.884737, 126.500000,
                                  175.666667,
                                  292.000000]
    query_nerp_price_30_bucket = [21.855000, 32.840000, 42.900000, 56.080000, 73.000000, 95.309028, 127.935000,
                                  176.333333,
                                  292.000000]
    query_nerp_price_90_bucket = [21.660000, 32.889062, 43.100000, 57.000000, 74.000000, 96.000000, 128.000000,
                                  176.510000,
                                  289.218327]
    def get_ratio_and_norm(input):
        tmp = input/query_avg_price.query_avg_price_30
        res = truncate(tmp,0.1,3)
        return res

    qf_cat3_uint32 = feedback.v3_max_score_cat3_id
    qf_cat2_uint32 = feedback.v6_max_score_cat2_id
    qf_brand_uint32 = feedback.v3_max_score_brandsn
    qp_seg_string_list = qp.query_seg_lst
    qp_main_string_list = qp.query_proc_intent.main_prod
    qp_ext_string_list = qp.query_proc_intent.ext_prod_lst
    qp_prop_string_list = qp.query_proc_intent.prop_lst
    qp_brandsn_uint64_list = qp.query_proc_intent.brandsn
    qp_nerw_string_list = qp.query_process_result.words
    qp_nerm_string_list = qp.query_process_result.ner_main_product_words
    qp_nerp_string_list = qp.query_process_result.ner_property_words
    qp_cat1_uint32 = qp.query_proc_intent.cate1
    qp_cat2_uint32 = qp.query_proc_intent.cate2
    qp_cat3_uint32_list = qp.query_proc_intent.cate3[:50]
    # 编号数字看pb定义
    float_2 = query_price.query_cat1_price_14.get(qp_cat1_uint32)
    float_3 = query_price.query_cat2_price_14.get(qp_cat2_uint32)
    float_5 = query_price.query_cat1_price_30.get(qp_cat1_uint32)
    float_6 = query_price.query_cat2_price_30.get(qp_cat2_uint32)
    float_8 = query_price.query_cat1_price_90.get(qp_cat1_uint32)
    float_9 = query_price.query_cat2_price_90.get(qp_cat2_uint32)
    tmp_list_4, tmp_list_7, tmp_list_10 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_4_, tmp_list_7_, tmp_list_10_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_4__, tmp_list_7__, tmp_list_10__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_4 = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_4.append(query_price.query_cat3_price_14.get(qp_cat3_uint32_list[i])))
    list_4_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_4_.append(segment(query_price.query_cat3_price_14.get(qp_cat3_uint32_list[i]),query_cat3_price_14_bucket,start=-1)))
    list_4__ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_4__.append(get_ratio_and_norm(query_price.query_cat3_price_14.get(qp_cat3_uint32_list[i]))))
    list_4__ = list_4__.padding(0.0)
    list_7 = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_7.append(query_price.query_cat3_price_30.get(qp_cat3_uint32_list[i])))
    list_7_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_7_.append(segment(query_price.query_cat3_price_30.get(qp_cat3_uint32_list[i]),query_cat3_price_30_bucket,start=-1)))
    list_7__ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_7__.append(get_ratio_and_norm(query_price.query_cat3_price_30.get(qp_cat3_uint32_list[i]))))
    list_7__ = list_7__.padding(0.0)
    list_10 = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_10.append(query_price.query_cat3_price_90.get(qp_cat3_uint32_list[i])))
    list_10_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_10_.append(segment(query_price.query_cat3_price_90.get(qp_cat3_uint32_list[i]),query_cat3_price_90_bucket,start=-1)))
    list_10__ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_10__.append(get_ratio_and_norm(query_price.query_cat3_price_90.get(qp_cat3_uint32_list[i]))))
    list_10__ = list_10__.padding(0.0)
    tmp_list_11, tmp_list_12, tmp_list_13 = F32List.variable(size=50) , F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_11_, tmp_list_12_, tmp_list_13_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_11__, tmp_list_12__, tmp_list_13__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_11 = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_11.append(query_price.query_brand_price_14.get(qp_brandsn_uint64_list[i])))
    list_11_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_11_.append(segment(query_price.query_brand_price_14.get(qp_brandsn_uint64_list[i]),query_brand_price_14_bucket,start=-1)))
    list_11__ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_11__.append(get_ratio_and_norm(query_price.query_brand_price_14.get(qp_brandsn_uint64_list[i]))))
    list_12 = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_12.append(query_price.query_brand_price_30.get(qp_brandsn_uint64_list[i])))
    list_12_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_12_.append(segment(query_price.query_brand_price_30.get(qp_brandsn_uint64_list[i]),query_brand_price_30_bucket,start=-1)))
    list_12__ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_12__.append(get_ratio_and_norm(query_price.query_brand_price_30.get(qp_brandsn_uint64_list[i]))))
    list_13 = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_13.append(query_price.query_brand_price_90.get(qp_brandsn_uint64_list[i])))
    list_13_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_13_.append(segment(query_price.query_brand_price_90.get(qp_brandsn_uint64_list[i]),query_brand_price_90_bucket,start=-1)))
    list_13__ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_13__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_brandsn_uint64_list[i]))))
    tmp_list_14, tmp_list_15, tmp_list_16 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_14_, tmp_list_15_, tmp_list_16_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_14__, tmp_list_15__, tmp_list_16__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_14 = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_14.append(query_price.query_prop_price_14.get(qp_prop_string_list[i])))
    list_14_ = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_14_.append(segment(query_price.query_prop_price_14.get(qp_prop_string_list[i]),query_prop_price_14_bucket, start=-1)))
    list_14__ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_14__.append(get_ratio_and_norm(query_price.query_prop_price_14.get(qp_prop_string_list[i]))))
    list_15 = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_15.append(query_price.query_prop_price_30.get(qp_prop_string_list[i])))
    list_15_ = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_15_.append(segment(query_price.query_prop_price_30.get(qp_prop_string_list[i]),query_prop_price_30_bucket, start=-1)))
    list_15__ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_15__.append(get_ratio_and_norm(query_price.query_prop_price_30.get(qp_prop_string_list[i]))))
    list_16 = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_16.append(query_price.query_prop_price_90.get(qp_prop_string_list[i])))
    list_16_ = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_16_.append(segment(query_price.query_prop_price_90.get(qp_prop_string_list[i]),query_prop_price_90_bucket, start=-1)))
    list_16__ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_16__.append(get_ratio_and_norm(query_price.query_prop_price_90.get(qp_prop_string_list[i]))))
    tmp_list_17, tmp_list_18, tmp_list_19 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_17_, tmp_list_18_, tmp_list_19_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_17__, tmp_list_18__, tmp_list_19__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_17 = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_17.append(query_price.query_seg_price_14.get(qp_seg_string_list[i])))
    list_17_ = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_17_.append(segment(query_price.query_seg_price_14.get(qp_seg_string_list[i]), query_seg_price_14_bucket,start=-1)))
    list_17__ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_17__.append(get_ratio_and_norm(query_price.query_seg_price_14.get(qp_seg_string_list[i]))))
    list_18 = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_18.append(query_price.query_seg_price_30.get(qp_seg_string_list[i])))
    list_18_ = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_18_.append(segment(query_price.query_seg_price_30.get(qp_seg_string_list[i]), query_seg_price_30_bucket,start=-1)))
    list_18__ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_18__.append(get_ratio_and_norm(query_price.query_seg_price_30.get(qp_seg_string_list[i]))))
    list_19 = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_19.append(query_price.query_seg_price_90.get(qp_seg_string_list[i])))
    list_19_ = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_19_.append(segment(query_price.query_seg_price_90.get(qp_seg_string_list[i]), query_seg_price_90_bucket,start=-1)))
    list_19__ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_19__.append(get_ratio_and_norm(query_price.query_seg_price_90.get(qp_seg_string_list[i]))))
    tmp_list_20, tmp_list_21, tmp_list_22 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_20_, tmp_list_21_, tmp_list_22_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_20__, tmp_list_21__, tmp_list_22__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_20 = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_20.append(query_price.query_main_price_14.get(qp_main_string_list[i])))
    list_20_ = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_20_.append(segment(query_price.query_main_price_14.get(qp_main_string_list[i]), query_main_price_14_bucket,start=-1)))
    list_20__ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_20__.append(get_ratio_and_norm(query_price.query_main_price_14.get(qp_main_string_list[i]))))
    list_21 = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_21.append(query_price.query_main_price_30.get(qp_main_string_list[i])))
    list_21_ = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_21_.append(segment(query_price.query_main_price_30.get(qp_main_string_list[i]), query_main_price_30_bucket,start=-1)))
    list_21__ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_21__.append(get_ratio_and_norm(query_price.query_main_price_30.get(qp_main_string_list[i]))))
    list_22 = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_22.append(query_price.query_main_price_90.get(qp_main_string_list[i])))
    list_22_ = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_22_.append(segment(query_price.query_main_price_90.get(qp_main_string_list[i]), query_main_price_90_bucket,start=-1)))
    list_22__ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_22__.append(get_ratio_and_norm(query_price.query_main_price_90.get(qp_main_string_list[i]))))
    tmp_list_23, tmp_list_24, tmp_list_25 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_23_, tmp_list_24_, tmp_list_25_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_23__, tmp_list_24__, tmp_list_25__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_23 = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_23.append(query_price.query_ext_price_14.get(qp_ext_string_list[i])))
    list_23_ = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_23_.append(segment(query_price.query_ext_price_14.get(qp_ext_string_list[i]), query_ext_price_14_bucket,start=-1)))
    list_23__ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_23__.append(get_ratio_and_norm(query_price.query_ext_price_14.get(qp_ext_string_list[i]))))
    list_24 = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_24.append(query_price.query_ext_price_30.get(qp_ext_string_list[i])))
    list_24_ = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_24_.append(segment(query_price.query_ext_price_30.get(qp_ext_string_list[i]), query_ext_price_30_bucket,start=-1)))
    list_24__ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_24__.append(get_ratio_and_norm(query_price.query_ext_price_30.get(qp_ext_string_list[i]))))
    list_25 = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_25.append(query_price.query_ext_price_90.get(qp_ext_string_list[i])))
    list_25_ = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_25_.append(segment(query_price.query_ext_price_90.get(qp_ext_string_list[i]), query_ext_price_90_bucket,start=-1)))
    list_25__ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_25__.append(get_ratio_and_norm(query_price.query_ext_price_90.get(qp_ext_string_list[i]))))
    tmp_list_26, tmp_list_27, tmp_list_28 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_26_, tmp_list_27_, tmp_list_28_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_26__, tmp_list_27__, tmp_list_28__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_26 = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_26.append(query_price.query_nerw_price_14.get(qp_nerw_string_list[i])))
    list_26_ = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_26_.append(segment(query_price.query_nerw_price_14.get(qp_nerw_string_list[i]), query_nerw_price_14_bucket,start=-1)))
    list_26__ = loop(qp_nerw_string_list,lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_26__.append(get_ratio_and_norm(query_price.query_nerw_price_14.get(qp_nerw_string_list[i]))))
    list_27 = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_27.append(query_price.query_nerw_price_30.get(qp_nerw_string_list[i])))
    list_27_ = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_27_.append(segment(query_price.query_nerw_price_30.get(qp_nerw_string_list[i]), query_nerw_price_30_bucket,start=-1)))
    list_27__ = loop(qp_nerw_string_list,lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_27__.append(get_ratio_and_norm(query_price.query_nerw_price_30.get(qp_nerw_string_list[i]))))
    list_28 = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_28.append(query_price.query_nerw_price_90.get(qp_nerw_string_list[i])))
    list_28_ = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_28_.append(segment(query_price.query_nerw_price_90.get(qp_nerw_string_list[i]), query_nerw_price_90_bucket,start=-1)))
    list_28__ = loop(qp_nerw_string_list,lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_28__.append(get_ratio_and_norm(query_price.query_nerw_price_90.get(qp_nerw_string_list[i]))))
    tmp_list_29, tmp_list_30, tmp_list_31 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_29_, tmp_list_30_, tmp_list_31_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_29__, tmp_list_30__, tmp_list_31__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_29 = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_29.append(query_price.query_nerm_price_14.get(qp_nerm_string_list[i])))
    list_29_ = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_29_.append(segment(query_price.query_nerm_price_14.get(qp_nerm_string_list[i]), query_nerm_price_14_bucket,start=-1)))
    list_29__ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_29__.append(get_ratio_and_norm(query_price.query_nerm_price_14.get(qp_nerm_string_list[i]))))
    list_30 = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_30.append(query_price.query_nerm_price_30.get(qp_nerm_string_list[i])))
    list_30_ = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_30_.append(segment(query_price.query_nerm_price_30.get(qp_nerm_string_list[i]), query_nerm_price_30_bucket,start=-1)))
    list_30__ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_30__.append(get_ratio_and_norm(query_price.query_nerm_price_30.get(qp_nerm_string_list[i]))))
    list_31 = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_31.append(query_price.query_nerm_price_90.get(qp_nerm_string_list[i])))
    list_31_ = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_31_.append(segment(query_price.query_nerm_price_90.get(qp_nerm_string_list[i]), query_nerm_price_90_bucket,start=-1)))
    list_31__ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_31__.append(get_ratio_and_norm(query_price.query_nerm_price_90.get(qp_nerm_string_list[i]))))
    tmp_list_32, tmp_list_33, tmp_list_34 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    tmp_list_32_, tmp_list_33_, tmp_list_34_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    tmp_list_32__, tmp_list_33__, tmp_list_34__ = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50)
    list_32 = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_32.append(query_price.query_nerp_price_14.get(qp_nerp_string_list[i])))
    list_32_ = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_32_.append(segment(query_price.query_nerp_price_14.get(qp_nerp_string_list[i]), query_nerp_price_14_bucket,start=-1)))
    list_32__ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_32__.append(get_ratio_and_norm(query_price.query_nerp_price_14.get(qp_nerp_string_list[i]))))
    list_33 = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_33.append(query_price.query_nerp_price_30.get(qp_nerp_string_list[i])))
    list_33_ = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_33_.append(segment(query_price.query_nerp_price_30.get(qp_nerp_string_list[i]), query_nerp_price_30_bucket,start=-1)))
    list_33__ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_33__.append(get_ratio_and_norm(query_price.query_nerp_price_30.get(qp_nerp_string_list[i]))))
    list_34 = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_34.append(query_price.query_nerp_price_90.get(qp_nerp_string_list[i])))
    list_34_ = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_34_.append(segment(query_price.query_nerp_price_90.get(qp_nerp_string_list[i]), query_nerp_price_90_bucket,start=-1)))
    list_34__ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_34__.append(get_ratio_and_norm(query_price.query_nerp_price_90.get(qp_nerp_string_list[i]))))
    float_35 = query_price.query_max_cat2_price_14.get(qf_cat2_uint32)
    float_36 = query_price.query_max_cat2_price_30.get(qf_cat2_uint32)
    float_37 = query_price.query_max_cat2_price_90.get(qf_cat2_uint32)
    float_38 = query_price.query_max_cat3_price_14.get(qf_cat3_uint32)
    float_39 = query_price.query_max_cat3_price_30.get(qf_cat3_uint32)
    float_40 = query_price.query_max_cat3_price_90.get(qf_cat3_uint32)
    float_41 = query_price.query_v3_brand_price_14.get(qf_brand_uint32)
    float_42 = query_price.query_v3_brand_price_30.get(qf_brand_uint32)
    float_43 = query_price.query_v3_brand_price_90.get(qf_brand_uint32)
    #
    list_11__ = list_11__.padding(0.0)
    list_12__ = list_12__.padding(0.0)
    list_13__ = list_13__.padding(0.0)
    list_14__ = list_14__.padding(0.0)
    list_15__ = list_15__.padding(0.0)
    list_16__ = list_16__.padding(0.0)
    list_17__ = list_17__.padding(0.0)
    list_18__ = list_18__.padding(0.0)
    list_19__ = list_19__.padding(0.0)
    list_20__ = list_20__.padding(0.0)
    list_21__ = list_21__.padding(0.0)
    list_22__ = list_22__.padding(0.0)
    list_23__ = list_23__.padding(0.0)
    list_24__ = list_24__.padding(0.0)
    list_25__ = list_25__.padding(0.0)
    list_26__ = list_26__.padding(0.0)
    list_27__ = list_27__.padding(0.0)
    list_28__ = list_28__.padding(0.0)
    list_29__ = list_29__.padding(0.0)
    list_30__ = list_30__.padding(0.0)
    list_31__ = list_31__.padding(0.0)
    list_32__ = list_32__.padding(0.0)
    list_33__ = list_33__.padding(0.0)
    list_34__ = list_34__.padding(0.0)
    #
    fe.save_by_dict(
        {
            "qprice_10187_sparse_query_cat1_price_14": sparse(segment(float_2,query_cat1_price_14_bucket,start=-1), col_id=401,),
            "qprice_10187_dense_2": get_ratio_and_norm(float_2),
            "qprice_10187_sparse_query_cat2_price_14": sparse(segment(float_3,query_cat2_price_14_bucket,start=-1), col_id=402,),
            "qprice_10187_dense_3": get_ratio_and_norm(float_3),
            "qprice_10187_sparse_seq_query_cat3_price_14": sparse_seq(list_4[:50],col_id=403, fixed_length=50),
            "qprice_10187_sparse_seq_query_cat3_price_14_": sparse_seq(list_4_[:50], col_id=404, fixed_length=50),
            "qprice_10187_dense_seq_4": list_4__,
            "qprice_10187_sparse_query_cat1_price_30": sparse(segment(float_5,query_cat1_price_30_bucket,start=-1), col_id=405, ),
            "qprice_10187_dense_5": get_ratio_and_norm(float_5),
            "qprice_10187_sparse_query_cat2_price_30": sparse(segment(float_6,query_cat2_price_30_bucket,start=-1), col_id=406, ),
            "qprice_10187_dense_6": get_ratio_and_norm(float_6),
            "qprice_10187_sparse_seq_query_cat3_price_30": sparse_seq(list_7[:50], col_id=407, fixed_length=50),
            "qprice_10187_sparse_seq_query_cat3_price_30_": sparse_seq(list_7_[:50], col_id=408, fixed_length=50),
            "qprice_10187_dense_seq_7": list_7__,
            "qprice_10187_sparse_query_cat1_price_90": sparse(segment(float_8,query_cat1_price_90_bucket,start=-1), col_id=409, ),
            "qprice_10187_dense_8": get_ratio_and_norm(float_8),
            "qprice_10187_sparse_query_cat2_price_90": sparse(segment(float_9,query_cat2_price_90_bucket,start=-1), col_id=410, ),
            "qprice_10187_dense_9": get_ratio_and_norm(float_9),
            "qprice_10187_sparse_seq_query_cat3_price_90": sparse_seq(list_10[:50], col_id=411, fixed_length=50),
            "qprice_10187_sparse_seq_query_cat3_price_90_": sparse_seq(list_10_[:50], col_id=413, fixed_length=50),
            "qprice_10187_dense_seq_10": list_10__,
            "qprice_10187_sparse_seq_query_brand_price_14": sparse_seq(list_11[:50], col_id=414, fixed_length=50),
            "qprice_10187_sparse_seq_query_brand_price_30": sparse_seq(list_12[:50], col_id=415, fixed_length=50),
            "qprice_10187_sparse_seq_query_brand_price_90": sparse_seq(list_13[:50], col_id=416, fixed_length=50),
            "qprice_10187_sparse_seq_query_prop_price_14": sparse_seq(list_14[:50], col_id=417, fixed_length=50),
            "qprice_10187_sparse_seq_query_prop_price_30": sparse_seq(list_15[:50], col_id=418, fixed_length=50),
            "qprice_10187_sparse_seq_query_prop_price_90": sparse_seq(list_16[:50], col_id=419, fixed_length=50),
            "qprice_10187_sparse_seq_query_seg_price_14": sparse_seq(list_17[:50], col_id=420, fixed_length=50),
            "qprice_10187_sparse_seq_query_seg_price_30": sparse_seq(list_18[:50], col_id=421, fixed_length=50),
            "qprice_10187_sparse_seq_query_seg_price_90": sparse_seq(list_19[:50], col_id=422, fixed_length=50),
            "qprice_10187_sparse_seq_query_main_price_14": sparse_seq(list_20[:50], col_id=423, fixed_length=50),
            "qprice_10187_sparse_seq_query_main_price_30": sparse_seq(list_21[:50], col_id=424, fixed_length=50),
            "qprice_10187_sparse_seq_query_main_price_90": sparse_seq(list_22[:50], col_id=425, fixed_length=50),
            "qprice_10187_sparse_seq_query_ext_price_14": sparse_seq(list_23[:50], col_id=426, fixed_length=50),
            "qprice_10187_sparse_seq_query_ext_price_30": sparse_seq(list_24[:50], col_id=427, fixed_length=50),
            "qprice_10187_sparse_seq_query_ext_price_90": sparse_seq(list_25[:50], col_id=428, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerw_price_14": sparse_seq(list_26[:50], col_id=429, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerw_price_30": sparse_seq(list_27[:50], col_id=430, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerw_price_90": sparse_seq(list_28[:50], col_id=431, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerm_price_14": sparse_seq(list_29[:50], col_id=432, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerm_price_30": sparse_seq(list_30[:50], col_id=433, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerm_price_90": sparse_seq(list_31[:50], col_id=434, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerp_price_14": sparse_seq(list_32[:50], col_id=435, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerp_price_30": sparse_seq(list_33[:50], col_id=436, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerp_price_90": sparse_seq(list_34[:50], col_id=437, fixed_length=50),
            "qprice_10187_sparse_seq_query_brand_price_14_": sparse_seq(list_11_[:50], col_id=438, fixed_length=50),
            "qprice_10187_sparse_seq_query_brand_price_30_": sparse_seq(list_12_[:50], col_id=439, fixed_length=50),
            "qprice_10187_sparse_seq_query_brand_price_90_": sparse_seq(list_13_[:50], col_id=440, fixed_length=50),
            "qprice_10187_sparse_seq_query_prop_price_14_": sparse_seq(list_14_[:50], col_id=441, fixed_length=50),
            "qprice_10187_sparse_seq_query_prop_price_30_": sparse_seq(list_15_[:50], col_id=442, fixed_length=50),
            "qprice_10187_sparse_seq_query_prop_price_90_": sparse_seq(list_16_[:50], col_id=443, fixed_length=50),
            "qprice_10187_sparse_seq_query_seg_price_14_": sparse_seq(list_17_[:50], col_id=444, fixed_length=50),
            "qprice_10187_sparse_seq_query_seg_price_30_": sparse_seq(list_18_[:50], col_id=445, fixed_length=50),
            "qprice_10187_sparse_seq_query_seg_price_90_": sparse_seq(list_19_[:50], col_id=446, fixed_length=50),
            "qprice_10187_sparse_seq_query_main_price_14_": sparse_seq(list_20_[:50], col_id=447, fixed_length=50),
            "qprice_10187_sparse_seq_query_main_price_30_": sparse_seq(list_21_[:50], col_id=448, fixed_length=50),
            "qprice_10187_sparse_seq_query_main_price_90_": sparse_seq(list_22_[:50], col_id=449, fixed_length=50),
            "qprice_10187_sparse_seq_query_ext_price_14_": sparse_seq(list_23_[:50], col_id=450, fixed_length=50),
            "qprice_10187_sparse_seq_query_ext_price_30_": sparse_seq(list_24_[:50], col_id=451, fixed_length=50),
            "qprice_10187_sparse_seq_query_ext_price_90_": sparse_seq(list_25_[:50], col_id=452, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerw_price_14_": sparse_seq(list_26_[:50], col_id=453, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerw_price_30_": sparse_seq(list_27_[:50], col_id=454, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerw_price_90_": sparse_seq(list_28_[:50], col_id=455, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerm_price_14_": sparse_seq(list_29_[:50], col_id=456, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerm_price_30_": sparse_seq(list_30_[:50], col_id=457, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerm_price_90_": sparse_seq(list_31_[:50], col_id=458, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerp_price_14_": sparse_seq(list_32_[:50], col_id=459, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerp_price_30_": sparse_seq(list_33_[:50], col_id=460, fixed_length=50),
            "qprice_10187_sparse_seq_query_nerp_price_90_": sparse_seq(list_34_[:50], col_id=461, fixed_length=50),
            "qprice_10187_dense_seq_11": list_11__,
            "qprice_10187_dense_seq_12": list_12__,
            "qprice_10187_dense_seq_13": list_13__,
            "qprice_10187_dense_seq_14": list_14__,
            "qprice_10187_dense_seq_15": list_15__,
            "qprice_10187_dense_seq_16": list_16__,
            "qprice_10187_dense_seq_17": list_17__,
            "qprice_10187_dense_seq_18": list_18__,
            "qprice_10187_dense_seq_19": list_19__,
            "qprice_10187_dense_seq_20": list_20__,
            "qprice_10187_dense_seq_21": list_21__,
            "qprice_10187_dense_seq_22": list_22__,
            "qprice_10187_dense_seq_23": list_23__,
            "qprice_10187_dense_seq_24": list_24__,
            "qprice_10187_dense_seq_25": list_25__,
            "qprice_10187_dense_seq_26": list_26__,
            "qprice_10187_dense_seq_27": list_27__,
            "qprice_10187_dense_seq_28": list_28__,
            "qprice_10187_dense_seq_29": list_29__,
            "qprice_10187_dense_seq_30": list_30__,
            "qprice_10187_dense_seq_31": list_31__,
            "qprice_10187_dense_seq_32": list_32__,
            "qprice_10187_dense_seq_33": list_33__,
            "qprice_10187_dense_seq_34": list_34__,
            "qprice_10187_sparse_qf_cat2_14": sparse(segment(float_35, qf_cat2_14_bucket, start=-1),col_id=462, ),
            "qprice_10187_dense_35": get_ratio_and_norm(float_35),
            "qprice_10187_sparse_qf_cat2_30": sparse(segment(float_36, qf_cat2_30_bucket, start=-1),col_id=463, ),
            "qprice_10187_dense_36": get_ratio_and_norm(float_36),
            "qprice_10187_sparse_qf_cat2_90": sparse(segment(float_37, qf_cat2_90_bucket, start=-1),col_id=464, ),
            "qprice_10187_dense_37": get_ratio_and_norm(float_37),
            "qprice_10187_sparse_qf_cat3_14": sparse(segment(float_38, qf_cat3_14_bucket, start=-1),col_id=465, ),
            "qprice_10187_dense_38": get_ratio_and_norm(float_38),
            "qprice_10187_sparse_qf_cat3_30": sparse(segment(float_39, qf_cat3_30_bucket, start=-1),col_id=466, ),
            "qprice_10187_dense_39": get_ratio_and_norm(float_39),
            "qprice_10187_sparse_qf_cat3_90": sparse(segment(float_40, qf_cat3_90_bucket, start=-1),col_id=467, ),
            "qprice_10187_dense_40": get_ratio_and_norm(float_40),
            "qprice_10187_sparse_qf_brand_14": sparse(segment(float_41, qf_brand_14_bucket, start=-1),col_id=468, ),
            "qprice_10187_dense_41": get_ratio_and_norm(float_41),
            "qprice_10187_sparse_qf_brand_30": sparse(segment(float_42, qf_brand_30_bucket, start=-1),col_id=469, ),
            "qprice_10187_dense_42": get_ratio_and_norm(float_42),
            "qprice_10187_sparse_qf_brand_90": sparse(segment(float_43, qf_brand_90_bucket, start=-1),col_id=470, ),
            "qprice_10187_dense_43": get_ratio_and_norm(float_43),
            "qprice_10187_dense_query_avg_price_30":query_avg_price.query_avg_price_30,

        }
    )
