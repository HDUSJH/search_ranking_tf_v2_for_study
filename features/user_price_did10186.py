from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.UserPrice import UserPriceSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.query_process_info import QueryProcessInfoSchema
from schema.QueryAvgPrice import QueryAvgPriceSchema


def create_user_price_feature(user_price: UserPriceSchema,feedback:QueryFeedbackSchema,qp: QueryProcessInfoSchema,query_avg_price: QueryAvgPriceSchema,fe: FeatureExtract):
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
    # user
    price_14_bucket = [27.00, 35.30, 44.10, 55.71, 68.00, 86.00, 109.00, 147.00, 219.00]
    price_30_bucket = [27.51, 36.00, 45.00, 56.00, 68.50, 86.00, 109.00, 146.00, 217.00]
    price_90_bucket = [29.00, 37.00, 46.10, 58.00, 69.90, 88.00, 112.00, 148.00, 216.00]
    cat1_price_14_bucket = [51.074670, 64.115522, 68.630389, 72.332376, 82.204261, 118.926232, 137.449418, 174.881056,
                            198.724034]
    cat2_price_14_bucket = [38.535043, 53.416684, 62.887718, 71.743525, 88.104589, 121.681033, 151.886965, 190.271378,
                            254.834196]
    cat3_price_14_bucket = [31.250651, 40.930628, 51.672959, 65.770321, 84.695917, 110.454324, 139.818570, 183.931483,
                            293.672478]
    cat1_price_30_bucket = [45.150000, 57.643858, 68.088397, 68.917446, 83.289943, 113.369006, 132.771361, 169.339380,
                            255.122937]
    cat2_price_30_bucket = [40.196199, 50.679241, 60.945283, 71.229754, 87.435173, 115.335990, 154.431311, 190.890087,
                            264.000000]
    cat3_price_30_bucket = [31.313367, 41.038876, 51.965887, 65.936231, 83.924345, 109.226344, 137.442983, 183.951828,
                            294.730928]
    cat1_price_90_bucket = [47.127897, 62.896665, 66.793751, 71.766667, 84.894974, 110.001032, 134.768221, 175.047652,
                            223.981031]
    cat2_price_90_bucket = [40.188519, 53.344756, 60.586649, 70.392031, 89.390455, 121.134660, 147.644765, 192.396013,
                            268.904355]
    cat3_price_90_bucket = [31.694557, 41.274953, 52.328512, 66.015841, 84.250000, 108.759168, 139.706282, 185.333195,
                            293.906654]
    brand_price_14_bucket = [30.400000, 45.675235, 60.451538, 78.989005, 103.319753, 134.883117, 184.380000, 269.283019,
                             459.000000]
    brand_price_30_bucket = [30.815000, 45.000000, 59.833333, 77.811347, 102.444444, 132.557251, 182.000000, 269.400000,
                             459.821429]
    brand_price_90_bucket = [29.520000, 43.500000, 57.930311, 75.000000, 98.087849, 129.000000, 179.000000, 262.528571,
                             451.525000]
    prop_price_14_bucket = [21.700000, 32.716250, 42.825000, 56.000000, 72.617500, 94.600000, 126.454054, 175.000000,
                            289.500000]
    prop_price_30_bucket = [21.900000, 32.900000, 42.991059, 56.134103, 73.000000, 95.000000, 127.492105, 175.888889,
                            290.218405]
    prop_price_90_bucket = [21.633333, 32.866667, 43.100000, 56.928571, 74.000000, 96.000000, 128.000000, 175.714286,
                            288.333333]
    seg_price_14_bucket = [24.092222, 35.250000, 47.925488, 63.138556, 82.666667, 107.500000, 141.728276, 198.194805,
                           328.000000]
    seg_price_30_bucket = [25.100000, 36.791271, 49.850000, 66.083735, 86.260870, 111.577201, 147.250000, 205.200000,
                           339.000000]
    seg_price_90_bucket = [26.813841, 39.000000, 54.333333, 71.550000, 93.000000, 120.610000, 158.000000, 219.000000,
                           353.364865]
    main_price_14_bucket = [19.000000, 26.837500, 33.625000, 41.200000, 53.318519, 71.110000, 12729.000000, 142.841250,
                            246.130909]
    main_price_30_bucket = [19.000000, 26.900000, 34.061149, 41.635714, 53.600000, 71.285714, 97.800000, 140.846154,
                            246.000000]
    main_price_90_bucket = [18.800000, 26.700000, 33.465714, 41.437143, 53.100000, 69.875000, 96.479008, 139.755128,
                            242.807143]
    ext_price_14_bucket = [24.764167, 33.898685, 40.357857, 49.743621, 62.123656, 84.666667, 118.600000, 160.132165,
                           11169.000000]
    ext_price_30_bucket = [24.525000, 33.794964, 40.250000, 49.900000, 62.000000, 83.919111, 117.261988, 159.110000,
                           213.545472]
    ext_price_90_bucket = [23.757050, 32.907586, 39.476667, 48.991054, 60.616062, 81.765714, 114.372051, 155.000000,
                           216.566308]
    nerw_price_14_bucket = [24.620000, 35.800000, 48.215000, 63.500000, 83.000000, 108.000000, 142.736364, 199.071429,
                            333.139665]
    nerw_price_30_bucket = [25.633333, 37.000000, 50.000000, 66.206250, 86.028571, 111.566667, 147.666667, 205.500000,
                            341.666667]
    nerw_price_90_bucket = [26.900000, 39.000000, 53.855242, 70.404500, 91.071429, 118.866667, 155.000000, 215.100000,
                            351.000000]
    nerm_price_14_bucket = [18.888750, 26.476624, 33.382075, 40.721154, 53.000000, 70.480000, 97.450000, 144.687143,
                            251.426000]
    nerm_price_30_bucket = [18.910000, 26.712500, 33.810000, 41.134000, 53.000000, 70.813333, 98.000000, 142.364587,
                            250.666667]
    nerm_price_90_bucket = [18.690200, 26.337256, 33.213002, 41.087500, 52.959637, 69.842315, 96.898889, 140.931250,
                            249.000000]
    nerp_price_14_bucket = [21.660000, 32.605000, 42.750000, 56.000000, 72.735000, 94.884737, 126.500000, 175.666667,
                            292.000000]
    nerp_price_30_bucket = [21.855000, 32.840000, 42.900000, 56.080000, 73.000000, 95.309028, 127.935000, 176.333333,
                            292.000000]
    nerp_price_90_bucket = [21.660000, 32.889062, 43.100000, 57.000000, 74.000000, 96.000000, 128.000000, 176.510000,
                            289.218327]
    def get_ratio_and_norm(input):
        if input < 0.1:
            return 0.0
        else:
            tmp = input/query_avg_price.query_avg_price_30
            res = truncate(tmp,0.1,3)
            return res
    def get_ratio_and_norm_user(input):
        if input < 0.01:
            return 0.0
        else:
            tmp = input/109.77
            res = truncate(tmp,0.09,6)
            return res

    alist1,alist2,alist3,alist4,alist5,alist6,alist7,alist8,alist9 = F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    alist1_=alist1.extend(user_price.price_list_14)
    alist2_=alist2.extend(user_price.price_list_30)
    alist3_=alist3.extend(user_price.price_list_90)
    a1=alist1_.padding(F32.constant(0.0),50)
    a2=alist2_.padding(F32.constant(0.0),50)
    a3=alist3_.padding(F32.constant(0.0),50)
    a4 = loop(a1,lambda i: logical_and(i < 50, i < a1.size()),lambda i: alist4.append(get_ratio_and_norm_user(a1[i])))
    a5 = loop(a2,lambda i: logical_and(i < 50, i < a2.size()),lambda i: alist5.append(get_ratio_and_norm_user(a2[i])))
    a6 = loop(a3,lambda i: logical_and(i < 50, i < a3.size()),lambda i: alist6.append(get_ratio_and_norm_user(a3[i])))
    a7 = loop(a1,lambda i: logical_and(i < 50, i < a1.size()),lambda i: alist7.append(segment(a1[i],price_14_bucket,start=-1)))
    a8 = loop(a2,lambda i: logical_and(i < 50, i < a2.size()),lambda i: alist8.append(segment(a2[i],price_30_bucket,start=-1)))
    a9 = loop(a3,lambda i: logical_and(i < 50, i < a3.size()),lambda i: alist9.append(segment(a3[i],price_90_bucket,start=-1)))
    a10 = max_value(user_price.price_list_14,-1.0)
    a11 = max_value(user_price.price_list_30,-1.0)
    a12 = max_value(user_price.price_list_90,-1.0)
    a13 = min_value(user_price.price_list_14,-2.0)
    a14 = min_value(user_price.price_list_30,-2.0)
    a15 = min_value(user_price.price_list_90,-2.0)
    a16 = mean(user_price.price_list_14)
    a17 = mean(user_price.price_list_30)
    a18 = mean(user_price.price_list_90)
    a19 = segment(a10,price_14_bucket,start=-1)
    a20 = segment(a11,price_30_bucket,start=-1)
    a21 = segment(a12,price_90_bucket,start=-1)
    a22 = segment(a13,price_14_bucket,start=-1)
    a23 = segment(a14,price_30_bucket,start=-1)
    a24 = segment(a15,price_90_bucket,start=-1)
    a25 = segment(a16,price_14_bucket,start=-1)
    a26 = segment(a17,price_30_bucket,start=-1)
    a27 = segment(a18,price_90_bucket,start=-1)
    #
    qp_brandsn_uint64_list = qp.query_proc_intent.brandsn
    qp_cat1_uint32 = qp.query_proc_intent.cate1
    qp_cat2_uint32 = qp.query_proc_intent.cate2
    qp_cat3_uint32_list = qp.query_proc_intent.cate3[:50]
    qp_prop_string_list = qp.query_proc_intent.prop_lst
    qp_seg_string_list = qp.query_seg_lst
    qp_main_string_list = qp.query_proc_intent.main_prod
    qp_ext_string_list = qp.query_proc_intent.ext_prod_lst
    qp_ner_string_list = qp.query_process_result.words
    qp_nerm_string_list = qp.query_process_result.ner_main_product_words
    qp_nerp_string_list = qp.query_process_result.ner_property_words
    qf_cat2_uint32 = feedback.v6_max_score_cat2_id
    qf_cat3_uint32 = feedback.v3_max_score_cat3_id
    qf_brand_uint32 = feedback.v3_max_score_brandsn
    #

    blist1, blist2, blist3, blist4, blist5, blist6, blist7, blist8, blist9 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), \
    F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    blist1_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: blist1.extend(user_price.brandid_price_list_map_14.get(qp_brandsn_uint64_list[i]).price_list))
    blist2_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: blist2.extend(user_price.brandid_price_list_map_30.get(qp_brandsn_uint64_list[i]).price_list))
    blist3_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: blist3.extend(user_price.brandid_price_list_map_90.get(qp_brandsn_uint64_list[i]).price_list))
    b1=blist1_.padding(F32.constant(0.0),50)
    b2=blist2_.padding(F32.constant(0.0),50)
    b3=blist3_.padding(F32.constant(0.0),50)
    b4 = loop(b1,lambda i: logical_and(i<50,i < b1.size()),lambda i: blist4.append(get_ratio_and_norm(b1[i])))
    b5 = loop(b2,lambda i: logical_and(i<50,i < b2.size()),lambda i: blist5.append(get_ratio_and_norm(b2[i])))
    b6 = loop(b3,lambda i: logical_and(i<50,i < b3.size()),lambda i: blist6.append(get_ratio_and_norm(b3[i])))
    b7 = loop(b1,lambda i: logical_and(i<50,i < b1.size()),lambda i: blist7.append(segment(b1[i],brand_price_14_bucket,start=-1)))
    b8 = loop(b2,lambda i: logical_and(i<50,i < b2.size()),lambda i: blist8.append(segment(b2[i],brand_price_30_bucket,start=-1)))
    b9 = loop(b3,lambda i: logical_and(i<50,i < b3.size()),lambda i: blist9.append(segment(b3[i],brand_price_90_bucket,start=-1)))
    b10 = max_value(b1,-1.0)
    b11 = max_value(b2,-1.0)
    b12 = max_value(b3,-1.0)
    b13 = min_value(b1,-2.0)
    b14 = min_value(b2,-2.0)
    b15 = min_value(b3,-2.0)
    b16 = mean(b1)
    b17 = mean(b2)
    b18 = mean(b3)
    b19 = segment(b10,brand_price_14_bucket,start=-1)
    b20 = segment(b11,brand_price_30_bucket,start=-1)
    b21 = segment(b12,brand_price_90_bucket,start=-1)
    b22 = segment(b13,brand_price_14_bucket,start=-1)
    b23 = segment(b14,brand_price_30_bucket,start=-1)
    b24 = segment(b15,brand_price_90_bucket,start=-1)
    b25 = segment(b16,brand_price_14_bucket,start=-1)
    b26 = segment(b17,brand_price_30_bucket,start=-1)
    b27 = segment(b18,brand_price_90_bucket,start=-1)
    #
    clist1, clist2, clist3, clist4, clist5, clist6, clist7, clist8, clist9 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), \
        F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    clist1_ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: clist1.extend(user_price.prop_price_list_map_14.get(qp_prop_string_list[i]).price_list))
    clist2_ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: clist2.extend(user_price.prop_price_list_map_30.get(qp_prop_string_list[i]).price_list))
    clist3_ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: clist3.extend(user_price.prop_price_list_map_90.get(qp_prop_string_list[i]).price_list))
    c1 = clist1_.padding(F32.constant(0.0), 50)
    c2 = clist2_.padding(F32.constant(0.0), 50)
    c3 = clist3_.padding(F32.constant(0.0), 50)
    c4 = loop(c1,lambda i: logical_and(i<50,i < c1.size()),lambda i: clist4.append(get_ratio_and_norm(c1[i])))
    c5 = loop(c2,lambda i: logical_and(i<50,i < c2.size()),lambda i: clist5.append(get_ratio_and_norm(c2[i])))
    c6 = loop(c3,lambda i: logical_and(i<50,i < c3.size()),lambda i: clist6.append(get_ratio_and_norm(c3[i])))
    c7 = loop(c1,lambda i: logical_and(i<50,i < c1.size()),lambda i: clist7.append(segment(c1[i],prop_price_14_bucket,start=-1)))
    c8 = loop(c2,lambda i: logical_and(i<50,i < c2.size()),lambda i: clist8.append(segment(c2[i],prop_price_30_bucket,start=-1)))
    c9 = loop(c3,lambda i: logical_and(i<50,i < c3.size()),lambda i: clist9.append(segment(c3[i],prop_price_90_bucket,start=-1)))
    c10 = max_value(c1,-1.0)
    c11 = max_value(c2,-1.0)
    c12 = max_value(c3,-1.0)
    c13 = min_value(c1,-2.0)
    c14 = min_value(c2,-2.0)
    c15 = min_value(c3,-2.0)
    c16 = mean(c1)
    c17 = mean(c2)
    c18 = mean(c3)
    c19 = segment(c10,prop_price_14_bucket,start=-1)
    c20 = segment(c11,prop_price_30_bucket,start=-1)
    c21 = segment(c12,prop_price_90_bucket,start=-1)
    c22 = segment(c13,prop_price_14_bucket,start=-1)
    c23 = segment(c14,prop_price_30_bucket,start=-1)
    c24 = segment(c15,prop_price_90_bucket,start=-1)
    c25 = segment(c16,prop_price_14_bucket,start=-1)
    c26 = segment(c17,prop_price_30_bucket,start=-1)
    c27 = segment(c18,prop_price_90_bucket,start=-1)
    #
    dlist1,dlist2,dlist3,dlist4,dlist5,dlist6,dlist7,dlist8,dlist9=F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    dlist1_ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: dlist1.extend(user_price.seg_price_list_map_14.get(qp_seg_string_list[i]).price_list))
    dlist2_ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: dlist2.extend(user_price.seg_price_list_map_30.get(qp_seg_string_list[i]).price_list))
    dlist3_ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: dlist3.extend(user_price.seg_price_list_map_90.get(qp_seg_string_list[i]).price_list))
    d1 = dlist1_.padding(F32.constant(0.0), 50)
    d2 = dlist2_.padding(F32.constant(0.0), 50)
    d3 = dlist3_.padding(F32.constant(0.0), 50)
    d4 = loop(d1,lambda i: logical_and(i<50,i < d1.size()),lambda i: dlist4.append(get_ratio_and_norm(d1[i])))
    d5 = loop(d2,lambda i: logical_and(i<50,i < d2.size()),lambda i: dlist5.append(get_ratio_and_norm(d2[i])))
    d6 = loop(d3,lambda i: logical_and(i<50,i < d3.size()),lambda i: dlist6.append(get_ratio_and_norm(d3[i])))
    d7 = loop(d1,lambda i: logical_and(i<50,i < d1.size()),lambda i: dlist7.append(segment(d1[i],seg_price_14_bucket,start=-1)))
    d8 = loop(d2,lambda i: logical_and(i<50,i < d2.size()),lambda i: dlist8.append(segment(d2[i],seg_price_30_bucket,start=-1)))
    d9 = loop(d3,lambda i: logical_and(i<50,i < d3.size()),lambda i: dlist9.append(segment(d3[i],seg_price_90_bucket,start=-1)))
    d10 = max_value(d1,-1.0)
    d11 = max_value(d2,-1.0)
    d12 = max_value(d3,-1.0)
    d13 = min_value(d1,-2.0)
    d14 = min_value(d2,-2.0)
    d15 = min_value(d3,-2.0)
    d16 = mean(d1)
    d17 = mean(d2)
    d18 = mean(d3)
    d19 = segment(d10,seg_price_14_bucket,start=-1)
    d20 = segment(d11,seg_price_30_bucket,start=-1)
    d21 = segment(d12,seg_price_90_bucket,start=-1)
    d22 = segment(d13,seg_price_14_bucket,start=-1)
    d23 = segment(d14,seg_price_30_bucket,start=-1)
    d24 = segment(d15,seg_price_90_bucket,start=-1)
    d25 = segment(d16,seg_price_14_bucket,start=-1)
    d26 = segment(d17,seg_price_30_bucket,start=-1)
    d27 = segment(d18,seg_price_90_bucket,start=-1)
    #
    elist1,elist2,elist3,elist4,elist5,elist6,elist7,elist8,elist9=F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    elist1_ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: elist1.extend(user_price.main_price_list_map_14.get(qp_main_string_list[i]).price_list))
    elist2_ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: elist2.extend(user_price.main_price_list_map_30.get(qp_main_string_list[i]).price_list))
    elist3_ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: elist3.extend(user_price.main_price_list_map_90.get(qp_main_string_list[i]).price_list))
    e1 = elist1_.padding(F32.constant(0.0), 50)
    e2 = elist2_.padding(F32.constant(0.0), 50)
    e3 = elist3_.padding(F32.constant(0.0), 50)
    e4 = loop(e1,lambda i: logical_and(i<50,i < e1.size()),lambda i: elist4.append(get_ratio_and_norm(e1[i])))
    e5 = loop(e2,lambda i: logical_and(i<50,i < e2.size()),lambda i: elist5.append(get_ratio_and_norm(e2[i])))
    e6 = loop(e3,lambda i: logical_and(i<50,i < e3.size()),lambda i: elist6.append(get_ratio_and_norm(e3[i])))
    e7 = loop(e1,lambda i: logical_and(i<50,i < e1.size()),lambda i: elist7.append(segment(e1[i],main_price_14_bucket,start=-1)))
    e8 = loop(e2,lambda i: logical_and(i<50,i < e2.size()),lambda i: elist8.append(segment(e2[i],main_price_30_bucket,start=-1)))
    e9 = loop(e3,lambda i: logical_and(i<50,i < e3.size()),lambda i: elist9.append(segment(e3[i],main_price_90_bucket,start=-1)))
    e10 = max_value(e1,-1.0)
    e11 = max_value(e2,-1.0)
    e12 = max_value(e3,-1.0)
    e13 = min_value(e1,-2.0)
    e14 = min_value(e2,-2.0)
    e15 = min_value(e3,-2.0)
    e16 = mean(e1)
    e17 = mean(e2)
    e18 = mean(e3)
    e19 = segment(e10,main_price_14_bucket,start=-1)
    e20 = segment(e11,main_price_30_bucket,start=-1)
    e21 = segment(e12,main_price_90_bucket,start=-1)
    e22 = segment(e13,main_price_14_bucket,start=-1)
    e23 = segment(e14,main_price_30_bucket,start=-1)
    e24 = segment(e15,main_price_90_bucket,start=-1)
    e25 = segment(e16,main_price_14_bucket,start=-1)
    e26 = segment(e17,main_price_30_bucket,start=-1)
    e27 = segment(e18,main_price_90_bucket,start=-1)
    #
    flist1,flist2,flist3,flist4,flist5,flist6,flist7,flist8,flist9=F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    flist1_ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: flist1.extend(user_price.ext_price_list_map_14.get(qp_ext_string_list[i]).price_list))
    flist2_ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: flist2.extend(user_price.ext_price_list_map_30.get(qp_ext_string_list[i]).price_list))
    flist3_ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: flist3.extend(user_price.ext_price_list_map_90.get(qp_ext_string_list[i]).price_list))
    f1 = flist1_.padding(F32.constant(0.0), 50)
    f2 = flist2_.padding(F32.constant(0.0), 50)
    f3 = flist3_.padding(F32.constant(0.0), 50)
    f4 = loop(f1,lambda i: logical_and(i<50,i < f1.size()),lambda i: flist4.append(get_ratio_and_norm(f1[i])))
    f5 = loop(f2,lambda i: logical_and(i<50,i < f2.size()),lambda i: flist5.append(get_ratio_and_norm(f2[i])))
    f6 = loop(f3,lambda i: logical_and(i<50,i < f3.size()),lambda i: flist6.append(get_ratio_and_norm(f3[i])))
    f7 = loop(f1,lambda i: logical_and(i<50,i < f1.size()),lambda i: flist7.append(segment(f1[i],ext_price_14_bucket,start=-1)))
    f8 = loop(f2,lambda i: logical_and(i<50,i < f2.size()),lambda i: flist8.append(segment(f2[i],ext_price_30_bucket,start=-1)))
    f9 = loop(f3,lambda i: logical_and(i<50,i < f3.size()),lambda i: flist9.append(segment(f3[i],ext_price_90_bucket,start=-1)))
    f10 = max_value(f1,-1.0)
    f11 = max_value(f2,-1.0)
    f12 = max_value(f3,-1.0)
    f13 = min_value(f1,-2.0)
    f14 = min_value(f2,-2.0)
    f15 = min_value(f3,-2.0)
    f16 = mean(f1)
    f17 = mean(f2)
    f18 = mean(f3)
    f19 = segment(f10,ext_price_14_bucket,start=-1)
    f20 = segment(f11,ext_price_30_bucket,start=-1)
    f21 = segment(f12,ext_price_90_bucket,start=-1)
    f22 = segment(f13,ext_price_14_bucket,start=-1)
    f23 = segment(f14,ext_price_30_bucket,start=-1)
    f24 = segment(f15,ext_price_90_bucket,start=-1)
    f25 = segment(f16,ext_price_14_bucket,start=-1)
    f26 = segment(f17,ext_price_30_bucket,start=-1)
    f27 = segment(f18,ext_price_90_bucket,start=-1)
    #
    glist1,glist2,glist3,glist4,glist5,glist6,glist7,glist8,glist9=F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    glist1_ = loop(qp_ner_string_list,lambda i: logical_and(i < 50, i < qp_ner_string_list.size()),lambda i: glist1.extend(user_price.nerw_price_list_map_14.get(qp_ner_string_list[i]).price_list))
    glist2_ = loop(qp_ner_string_list,lambda i: logical_and(i < 50, i < qp_ner_string_list.size()),lambda i: glist2.extend(user_price.nerw_price_list_map_30.get(qp_ner_string_list[i]).price_list))
    glist3_ = loop(qp_ner_string_list,lambda i: logical_and(i < 50, i < qp_ner_string_list.size()),lambda i: glist3.extend(user_price.nerw_price_list_map_90.get(qp_ner_string_list[i]).price_list))
    g1 = glist1_.padding(F32.constant(0.0), 50)
    g2 = glist2_.padding(F32.constant(0.0), 50)
    g3 = glist3_.padding(F32.constant(0.0), 50)
    g4 = loop(g1,lambda i: logical_and(i<50,i < g1.size()),lambda i: glist4.append(get_ratio_and_norm(g1[i])))
    g5 = loop(g2,lambda i: logical_and(i<50,i < g2.size()),lambda i: glist5.append(get_ratio_and_norm(g2[i])))
    g6 = loop(g3,lambda i: logical_and(i<50,i < g3.size()),lambda i: glist6.append(get_ratio_and_norm(g3[i])))
    g7 = loop(g1,lambda i: logical_and(i<50,i < g1.size()),lambda i: glist7.append(segment(g1[i],nerw_price_14_bucket,start=-1)))
    g8 = loop(g2,lambda i: logical_and(i<50,i < g2.size()),lambda i: glist8.append(segment(g2[i],nerw_price_30_bucket,start=-1)))
    g9 = loop(g3,lambda i: logical_and(i<50,i < g3.size()),lambda i: glist9.append(segment(g3[i],nerw_price_90_bucket,start=-1)))
    g10 = max_value(g1,-1.0)
    g11 = max_value(g2,-1.0)
    g12 = max_value(g3,-1.0)
    g13 = min_value(g1,-2.0)
    g14 = min_value(g2,-2.0)
    g15 = min_value(g3,-2.0)
    g16 = mean(g1)
    g17 = mean(g2)
    g18 = mean(g3)
    g19 = segment(g10,nerw_price_14_bucket,start=-1)
    g20 = segment(g11,nerw_price_30_bucket,start=-1)
    g21 = segment(g12,nerw_price_90_bucket,start=-1)
    g22 = segment(g13,nerw_price_14_bucket,start=-1)
    g23 = segment(g14,nerw_price_30_bucket,start=-1)
    g24 = segment(g15,nerw_price_90_bucket,start=-1)
    g25 = segment(g16,nerw_price_14_bucket,start=-1)
    g26 = segment(g17,nerw_price_30_bucket,start=-1)
    g27 = segment(g18,nerw_price_90_bucket,start=-1)
    #
    hlist1,hlist2,hlist3,hlist4,hlist5,hlist6,hlist7,hlist8,hlist9=F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    hlist1_ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: hlist1.extend(user_price.nerm_price_list_map_14.get(qp_nerm_string_list[i]).price_list))
    hlist2_ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: hlist2.extend(user_price.nerm_price_list_map_30.get(qp_nerm_string_list[i]).price_list))
    hlist3_ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: hlist3.extend(user_price.nerm_price_list_map_90.get(qp_nerm_string_list[i]).price_list))
    h1 = hlist1_.padding(F32.constant(0.0), 50)
    h2 = hlist2_.padding(F32.constant(0.0), 50)
    h3 = hlist3_.padding(F32.constant(0.0), 50)
    h4 = loop(h1,lambda i: logical_and(i<50,i < h1.size()),lambda i: hlist4.append(get_ratio_and_norm(h1[i])))
    h5 = loop(h2,lambda i: logical_and(i<50,i < h2.size()),lambda i: hlist5.append(get_ratio_and_norm(h2[i])))
    h6 = loop(h3,lambda i: logical_and(i<50,i < h3.size()),lambda i: hlist6.append(get_ratio_and_norm(h3[i])))
    h7 = loop(h1,lambda i: logical_and(i<50,i < h1.size()),lambda i: hlist7.append(segment(h1[i],nerm_price_14_bucket,start=-1)))
    h8 = loop(h2,lambda i: logical_and(i<50,i < h2.size()),lambda i: hlist8.append(segment(h2[i],nerm_price_30_bucket,start=-1)))
    h9 = loop(h3,lambda i: logical_and(i<50,i < h3.size()),lambda i: hlist9.append(segment(h3[i],nerm_price_90_bucket,start=-1)))
    h10 = max_value(h1,-1.0)
    h11 = max_value(h2,-1.0)
    h12 = max_value(h3,-1.0)
    h13 = min_value(h1,-2.0)
    h14 = min_value(h2,-2.0)
    h15 = min_value(h3,-2.0)
    h16 = mean(h1)
    h17 = mean(h2)
    h18 = mean(h3)
    h19 = segment(h10,nerm_price_14_bucket,start=-1)
    h20 = segment(h11,nerm_price_30_bucket,start=-1)
    h21 = segment(h12,nerm_price_90_bucket,start=-1)
    h22 = segment(h13,nerm_price_14_bucket,start=-1)
    h23 = segment(h14,nerm_price_30_bucket,start=-1)
    h24 = segment(h15,nerm_price_90_bucket,start=-1)
    h25 = segment(h16,nerm_price_14_bucket,start=-1)
    h26 = segment(h17,nerm_price_30_bucket,start=-1)
    h27 = segment(h18,nerm_price_90_bucket,start=-1)
    #
    ilist1,ilist2,ilist3,ilist4,ilist5,ilist6,ilist7,ilist8,ilist9=F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    ilist1_ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: ilist1.extend(user_price.nerm_price_list_map_14.get(qp_nerp_string_list[i]).price_list))
    ilist2_ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: ilist2.extend(user_price.nerm_price_list_map_30.get(qp_nerp_string_list[i]).price_list))
    ilist3_ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: ilist3.extend(user_price.nerm_price_list_map_90.get(qp_nerp_string_list[i]).price_list))
    i1 = ilist1_.padding(F32.constant(0.0), 50)
    i2 = ilist2_.padding(F32.constant(0.0), 50)
    i3 = ilist3_.padding(F32.constant(0.0), 50)
    i4 = loop(i1,lambda i: logical_and(i<50,i < i1.size()),lambda i: ilist4.append(get_ratio_and_norm(i1[i])))
    i5 = loop(i2,lambda i: logical_and(i<50,i < i2.size()),lambda i: ilist5.append(get_ratio_and_norm(i2[i])))
    i6 = loop(i3,lambda i: logical_and(i<50,i < i3.size()),lambda i: ilist6.append(get_ratio_and_norm(i3[i])))
    i7 = loop(i1,lambda i: logical_and(i<50,i < i1.size()),lambda i: ilist7.append(segment(i1[i],nerp_price_14_bucket,start=-1)))
    i8 = loop(i2,lambda i: logical_and(i<50,i < i2.size()),lambda i: ilist8.append(segment(i2[i],nerp_price_30_bucket,start=-1)))
    i9 = loop(i3,lambda i: logical_and(i<50,i < i3.size()),lambda i: ilist9.append(segment(i3[i],nerp_price_90_bucket,start=-1)))
    i10 = max_value(i1,-1.0)
    i11 = max_value(i2,-1.0)
    i12 = max_value(i3,-1.0)
    i13 = min_value(i1,-2.0)
    i14 = min_value(i2,-2.0)
    i15 = min_value(i3,-2.0)
    i16 = mean(i1)
    i17 = mean(i2)
    i18 = mean(i3)
    i19 = segment(i10,nerp_price_14_bucket,start=-1)
    i20 = segment(i11,nerp_price_30_bucket,start=-1)
    i21 = segment(i12,nerp_price_90_bucket,start=-1)
    i22 = segment(i13,nerp_price_14_bucket,start=-1)
    i23 = segment(i14,nerp_price_30_bucket,start=-1)
    i24 = segment(i15,nerp_price_90_bucket,start=-1)
    i25 = segment(i16,nerp_price_14_bucket,start=-1)
    i26 = segment(i17,nerp_price_30_bucket,start=-1)
    i27 = segment(i18,nerp_price_90_bucket,start=-1)
    # qp_cat1_uint32

    jlist1,jlist2,jlist3,jlist4, jlist5, jlist6, jlist7, jlist8, jlist9 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    jlist1_=jlist1.extend(user_price.qpcat1_price_list_map_14.get(qp_cat1_uint32).price_list)
    jlist2_=jlist2.extend(user_price.qpcat1_price_list_map_30.get(qp_cat1_uint32).price_list)
    jlist3_=jlist3.extend(user_price.qpcat1_price_list_map_90.get(qp_cat1_uint32).price_list)
    j1=jlist1_.padding(F32.constant(0.0),50)
    j2=jlist2_.padding(F32.constant(0.0),50)
    j3=jlist3_.padding(F32.constant(0.0),50)
    j4 = loop(j1,lambda i: logical_and(i < 50, i < j1.size()),lambda i: jlist4.append(get_ratio_and_norm(j1[i])))
    j5 = loop(j2,lambda i: logical_and(i < 50, i < j2.size()),lambda i: jlist5.append(get_ratio_and_norm(j2[i])))
    j6 = loop(j3,lambda i: logical_and(i < 50, i < j3.size()),lambda i: jlist6.append(get_ratio_and_norm(j3[i])))
    j7 = loop(j1,lambda i: logical_and(i < 50, i < j1.size()),lambda i: jlist7.append(segment(j1[i],cat1_price_14_bucket,start=-1)))
    j8 = loop(j2,lambda i: logical_and(i < 50, i < j2.size()),lambda i: jlist8.append(segment(j2[i],cat1_price_30_bucket,start=-1)))
    j9 = loop(j3,lambda i: logical_and(i < 50, i < j3.size()),lambda i: jlist9.append(segment(j3[i],cat1_price_90_bucket,start=-1)))
    j10 = max_value(j1,-1.0)
    j11 = max_value(j2,-1.0)
    j12 = max_value(j3,-1.0)
    j13 = min_value(j1,-2.0)
    j14 = min_value(j2,-2.0)
    j15 = min_value(j3,-2.0)
    j16 = mean(j1)
    j17 = mean(j2)
    j18 = mean(j3)
    j19 = segment(j10,cat1_price_14_bucket,start=-1)
    j20 = segment(j11,cat1_price_30_bucket,start=-1)
    j21 = segment(j12,cat1_price_90_bucket,start=-1)
    j22 = segment(j13,cat1_price_14_bucket,start=-1)
    j23 = segment(j14,cat1_price_30_bucket,start=-1)
    j24 = segment(j15,cat1_price_90_bucket,start=-1)
    j25 = segment(j16,cat1_price_14_bucket,start=-1)
    j26 = segment(j17,cat1_price_30_bucket,start=-1)
    j27 = segment(j18,cat1_price_90_bucket,start=-1)
    # qp_cat2_uint32
    klist1, klist2, klist3,klist4, klist5, klist6, klist7, klist8, klist9 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    klist1_=klist1.extend(user_price.qpcat2_price_list_map_14.get(qp_cat2_uint32).price_list)
    klist2_=klist2.extend(user_price.qpcat2_price_list_map_30.get(qp_cat2_uint32).price_list)
    klist3_=klist3.extend(user_price.qpcat2_price_list_map_90.get(qp_cat2_uint32).price_list)
    k1=klist1_.padding(F32.constant(0.0),50)
    k2=klist2_.padding(F32.constant(0.0),50)
    k3=klist3_.padding(F32.constant(0.0),50)
    k4 = loop(k1,lambda i: logical_and(i < 50, i < k1.size()),lambda i: klist4.append(get_ratio_and_norm(k1[i])))
    k5 = loop(k2,lambda i: logical_and(i < 50, i < k2.size()),lambda i: klist5.append(get_ratio_and_norm(k2[i])))
    k6 = loop(k3,lambda i: logical_and(i < 50, i < k3.size()),lambda i: klist6.append(get_ratio_and_norm(k3[i])))
    k7 = loop(k1,lambda i: logical_and(i < 50, i < k1.size()),lambda i: klist7.append(segment(k1[i],cat2_price_14_bucket,start=-1)))
    k8 = loop(k2,lambda i: logical_and(i < 50, i < k2.size()),lambda i: klist8.append(segment(k2[i],cat2_price_30_bucket,start=-1)))
    k9 = loop(k3,lambda i: logical_and(i < 50, i < k3.size()),lambda i: klist9.append(segment(k3[i],cat2_price_90_bucket,start=-1)))
    k10 = max_value(k1,-1.0)
    k11 = max_value(k2,-1.0)
    k12 = max_value(k3,-1.0)
    k13 = min_value(k1,-2.0)
    k14 = min_value(k2,-2.0)
    k15 = min_value(k3,-2.0)
    k16 = mean(k1)
    k17 = mean(k2)
    k18 = mean(k3)
    k19 = segment(k10,cat2_price_14_bucket,start=-1)
    k20 = segment(k11,cat2_price_30_bucket,start=-1)
    k21 = segment(k12,cat2_price_90_bucket,start=-1)
    k22 = segment(k13,cat2_price_14_bucket,start=-1)
    k23 = segment(k14,cat2_price_30_bucket,start=-1)
    k24 = segment(k15,cat2_price_90_bucket,start=-1)
    k25 = segment(k16,cat2_price_14_bucket,start=-1)
    k26 = segment(k17,cat2_price_30_bucket,start=-1)
    k27 = segment(k18,cat2_price_90_bucket,start=-1)
    #
    llist1,llist2,llist3,llist4,llist5,llist6,llist7,llist8,llist9=F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    llist1_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: llist1.extend(user_price.qpcat3_price_list_map_14.get(qp_cat3_uint32_list[i]).price_list))
    llist2_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: llist2.extend(user_price.qpcat3_price_list_map_30.get(qp_cat3_uint32_list[i]).price_list))
    llist3_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: llist3.extend(user_price.qpcat3_price_list_map_90.get(qp_cat3_uint32_list[i]).price_list))
    l1 = llist1_.padding(F32.constant(0.0), 50)
    l2 = llist2_.padding(F32.constant(0.0), 50)
    l3 = llist3_.padding(F32.constant(0.0), 50)
    l4 = loop(l1,lambda i: logical_and(i<50,i < l1.size()),lambda i: llist4.append(get_ratio_and_norm(l1[i])))
    l5 = loop(l2,lambda i: logical_and(i<50,i < l2.size()),lambda i: llist5.append(get_ratio_and_norm(l2[i])))
    l6 = loop(l3,lambda i: logical_and(i<50,i < l3.size()),lambda i: llist6.append(get_ratio_and_norm(l3[i])))
    l7 = loop(l1,lambda i: logical_and(i<50,i < l1.size()),lambda i: llist7.append(segment(l1[i],cat3_price_14_bucket,start=-1)))
    l8 = loop(l2,lambda i: logical_and(i<50,i < l2.size()),lambda i: llist8.append(segment(l2[i],cat3_price_30_bucket,start=-1)))
    l9 = loop(l3,lambda i: logical_and(i<50,i < l3.size()),lambda i: llist9.append(segment(l3[i],cat3_price_90_bucket,start=-1)))
    l10 = max_value(l1,-1.0)
    l11 = max_value(l2,-1.0)
    l12 = max_value(l3,-1.0)
    l13 = min_value(l1,-2.0)
    l14 = min_value(l2,-2.0)
    l15 = min_value(l3,-2.0)
    l16 = mean(l1)
    l17 = mean(l2)
    l18 = mean(l3)
    l19 = segment(l10,cat3_price_14_bucket,start=-1)
    l20 = segment(l11,cat3_price_30_bucket,start=-1)
    l21 = segment(l12,cat3_price_90_bucket,start=-1)
    l22 = segment(l13,cat3_price_14_bucket,start=-1)
    l23 = segment(l14,cat3_price_30_bucket,start=-1)
    l24 = segment(l15,cat3_price_90_bucket,start=-1)
    l25 = segment(l16,cat3_price_14_bucket,start=-1)
    l26 = segment(l17,cat3_price_30_bucket,start=-1)
    l27 = segment(l18,cat3_price_90_bucket,start=-1)
    #
    mlist1, mlist2, mlist3,mlist4, mlist5, mlist6, mlist7, mlist8, mlist9 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    mlist1_ = mlist1.extend(user_price.qfcat2_price_list_map_14.get(qf_cat2_uint32).price_list)
    mlist2_ = mlist2.extend(user_price.qfcat2_price_list_map_30.get(qf_cat2_uint32).price_list)
    mlist3_ = mlist3.extend(user_price.qfcat2_price_list_map_90.get(qf_cat2_uint32).price_list)
    m1 = mlist1_.padding(F32.constant(0.0), 50)
    m2 = mlist2_.padding(F32.constant(0.0), 50)
    m3 = mlist3_.padding(F32.constant(0.0), 50)
    m4 = loop(m1,lambda i: logical_and(i < 50, i < m1.size()),lambda i: mlist4.append(get_ratio_and_norm(m1[i])))
    m5 = loop(m2,lambda i: logical_and(i < 50, i < m2.size()),lambda i: mlist5.append(get_ratio_and_norm(m2[i])))
    m6 = loop(m3,lambda i: logical_and(i < 50, i < m3.size()),lambda i: mlist6.append(get_ratio_and_norm(m3[i])))
    m7 = loop(m1,lambda i: logical_and(i < 50, i < m1.size()),lambda i: mlist7.append(segment(m1[i],qf_cat2_14_bucket,start=-1)))
    m8 = loop(m2,lambda i: logical_and(i < 50, i < m2.size()),lambda i: mlist8.append(segment(m2[i],qf_cat2_30_bucket,start=-1)))
    m9 = loop(m3,lambda i: logical_and(i < 50, i < m3.size()),lambda i: mlist9.append(segment(m3[i],qf_cat2_90_bucket,start=-1)))
    m10 = max_value(m1,-1.0)
    m11 = max_value(m2,-1.0)
    m12 = max_value(m3,-1.0)
    m13 = min_value(m1,-2.0)
    m14 = min_value(m2,-2.0)
    m15 = min_value(m3,-2.0)
    m16 = mean(m1)
    m17 = mean(m2)
    m18 = mean(m3)
    m19 = segment(m10,qf_cat2_14_bucket,start=-1)
    m20 = segment(m11,qf_cat2_30_bucket,start=-1)
    m21 = segment(m12,qf_cat2_90_bucket,start=-1)
    m22 = segment(m13,qf_cat2_14_bucket,start=-1)
    m23 = segment(m14,qf_cat2_30_bucket,start=-1)
    m24 = segment(m15,qf_cat2_90_bucket,start=-1)
    m25 = segment(m16,qf_cat2_14_bucket,start=-1)
    m26 = segment(m17,qf_cat2_30_bucket,start=-1)
    m27 = segment(m18,qf_cat2_90_bucket,start=-1)
    #
    nlist1,nlist2,nlist3,nlist4, nlist5, nlist6, nlist7, nlist8, nlist9 =F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    nlist1_=nlist1.extend(user_price.qfcat3_price_list_map_14.get(qf_cat3_uint32).price_list)
    nlist2_=nlist2.extend(user_price.qfcat3_price_list_map_30.get(qf_cat3_uint32).price_list)
    nlist3_=nlist3.extend(user_price.qfcat3_price_list_map_90.get(qf_cat3_uint32).price_list)
    n1=nlist1_.padding(F32.constant(0.0),50)
    n2=nlist2_.padding(F32.constant(0.0),50)
    n3=nlist3_.padding(F32.constant(0.0),50)
    n4 = loop(n1,lambda i: logical_and(i < 50, i < n1.size()),lambda i: nlist4.append(get_ratio_and_norm(n1[i])))
    n5 = loop(n2,lambda i: logical_and(i < 50, i < n2.size()),lambda i: nlist5.append(get_ratio_and_norm(n2[i])))
    n6 = loop(n3,lambda i: logical_and(i < 50, i < n3.size()),lambda i: nlist6.append(get_ratio_and_norm(n3[i])))
    n7 = loop(n1,lambda i: logical_and(i < 50, i < n1.size()),lambda i: nlist7.append(segment(n1[i],qf_cat3_14_bucket,start=-1)))
    n8 = loop(n2,lambda i: logical_and(i < 50, i < n2.size()),lambda i: nlist8.append(segment(n2[i],qf_cat3_30_bucket,start=-1)))
    n9 = loop(n3,lambda i: logical_and(i < 50, i < n3.size()),lambda i: nlist9.append(segment(n3[i],qf_cat3_90_bucket,start=-1)))
    n10 = max_value(n1,-1.0)
    n11 = max_value(n2,-1.0)
    n12 = max_value(n3,-1.0)
    n13 = min_value(n1,-2.0)
    n14 = min_value(n2,-2.0)
    n15 = min_value(n3,-2.0)
    n16 = mean(n1)
    n17 = mean(n2)
    n18 = mean(n3)
    n19 = segment(n10,qf_cat3_14_bucket,start=-1)
    n20 = segment(n11,qf_cat3_30_bucket,start=-1)
    n21 = segment(n12,qf_cat3_90_bucket,start=-1)
    n22 = segment(n13,qf_cat3_14_bucket,start=-1)
    n23 = segment(n14,qf_cat3_30_bucket,start=-1)
    n24 = segment(n15,qf_cat3_90_bucket,start=-1)
    n25 = segment(n16,qf_cat3_14_bucket,start=-1)
    n26 = segment(n17,qf_cat3_30_bucket,start=-1)
    n27 = segment(n18,qf_cat3_90_bucket,start=-1)
    #

    olist1, olist2, olist3,olist4, olist5, olist6, olist7, olist8, olist9 = F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50),F32List.variable(size=50), F32List.variable(size=50), F32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    olist1_=olist1.extend(user_price.qfbrand_price_list_map_14.get(qf_brand_uint32).price_list)
    olist2_=olist2.extend(user_price.qfbrand_price_list_map_30.get(qf_brand_uint32).price_list)
    olist3_=olist3.extend(user_price.qfbrand_price_list_map_90.get(qf_brand_uint32).price_list)
    o1=olist1_.padding(F32.constant(0.0),50)
    o2=olist2_.padding(F32.constant(0.0),50)
    o3=olist3_.padding(F32.constant(0.0),50)
    o4 = loop(o1,lambda i: logical_and(i < 50, i < o1.size()),lambda i: olist4.append(get_ratio_and_norm(o1[i])))
    o5 = loop(o2,lambda i: logical_and(i < 50, i < o2.size()),lambda i: olist5.append(get_ratio_and_norm(o2[i])))
    o6 = loop(o3,lambda i: logical_and(i < 50, i < o3.size()),lambda i: olist6.append(get_ratio_and_norm(o3[i])))
    o7 = loop(o1,lambda i: logical_and(i < 50, i < o1.size()),lambda i: olist7.append(segment(o1[i],qf_brand_14_bucket,start=-1)))
    o8 = loop(o2,lambda i: logical_and(i < 50, i < o2.size()),lambda i: olist8.append(segment(o2[i],qf_brand_30_bucket,start=-1)))
    o9 = loop(o3,lambda i: logical_and(i < 50, i < o3.size()),lambda i: olist9.append(segment(o3[i],qf_brand_90_bucket,start=-1)))
    o10 = max_value(o1,-1.0)
    o11 = max_value(o2,-1.0)
    o12 = max_value(o3,-1.0)
    o13 = min_value(o1,-2.0)
    o14 = min_value(o2,-2.0)
    o15 = min_value(o3,-2.0)
    o16 = mean(o1)
    o17 = mean(o2)
    o18 = mean(o3)
    o19 = segment(o10,qf_brand_14_bucket,start=-1)
    o20 = segment(o11,qf_brand_14_bucket,start=-1)
    o21 = segment(o12,qf_brand_90_bucket,start=-1)
    o22 = segment(o13,qf_brand_14_bucket,start=-1)
    o23 = segment(o14,qf_brand_14_bucket,start=-1)
    o24 = segment(o15,qf_brand_90_bucket,start=-1)
    o25 = segment(o16,qf_brand_14_bucket,start=-1)
    o26 = segment(o17,qf_brand_14_bucket,start=-1)
    o27 = segment(o18,qf_brand_90_bucket,start=-1)

    fe.save_by_dict(
        {
            # "uprice_10186_dense_seq_a1": a1,
            # "uprice_10186_dense_seq_a2": a2,
            # "uprice_10186_dense_seq_a3": a3,
            # "uprice_10186_dense_seq_a4": a4,
            # "uprice_10186_dense_seq_a5": a5,
            # "uprice_10186_dense_seq_a6": a6,
            # "uprice_10186_sparse_seq_a7": sparse_seq(a7,col_id=501, fixed_length=50),
            # "uprice_10186_sparse_seq_a8": sparse_seq(a8,col_id=502, fixed_length=50),
            # "uprice_10186_sparse_seq_a9": sparse_seq(a9,col_id=503, fixed_length=50),
            # "uprice_10186_dense_a10": a10,
            # "uprice_10186_dense_a11": a11,
            # "uprice_10186_dense_a12": a12,
            # "uprice_10186_dense_a13": a13,
            # "uprice_10186_dense_a14": a14,
            # "uprice_10186_dense_a15": a15,
            # "uprice_10186_dense_a16": a16,
            # "uprice_10186_dense_a17": a17,
            # "uprice_10186_dense_a18": a18,
            # "uprice_10186_sparse_a19": sparse(a19, col_id=501),
            # "uprice_10186_sparse_a20": sparse(a20, col_id=502),
            # "uprice_10186_sparse_a21": sparse(a21, col_id=503),
            # "uprice_10186_sparse_a22": sparse(a22, col_id=501),
            # "uprice_10186_sparse_a23": sparse(a23, col_id=502),
            # "uprice_10186_sparse_a24": sparse(a24, col_id=503),
            # "uprice_10186_sparse_a25": sparse(a25, col_id=501),
            # "uprice_10186_sparse_a26": sparse(a26, col_id=502),
            # "uprice_10186_sparse_a27": sparse(a27, col_id=503),
            # "uprice_10186_dense_seq_b1": b1,
            # "uprice_10186_dense_seq_b2": b2,
            # "uprice_10186_dense_seq_b3": b3,
            # "uprice_10186_dense_seq_b4": b4,
            # "uprice_10186_dense_seq_b5": b5,
            # "uprice_10186_dense_seq_b6": b6,
            # "uprice_10186_sparse_seq_b7": sparse_seq(b7, col_id=504, fixed_length=50),
            # "uprice_10186_sparse_seq_b8": sparse_seq(b8, col_id=505, fixed_length=50),
            # "uprice_10186_sparse_seq_b9": sparse_seq(b9, col_id=506, fixed_length=50),
            # "uprice_10186_dense_b10": b10,
            # "uprice_10186_dense_b11": b11,
            # "uprice_10186_dense_b12": b12,
            # "uprice_10186_dense_b13": b13,
            # "uprice_10186_dense_b14": b14,
            # "uprice_10186_dense_b15": b15,
            # "uprice_10186_dense_b16": b16,
            # "uprice_10186_dense_b17": b17,
            # "uprice_10186_dense_b18": b18,
            # "uprice_10186_sparse_b19": sparse(b19, col_id=504),
            # "uprice_10186_sparse_b20": sparse(b20, col_id=505),
            # "uprice_10186_sparse_b21": sparse(b21, col_id=506),
            # "uprice_10186_sparse_b22": sparse(b22, col_id=504),
            # "uprice_10186_sparse_b23": sparse(b23, col_id=505),
            # "uprice_10186_sparse_b24": sparse(b24, col_id=506),
            # "uprice_10186_sparse_b25": sparse(b25, col_id=504),
            # "uprice_10186_sparse_b26": sparse(b26, col_id=505),
            # "uprice_10186_sparse_b27": sparse(b27, col_id=506),
            # "uprice_10186_dense_seq_c1": c1,
            # "uprice_10186_dense_seq_c2": c2,
            # "uprice_10186_dense_seq_c3": c3,
            # "uprice_10186_dense_seq_c4": c4,
            # "uprice_10186_dense_seq_c5": c5,
            # "uprice_10186_dense_seq_c6": c6,
            # "uprice_10186_sparse_seq_c7": sparse_seq(c7, col_id=507, fixed_length=50),
            # "uprice_10186_sparse_seq_c8": sparse_seq(c8, col_id=508, fixed_length=50),
            # "uprice_10186_sparse_seq_c9": sparse_seq(c9, col_id=509, fixed_length=50),
            # "uprice_10186_dense_c10": c10,
            # "uprice_10186_dense_c11": c11,
            # "uprice_10186_dense_c12": c12,
            # "uprice_10186_dense_c13": c13,
            # "uprice_10186_dense_c14": c14,
            # "uprice_10186_dense_c15": c15,
            # "uprice_10186_dense_c16": c16,
            # "uprice_10186_dense_c17": c17,
            # "uprice_10186_dense_c18": c18,
            # "uprice_10186_sparse_c19": sparse(c19, col_id=507),
            # "uprice_10186_sparse_c20": sparse(c20, col_id=508),
            # "uprice_10186_sparse_c21": sparse(c21, col_id=509),
            # "uprice_10186_sparse_c22": sparse(c22, col_id=507),
            # "uprice_10186_sparse_c23": sparse(c23, col_id=508),
            # "uprice_10186_sparse_c24": sparse(c24, col_id=509),
            # "uprice_10186_sparse_c25": sparse(c25, col_id=507),
            # "uprice_10186_sparse_c26": sparse(c26, col_id=508),
            # "uprice_10186_sparse_c27": sparse(c27, col_id=509),
            # "uprice_10186_dense_seq_d1": d1,
            # "uprice_10186_dense_seq_d2": d2,
            # "uprice_10186_dense_seq_d3": d3,
            # "uprice_10186_dense_seq_d4": d4,
            # "uprice_10186_dense_seq_d5": d5,
            # "uprice_10186_dense_seq_d6": d6,
            # "uprice_10186_sparse_seq_d7": sparse_seq(d7, col_id=510, fixed_length=50),
            # "uprice_10186_sparse_seq_d8": sparse_seq(d8, col_id=511, fixed_length=50),
            # "uprice_10186_sparse_seq_d9": sparse_seq(d9, col_id=512, fixed_length=50),
            # "uprice_10186_dense_d10": d10,
            # "uprice_10186_dense_d11": d11,
            # "uprice_10186_dense_d12": d12,
            # "uprice_10186_dense_d13": d13,
            # "uprice_10186_dense_d14": d14,
            # "uprice_10186_dense_d15": d15,
            # "uprice_10186_dense_d16": d16,
            # "uprice_10186_dense_d17": d17,
            # "uprice_10186_dense_d18": d18,
            # "uprice_10186_sparse_d19": sparse(d19, col_id=510),
            # "uprice_10186_sparse_d20": sparse(d20, col_id=511),
            # "uprice_10186_sparse_d21": sparse(d21, col_id=512),
            # "uprice_10186_sparse_d22": sparse(d22, col_id=510),
            # "uprice_10186_sparse_d23": sparse(d23, col_id=511),
            # "uprice_10186_sparse_d24": sparse(d24, col_id=512),
            # "uprice_10186_sparse_d25": sparse(d25, col_id=510),
            # "uprice_10186_sparse_d26": sparse(d26, col_id=511),
            # "uprice_10186_sparse_d27": sparse(d27, col_id=512),
            # "uprice_10186_dense_seq_e1": e1,
            # "uprice_10186_dense_seq_e2": e2,
            # "uprice_10186_dense_seq_e3": e3,
            # "uprice_10186_dense_seq_e4": e4,
            # "uprice_10186_dense_seq_e5": e5,
            # "uprice_10186_dense_seq_e6": e6,
            # "uprice_10186_sparse_seq_e7": sparse_seq(e7, col_id=513, fixed_length=50),
            # "uprice_10186_sparse_seq_e8": sparse_seq(e8, col_id=514, fixed_length=50),
            # "uprice_10186_sparse_seq_e9": sparse_seq(e9, col_id=515, fixed_length=50),
            # "uprice_10186_dense_e10": e10,
            # "uprice_10186_dense_e11": e11,
            # "uprice_10186_dense_e12": e12,
            # "uprice_10186_dense_e13": e13,
            # "uprice_10186_dense_e14": e14,
            # "uprice_10186_dense_e15": e15,
            # "uprice_10186_dense_e16": e16,
            # "uprice_10186_dense_e17": e17,
            # "uprice_10186_dense_e18": e18,
            # "uprice_10186_sparse_e19": sparse(e19, col_id=513),
            # "uprice_10186_sparse_e20": sparse(e20, col_id=514),
            # "uprice_10186_sparse_e21": sparse(e21, col_id=515),
            # "uprice_10186_sparse_e22": sparse(e22, col_id=513),
            # "uprice_10186_sparse_e23": sparse(e23, col_id=514),
            # "uprice_10186_sparse_e24": sparse(e24, col_id=515),
            # "uprice_10186_sparse_e25": sparse(e25, col_id=513),
            # "uprice_10186_sparse_e26": sparse(e26, col_id=514),
            # "uprice_10186_sparse_e27": sparse(e27, col_id=515),
            # "uprice_10186_dense_seq_f1": f1,
            # "uprice_10186_dense_seq_f2": f2,
            # "uprice_10186_dense_seq_f3": f3,
            # "uprice_10186_dense_seq_f4": f4,
            # "uprice_10186_dense_seq_f5": f5,
            # "uprice_10186_dense_seq_f6": f6,
            # "uprice_10186_sparse_seq_f7": sparse_seq(f7, col_id=516, fixed_length=50),
            # "uprice_10186_sparse_seq_f8": sparse_seq(f8, col_id=517, fixed_length=50),
            # "uprice_10186_sparse_seq_f9": sparse_seq(f9, col_id=518, fixed_length=50),
            # "uprice_10186_dense_f10": f10,
            # "uprice_10186_dense_f11": f11,
            # "uprice_10186_dense_f12": f12,
            # "uprice_10186_dense_f13": f13,
            # "uprice_10186_dense_f14": f14,
            # "uprice_10186_dense_f15": f15,
            # "uprice_10186_dense_f16": f16,
            # "uprice_10186_dense_f17": f17,
            # "uprice_10186_dense_f18": f18,
            # "uprice_10186_sparse_f19": sparse(f19, col_id=516),
            # "uprice_10186_sparse_f20": sparse(f20, col_id=517),
            # "uprice_10186_sparse_f21": sparse(f21, col_id=518),
            # "uprice_10186_sparse_f22": sparse(f22, col_id=516),
            # "uprice_10186_sparse_f23": sparse(f23, col_id=517),
            # "uprice_10186_sparse_f24": sparse(f24, col_id=518),
            # "uprice_10186_sparse_f25": sparse(f25, col_id=516),
            # "uprice_10186_sparse_f26": sparse(f26, col_id=517),
            # "uprice_10186_sparse_f27": sparse(f27, col_id=518),
            # "uprice_10186_dense_seq_g1": g1,
            # "uprice_10186_dense_seq_g2": g2,
            # "uprice_10186_dense_seq_g3": g3,
            # "uprice_10186_dense_seq_g4": g4,
            # "uprice_10186_dense_seq_g5": g5,
            # "uprice_10186_dense_seq_g6": g6,
            # "uprice_10186_sparse_seq_g7": sparse_seq(g7, col_id=519, fixed_length=50),
            # "uprice_10186_sparse_seq_g8": sparse_seq(g8, col_id=520, fixed_length=50),
            # "uprice_10186_sparse_seq_g9": sparse_seq(g9, col_id=521, fixed_length=50),
            # "uprice_10186_dense_g10": g10,
            # "uprice_10186_dense_g11": g11,
            # "uprice_10186_dense_g12": g12,
            # "uprice_10186_dense_g13": g13,
            # "uprice_10186_dense_g14": g14,
            # "uprice_10186_dense_g15": g15,
            # "uprice_10186_dense_g16": g16,
            # "uprice_10186_dense_g17": g17,
            # "uprice_10186_dense_g18": g18,
            # "uprice_10186_sparse_g19": sparse(g19, col_id=519),
            # "uprice_10186_sparse_g20": sparse(g20, col_id=520),
            # "uprice_10186_sparse_g21": sparse(g21, col_id=521),
            # "uprice_10186_sparse_g22": sparse(g22, col_id=519),
            # "uprice_10186_sparse_g23": sparse(g23, col_id=520),
            # "uprice_10186_sparse_g24": sparse(g24, col_id=521),
            # "uprice_10186_sparse_g25": sparse(g25, col_id=519),
            # "uprice_10186_sparse_g26": sparse(g26, col_id=520),
            # "uprice_10186_sparse_g27": sparse(g27, col_id=521),
            # "uprice_10186_dense_seq_h1": h1,
            # "uprice_10186_dense_seq_h2": h2,
            # "uprice_10186_dense_seq_h3": h3,
            # "uprice_10186_dense_seq_h4": h4,
            # "uprice_10186_dense_seq_h5": h5,
            # "uprice_10186_dense_seq_h6": h6,
            # "uprice_10186_sparse_seq_h7": sparse_seq(h7, col_id=522, fixed_length=50),
            # "uprice_10186_sparse_seq_h8": sparse_seq(h8, col_id=523, fixed_length=50),
            # "uprice_10186_sparse_seq_h9": sparse_seq(h9, col_id=524, fixed_length=50),
            # "uprice_10186_dense_h10": h10,
            # "uprice_10186_dense_h11": h11,
            # "uprice_10186_dense_h12": h12,
            # "uprice_10186_dense_h13": h13,
            # "uprice_10186_dense_h14": h14,
            # "uprice_10186_dense_h15": h15,
            # "uprice_10186_dense_h16": h16,
            # "uprice_10186_dense_h17": h17,
            # "uprice_10186_dense_h18": h18,
            # "uprice_10186_sparse_h19": sparse(h19, col_id=522),
            # "uprice_10186_sparse_h20": sparse(h20, col_id=523),
            # "uprice_10186_sparse_h21": sparse(h21, col_id=524),
            # "uprice_10186_sparse_h22": sparse(h22, col_id=522),
            # "uprice_10186_sparse_h23": sparse(h23, col_id=523),
            # "uprice_10186_sparse_h24": sparse(h24, col_id=524),
            # "uprice_10186_sparse_h25": sparse(h25, col_id=522),
            # "uprice_10186_sparse_h26": sparse(h26, col_id=523),
            # "uprice_10186_sparse_h27": sparse(h27, col_id=524),
            # "uprice_10186_dense_seq_i1": i1,
            # "uprice_10186_dense_seq_i2": i2,
            # "uprice_10186_dense_seq_i3": i3,
            # "uprice_10186_dense_seq_i4": i4,
            # "uprice_10186_dense_seq_i5": i5,
            # "uprice_10186_dense_seq_i6": i6,
            # "uprice_10186_sparse_seq_i7": sparse_seq(i7, col_id=525, fixed_length=50),
            # "uprice_10186_sparse_seq_i8": sparse_seq(i8, col_id=526, fixed_length=50),
            # "uprice_10186_sparse_seq_i9": sparse_seq(i9, col_id=527, fixed_length=50),
            # "uprice_10186_dense_i10": i10,
            # "uprice_10186_dense_i11": i11,
            # "uprice_10186_dense_i12": i12,
            # "uprice_10186_dense_i13": i13,
            # "uprice_10186_dense_i14": i14,
            # "uprice_10186_dense_i15": i15,
            # "uprice_10186_dense_i16": i16,
            # "uprice_10186_dense_i17": i17,
            # "uprice_10186_dense_i18": i18,
            # "uprice_10186_sparse_i19": sparse(i19, col_id=525),
            # "uprice_10186_sparse_i20": sparse(i20, col_id=526),
            # "uprice_10186_sparse_i21": sparse(i21, col_id=527),
            # "uprice_10186_sparse_i22": sparse(i22, col_id=525),
            # "uprice_10186_sparse_i23": sparse(i23, col_id=526),
            # "uprice_10186_sparse_i24": sparse(i24, col_id=527),
            # "uprice_10186_sparse_i25": sparse(i25, col_id=525),
            # "uprice_10186_sparse_i26": sparse(i26, col_id=526),
            # "uprice_10186_sparse_i27": sparse(i27, col_id=527),
            # "uprice_10186_dense_seq_j1": j1,
            # "uprice_10186_dense_seq_j2": j2,
            # "uprice_10186_dense_seq_j3": j3,
            # "uprice_10186_dense_seq_j4": j4,
            # "uprice_10186_dense_seq_j5": j5,
            # "uprice_10186_dense_seq_j6": j6,
            # "uprice_10186_sparse_seq_j7": sparse_seq(j7, col_id=528, fixed_length=50),
            # "uprice_10186_sparse_seq_j8": sparse_seq(j8, col_id=529, fixed_length=50),
            # "uprice_10186_sparse_seq_j9": sparse_seq(j9, col_id=530, fixed_length=50),
            # "uprice_10186_dense_j10": j10,
            # "uprice_10186_dense_j11": j11,
            # "uprice_10186_dense_j12": j12,
            # "uprice_10186_dense_j13": j13,
            # "uprice_10186_dense_j14": j14,
            # "uprice_10186_dense_j15": j15,
            # "uprice_10186_dense_j16": j16,
            # "uprice_10186_dense_j17": j17,
            # "uprice_10186_dense_j18": j18,
            # "uprice_10186_sparse_j19": sparse(j19, col_id=528),
            # "uprice_10186_sparse_j20": sparse(j20, col_id=529),
            # "uprice_10186_sparse_j21": sparse(j21, col_id=530),
            # "uprice_10186_sparse_j22": sparse(j22, col_id=528),
            # "uprice_10186_sparse_j23": sparse(j23, col_id=529),
            # "uprice_10186_sparse_j24": sparse(j24, col_id=530),
            # "uprice_10186_sparse_j25": sparse(j25, col_id=528),
            # "uprice_10186_sparse_j26": sparse(j26, col_id=529),
            # "uprice_10186_sparse_j27": sparse(j27, col_id=530),
            # "uprice_10186_dense_seq_k1": k1,
            # "uprice_10186_dense_seq_k2": k2,
            # "uprice_10186_dense_seq_k3": k3,
            # "uprice_10186_dense_seq_k4": k4,
            # "uprice_10186_dense_seq_k5": k5,
            # "uprice_10186_dense_seq_k6": k6,
            # "uprice_10186_sparse_seq_k7": sparse_seq(k7, col_id=531, fixed_length=50),
            # "uprice_10186_sparse_seq_k8": sparse_seq(k8, col_id=532, fixed_length=50),
            # "uprice_10186_sparse_seq_k9": sparse_seq(k9, col_id=533, fixed_length=50),
            # "uprice_10186_dense_k10": k10,
            # "uprice_10186_dense_k11": k11,
            # "uprice_10186_dense_k12": k12,
            # "uprice_10186_dense_k13": k13,
            # "uprice_10186_dense_k14": k14,
            # "uprice_10186_dense_k15": k15,
            # "uprice_10186_dense_k16": k16,
            # "uprice_10186_dense_k17": k17,
            # "uprice_10186_dense_k18": k18,
            # "uprice_10186_sparse_k19": sparse(k19, col_id=531),
            # "uprice_10186_sparse_k20": sparse(k20, col_id=532),
            # "uprice_10186_sparse_k21": sparse(k21, col_id=533),
            # "uprice_10186_sparse_k22": sparse(k22, col_id=531),
            # "uprice_10186_sparse_k23": sparse(k23, col_id=532),
            # "uprice_10186_sparse_k24": sparse(k24, col_id=533),
            # "uprice_10186_sparse_k25": sparse(k25, col_id=531),
            # "uprice_10186_sparse_k26": sparse(k26, col_id=532),
            # "uprice_10186_sparse_k27": sparse(k27, col_id=533),
            # "uprice_10186_dense_seq_l1": l1,
            # "uprice_10186_dense_seq_l2": l2,
            # "uprice_10186_dense_seq_l3": l3,
            # "uprice_10186_dense_seq_l4": l4,
            # "uprice_10186_dense_seq_l5": l5,
            # "uprice_10186_dense_seq_l6": l6,
            # "uprice_10186_sparse_seq_l7": sparse_seq(l7, col_id=534, fixed_length=50),
            # "uprice_10186_sparse_seq_l8": sparse_seq(l8, col_id=535, fixed_length=50),
            # "uprice_10186_sparse_seq_l9": sparse_seq(l9, col_id=536, fixed_length=50),
            # "uprice_10186_dense_l10": l10,
            # "uprice_10186_dense_l11": l11,
            # "uprice_10186_dense_l12": l12,
            # "uprice_10186_dense_l13": l13,
            # "uprice_10186_dense_l14": l14,
            # "uprice_10186_dense_l15": l15,
            # "uprice_10186_dense_l16": l16,
            # "uprice_10186_dense_l17": l17,
            # "uprice_10186_dense_l18": l18,
            # "uprice_10186_sparse_l19": sparse(l19, col_id=534),
            # "uprice_10186_sparse_l20": sparse(l20, col_id=535),
            # "uprice_10186_sparse_l21": sparse(l21, col_id=536),
            # "uprice_10186_sparse_l22": sparse(l22, col_id=534),
            # "uprice_10186_sparse_l23": sparse(l23, col_id=535),
            # "uprice_10186_sparse_l24": sparse(l24, col_id=536),
            # "uprice_10186_sparse_l25": sparse(l25, col_id=534),
            # "uprice_10186_sparse_l26": sparse(l26, col_id=535),
            # "uprice_10186_sparse_l27": sparse(l27, col_id=536),
            # "uprice_10186_dense_seq_m1": m1,
            # "uprice_10186_dense_seq_m2": m2,
            # "uprice_10186_dense_seq_m3": m3,
            # "uprice_10186_dense_seq_m4": m4,
            # "uprice_10186_dense_seq_m5": m5,
            # "uprice_10186_dense_seq_m6": m6,
            # "uprice_10186_sparse_seq_m7": sparse_seq(m7, col_id=537, fixed_length=50),
            # "uprice_10186_sparse_seq_m8": sparse_seq(m8, col_id=538, fixed_length=50),
            # "uprice_10186_sparse_seq_m9": sparse_seq(m9, col_id=539, fixed_length=50),
            # "uprice_10186_dense_m10": m10,
            # "uprice_10186_dense_m11": m11,
            # "uprice_10186_dense_m12": m12,
            # "uprice_10186_dense_m13": m13,
            # "uprice_10186_dense_m14": m14,
            # "uprice_10186_dense_m15": m15,
            # "uprice_10186_dense_m16": m16,
            # "uprice_10186_dense_m17": m17,
            # "uprice_10186_dense_m18": m18,
            # "uprice_10186_sparse_m19": sparse(m19, col_id=537),
            # "uprice_10186_sparse_m20": sparse(m20, col_id=538),
            # "uprice_10186_sparse_m21": sparse(m21, col_id=539),
            # "uprice_10186_sparse_m22": sparse(m22, col_id=537),
            # "uprice_10186_sparse_m23": sparse(m23, col_id=538),
            # "uprice_10186_sparse_m24": sparse(m24, col_id=539),
            # "uprice_10186_sparse_m25": sparse(m25, col_id=537),
            # "uprice_10186_sparse_m26": sparse(m26, col_id=538),
            # "uprice_10186_sparse_m27": sparse(m27, col_id=539),
            # "uprice_10186_dense_seq_n1": n1,
            # "uprice_10186_dense_seq_n2": n2,
            # "uprice_10186_dense_seq_n3": n3,
            # "uprice_10186_dense_seq_n4": n4,
            # "uprice_10186_dense_seq_n5": n5,
            # "uprice_10186_dense_seq_n6": n6,
            # "uprice_10186_sparse_seq_n7": sparse_seq(n7, col_id=540, fixed_length=50),
            # "uprice_10186_sparse_seq_n8": sparse_seq(n8, col_id=541, fixed_length=50),
            # "uprice_10186_sparse_seq_n9": sparse_seq(n9, col_id=542, fixed_length=50),
            # "uprice_10186_dense_n10": n10,
            # "uprice_10186_dense_n11": n11,
            # "uprice_10186_dense_n12": n12,
            # "uprice_10186_dense_n13": n13,
            # "uprice_10186_dense_n14": n14,
            # "uprice_10186_dense_n15": n15,
            # "uprice_10186_dense_n16": n16,
            # "uprice_10186_dense_n17": n17,
            # "uprice_10186_dense_n18": n18,
            # "uprice_10186_sparse_n19": sparse(n19, col_id=540),
            # "uprice_10186_sparse_n20": sparse(n20, col_id=541),
            # "uprice_10186_sparse_n21": sparse(n21, col_id=542),
            # "uprice_10186_sparse_n22": sparse(n22, col_id=540),
            # "uprice_10186_sparse_n23": sparse(n23, col_id=541),
            # "uprice_10186_sparse_n24": sparse(n24, col_id=542),
            # "uprice_10186_sparse_n25": sparse(n25, col_id=540),
            # "uprice_10186_sparse_n26": sparse(n26, col_id=541),
            # "uprice_10186_sparse_n27": sparse(n27, col_id=542),
            # "uprice_10186_dense_seq_o1": o1,
            # "uprice_10186_dense_seq_o2": o2,
            # "uprice_10186_dense_seq_o3": o3,
            # "uprice_10186_dense_seq_o4": o4,
            # "uprice_10186_dense_seq_o5": o5,
            # "uprice_10186_dense_seq_o6": o6,
            # "uprice_10186_sparse_seq_o7": sparse_seq(o7, col_id=543, fixed_length=50),
            # "uprice_10186_sparse_seq_o8": sparse_seq(o8, col_id=544, fixed_length=50),
            # "uprice_10186_sparse_seq_o9": sparse_seq(o9, col_id=545, fixed_length=50),
            # "uprice_10186_dense_o10": o10,
            # "uprice_10186_dense_o11": o11,
            # "uprice_10186_dense_o12": o12,
            # "uprice_10186_dense_o13": o13,
            # "uprice_10186_dense_o14": o14,
            # "uprice_10186_dense_o15": o15,
            # "uprice_10186_dense_o16": o16,
            # "uprice_10186_dense_o17": o17,
            # "uprice_10186_dense_o18": o18,
            # "uprice_10186_sparse_o19": sparse(o19, col_id=543),
            # "uprice_10186_sparse_o20": sparse(o20, col_id=544),
            # "uprice_10186_sparse_o21": sparse(o21, col_id=545),
            # "uprice_10186_sparse_o22": sparse(o22, col_id=543),
            # "uprice_10186_sparse_o23": sparse(o23, col_id=544),
            # "uprice_10186_sparse_o24": sparse(o24, col_id=545),
            # "uprice_10186_sparse_o25": sparse(o25, col_id=543),
            # "uprice_10186_sparse_o26": sparse(o26, col_id=544),
            # "uprice_10186_sparse_o27": sparse(o27, col_id=545),
            # 以上是特征没有精简过的版本，20250224更改
            "uprice_10186_sparse_a20": sparse(a20, col_id=502),
            "uprice_10186_sparse_a21": sparse(a21, col_id=503),
            "uprice_10186_sparse_a22": sparse(a22, col_id=501),
            "uprice_10186_sparse_a24": sparse(a24, col_id=503),
            "uprice_10186_sparse_a27": sparse(a27, col_id=503),
            "uprice_10186_sparse_c21": sparse(c21, col_id=509),
            "uprice_10186_sparse_d21": sparse(d21, col_id=512),
            "uprice_10186_sparse_e21": sparse(e21, col_id=515),
            "uprice_10186_sparse_g19": sparse(g19, col_id=519),
            "uprice_10186_sparse_g21": sparse(g21, col_id=521),
            "uprice_10186_sparse_h19": sparse(h19, col_id=522),
            "uprice_10186_sparse_h20": sparse(h20, col_id=523),
            "uprice_10186_sparse_h21": sparse(h21, col_id=524),
            "uprice_10186_sparse_n19": sparse(n19, col_id=540),
            "uprice_10186_sparse_seq_c8": sparse_seq(c8, col_id=508, fixed_length=50),
            "uprice_10186_sparse_seq_d7": sparse_seq(d7, col_id=510, fixed_length=50),
            "uprice_10186_sparse_seq_d8": sparse_seq(d8, col_id=511, fixed_length=50),
            "uprice_10186_sparse_seq_d9": sparse_seq(d9, col_id=512, fixed_length=50),
            "uprice_10186_sparse_seq_e9": sparse_seq(e9, col_id=515, fixed_length=50),
            "uprice_10186_sparse_seq_g7": sparse_seq(g7, col_id=519, fixed_length=50),
            "uprice_10186_sparse_seq_g8": sparse_seq(g8, col_id=520, fixed_length=50),
            "uprice_10186_sparse_seq_g9": sparse_seq(g9, col_id=521, fixed_length=50),
            "uprice_10186_sparse_seq_h9": sparse_seq(h9, col_id=524, fixed_length=50),
            "uprice_10186_sparse_seq_n7": sparse_seq(n7, col_id=540, fixed_length=50),
            "uprice_10186_sparse_seq_n8": sparse_seq(n8, col_id=541, fixed_length=50),
            "uprice_10186_dense_b13": b13,
            "uprice_10186_dense_c13": c13,
            "uprice_10186_dense_c18": c18,
            "uprice_10186_dense_d11": d11,
            "uprice_10186_dense_d15": d15,
            "uprice_10186_dense_d16": d16,
            "uprice_10186_dense_d17": d17,
            "uprice_10186_dense_d18": d18,
            "uprice_10186_dense_e11": e11,
            "uprice_10186_dense_e12": e12,
            "uprice_10186_dense_e16": e16,
            "uprice_10186_dense_e18": e18,
            "uprice_10186_dense_g15": g15,
            "uprice_10186_dense_g18": g18,
            "uprice_10186_dense_h10": h10,
            "uprice_10186_dense_h11": h11,
            "uprice_10186_dense_h12": h12,
            "uprice_10186_dense_h16": h16,
            "uprice_10186_dense_h17": h17,
            "uprice_10186_dense_h18": h18,
            "uprice_10186_dense_m10": m10,
            "uprice_10186_dense_m11": m11,
            "uprice_10186_dense_m12": m12,
            "uprice_10186_dense_n12": n12,
            "uprice_10186_dense_o10": o10,
            "uprice_10186_dense_o11": o11,
            "uprice_10186_dense_o14": o14,
            "uprice_10186_dense_o15": o15,
            "uprice_10186_dense_o16": o16,
            "uprice_10186_dense_o17": o17,
            "uprice_10186_dense_seq_d2": d2,
            "uprice_10186_dense_seq_d3": d3,
            "uprice_10186_dense_seq_e1": e1,
            "uprice_10186_dense_seq_e2": e2,
            "uprice_10186_dense_seq_e3": e3,
            "uprice_10186_dense_seq_g1": g1,
            "uprice_10186_dense_seq_g3": g3,
            "uprice_10186_dense_seq_h1": h1,
            "uprice_10186_dense_seq_h2": h2,
            "uprice_10186_dense_seq_h3": h3,
            "uprice_10186_dense_seq_i2": i2,
            "uprice_10186_dense_seq_m1": m1,
            "uprice_10186_dense_seq_m2": m2,
            "uprice_10186_dense_seq_m3": m3,
            "uprice_10186_dense_seq_n1": n1,
            "uprice_10186_dense_seq_n2": n2,
            "uprice_10186_dense_seq_n3": n3,
            "uprice_10186_dense_seq_o1": o1,
            "uprice_10186_dense_seq_o3": o3,

        }
    )
