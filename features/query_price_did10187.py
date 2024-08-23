from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryPrice import QueryPriceSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.query_process_info import QueryProcessInfoSchema
from schema.QueryAvgPrice import QueryAvgPriceSchema
from bucket import *

def create_query_price_feature(query_price: QueryPriceSchema,feedback:QueryFeedbackSchema,qp: QueryProcessInfoSchema, query_avg_price: QueryAvgPriceSchema,fe: FeatureExtract):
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
    tmp_list_4, tmp_list_7, tmp_list_10 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_4_, tmp_list_7_, tmp_list_10_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_4__, tmp_list_7__, tmp_list_10__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_4 = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_4.append(query_price.query_cat3_price_14.get(qp_cat3_uint32_list[i])))
    list_4_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_4_.append(segment(query_price.query_cat3_price_14.get(qp_cat3_uint32_list[i]),query_cat3_price_14_bucket,start=-1)))
    list_4__ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_4__.append(get_ratio_and_norm(query_price.query_cat3_price_14.get(qp_cat3_uint32_list[i]))))
    list_7 = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_7.append(query_price.query_cat3_price_30.get(qp_cat3_uint32_list[i])))
    list_7_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_7_.append(segment(query_price.query_cat3_price_30.get(qp_cat3_uint32_list[i]),query_cat3_price_30_bucket,start=-1)))
    list_7__ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_7__.append(get_ratio_and_norm(query_price.query_cat3_price_30.get(qp_cat3_uint32_list[i]))))
    list_10 = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_10.append(query_price.query_cat3_price_90.get(qp_cat3_uint32_list[i])))
    list_10_ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_10_.append(segment(query_price.query_cat3_price_90.get(qp_cat3_uint32_list[i]),query_cat3_price_90_bucket,start=-1)))
    list_10__ = loop(qp_cat3_uint32_list,lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),lambda i: tmp_list_10__.append(get_ratio_and_norm(query_price.query_cat3_price_90.get(qp_cat3_uint32_list[i]))))
    tmp_list_11, tmp_list_12, tmp_list_13 = F32List.variable(50) , F32List.variable(50), F32List.variable(50)
    tmp_list_11_, tmp_list_12_, tmp_list_13_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_11__, tmp_list_12__, tmp_list_13__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_11 = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_11.append(query_price.query_brand_price_14.get(qp_brandsn_uint64_list[i])))
    list_11_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_11_.append(segment(query_price.query_brand_price_14.get(qp_brandsn_uint64_list[i]),query_brand_price_14_bucket,start=-1)))
    list_11__ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_11__.append(get_ratio_and_norm(query_price.query_brand_price_14.get(qp_brandsn_uint64_list[i]))))
    list_12 = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_12.append(query_price.query_brand_price_30.get(qp_brandsn_uint64_list[i])))
    list_12_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_12_.append(segment(query_price.query_brand_price_30.get(qp_brandsn_uint64_list[i]),query_brand_price_30_bucket,start=-1)))
    list_12__ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_12__.append(get_ratio_and_norm(query_price.query_brand_price_30.get(qp_brandsn_uint64_list[i]))))
    list_13 = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_13.append(query_price.query_brand_price_90.get(qp_brandsn_uint64_list[i])))
    list_13_ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_13_.append(segment(query_price.query_brand_price_90.get(qp_brandsn_uint64_list[i]),query_brand_price_90_bucket,start=-1)))
    list_13__ = loop(qp_brandsn_uint64_list,lambda i: logical_and(i < 50, i < qp_brandsn_uint64_list.size()),lambda i: tmp_list_13__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_brandsn_uint64_list[i]))))
    tmp_list_14, tmp_list_15, tmp_list_16 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_14_, tmp_list_15_, tmp_list_16_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_14__, tmp_list_15__, tmp_list_16__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_14 = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_14.append(query_price.query_prop_price_14.get(qp_prop_string_list[i])))
    list_14_ = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_14_.append(segment(query_price.query_prop_price_14.get(qp_prop_string_list[i]),query_prop_price_14_bucket, start=-1)))
    list_14__ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_14__.append(get_ratio_and_norm(query_price.query_prop_price_14.get(qp_prop_string_list[i]))))
    list_15 = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_15.append(query_price.query_prop_price_30.get(qp_prop_string_list[i])))
    list_15_ = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_15_.append(segment(query_price.query_prop_price_30.get(qp_prop_string_list[i]),query_prop_price_30_bucket, start=-1)))
    list_15__ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_15__.append(get_ratio_and_norm(query_price.query_prop_price_30.get(qp_prop_string_list[i]))))
    list_16 = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_16.append(query_price.query_prop_price_90.get(qp_prop_string_list[i])))
    list_16_ = loop(qp_prop_string_list, lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_16_.append(segment(query_price.query_prop_price_90.get(qp_prop_string_list[i]),query_prop_price_90_bucket, start=-1)))
    list_16__ = loop(qp_prop_string_list,lambda i: logical_and(i < 50, i < qp_prop_string_list.size()),lambda i: tmp_list_16__.append(get_ratio_and_norm(query_price.query_prop_price_90.get(qp_prop_string_list[i]))))
    tmp_list_17, tmp_list_18, tmp_list_19 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_17_, tmp_list_18_, tmp_list_19_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_17__, tmp_list_18__, tmp_list_19__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_17 = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_17.append(query_price.query_seg_price_14.get(qp_seg_string_list[i])))
    list_17_ = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_17_.append(segment(query_price.query_seg_price_14.get(qp_seg_string_list[i]), query_seg_price_14_bucket,start=-1)))
    list_17__ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_17__.append(get_ratio_and_norm(query_price.query_seg_price_14.get(qp_seg_string_list[i]))))
    list_18 = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_18.append(query_price.query_seg_price_30.get(qp_seg_string_list[i])))
    list_18_ = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_18_.append(segment(query_price.query_seg_price_30.get(qp_seg_string_list[i]), query_seg_price_30_bucket,start=-1)))
    list_18__ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_18__.append(get_ratio_and_norm(query_price.query_seg_price_30.get(qp_seg_string_list[i]))))
    list_19 = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_19.append(query_price.query_seg_price_90.get(qp_seg_string_list[i])))
    list_19_ = loop(qp_seg_string_list, lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_19_.append(segment(query_price.query_seg_price_90.get(qp_seg_string_list[i]), query_seg_price_90_bucket,start=-1)))
    list_19__ = loop(qp_seg_string_list,lambda i: logical_and(i < 50, i < qp_seg_string_list.size()),lambda i: tmp_list_19__.append(get_ratio_and_norm(query_price.query_seg_price_90.get(qp_seg_string_list[i]))))
    tmp_list_20, tmp_list_21, tmp_list_22 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_20_, tmp_list_21_, tmp_list_22_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_20__, tmp_list_21__, tmp_list_22__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_20 = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_20.append(query_price.query_main_price_14.get(qp_main_string_list[i])))
    list_20_ = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_20_.append(segment(query_price.query_main_price_14.get(qp_main_string_list[i]), query_main_price_14_bucket,start=-1)))
    list_20__ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_20__.append(get_ratio_and_norm(query_price.query_main_price_14.get(qp_main_string_list[i]))))
    list_21 = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_21.append(query_price.query_main_price_30.get(qp_main_string_list[i])))
    list_21_ = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_21_.append(segment(query_price.query_main_price_30.get(qp_main_string_list[i]), query_main_price_30_bucket,start=-1)))
    list_21__ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_21__.append(get_ratio_and_norm(query_price.query_main_price_30.get(qp_main_string_list[i]))))
    list_22 = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_22.append(query_price.query_main_price_90.get(qp_main_string_list[i])))
    list_22_ = loop(qp_main_string_list, lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_22_.append(segment(query_price.query_main_price_90.get(qp_main_string_list[i]), query_main_price_90_bucket,start=-1)))
    list_22__ = loop(qp_main_string_list,lambda i: logical_and(i < 50, i < qp_main_string_list.size()),lambda i: tmp_list_22__.append(get_ratio_and_norm(query_price.query_main_price_90.get(qp_main_string_list[i]))))
    tmp_list_23, tmp_list_24, tmp_list_25 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_23_, tmp_list_24_, tmp_list_25_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_23__, tmp_list_24__, tmp_list_25__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_23 = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_23.append(query_price.query_ext_price_14.get(qp_ext_string_list[i])))
    list_23_ = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_23_.append(segment(query_price.query_ext_price_14.get(qp_ext_string_list[i]), query_ext_price_14_bucket,start=-1)))
    list_23__ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_23__.append(get_ratio_and_norm(query_price.query_ext_price_14.get(qp_ext_string_list[i]))))
    list_24 = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_24.append(query_price.query_ext_price_30.get(qp_ext_string_list[i])))
    list_24_ = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_24_.append(segment(query_price.query_ext_price_30.get(qp_ext_string_list[i]), query_ext_price_30_bucket,start=-1)))
    list_24__ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_24__.append(get_ratio_and_norm(query_price.query_ext_price_30.get(qp_ext_string_list[i]))))
    list_25 = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_25.append(query_price.query_ext_price_90.get(qp_ext_string_list[i])))
    list_25_ = loop(qp_ext_string_list, lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_25_.append(segment(query_price.query_ext_price_90.get(qp_ext_string_list[i]), query_ext_price_90_bucket,start=-1)))
    list_25__ = loop(qp_ext_string_list,lambda i: logical_and(i < 50, i < qp_ext_string_list.size()),lambda i: tmp_list_25__.append(get_ratio_and_norm(query_price.query_ext_price_90.get(qp_ext_string_list[i]))))
    tmp_list_26, tmp_list_27, tmp_list_28 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_26_, tmp_list_27_, tmp_list_28_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_26__, tmp_list_27__, tmp_list_28__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_26 = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_26.append(query_price.query_nerw_price_14.get(qp_nerw_string_list[i])))
    list_26_ = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_26_.append(segment(query_price.query_nerw_price_14.get(qp_nerw_string_list[i]), query_nerw_price_14_bucket,start=-1)))
    list_26__ = loop(qp_nerw_string_list,lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_26__.append(get_ratio_and_norm(query_price.query_nerw_price_14.get(qp_nerw_string_list[i]))))
    list_27 = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_27.append(query_price.query_nerw_price_30.get(qp_nerw_string_list[i])))
    list_27_ = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_27_.append(segment(query_price.query_nerw_price_30.get(qp_nerw_string_list[i]), query_nerw_price_30_bucket,start=-1)))
    list_27__ = loop(qp_nerw_string_list,lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_27__.append(get_ratio_and_norm(query_price.query_nerw_price_30.get(qp_nerw_string_list[i]))))
    list_28 = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_28.append(query_price.query_nerw_price_90.get(qp_nerw_string_list[i])))
    list_28_ = loop(qp_nerw_string_list, lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_28_.append(segment(query_price.query_nerw_price_90.get(qp_nerw_string_list[i]), query_nerw_price_90_bucket,start=-1)))
    list_28__ = loop(qp_nerw_string_list,lambda i: logical_and(i < 50, i < qp_nerw_string_list.size()),lambda i: tmp_list_28__.append(get_ratio_and_norm(query_price.query_nerw_price_90.get(qp_nerw_string_list[i]))))
    tmp_list_29, tmp_list_30, tmp_list_31 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_29_, tmp_list_30_, tmp_list_31_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_29__, tmp_list_30__, tmp_list_31__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_29 = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_29.append(query_price.query_nerm_price_14.get(qp_nerm_string_list[i])))
    list_29_ = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_29_.append(segment(query_price.query_nerm_price_14.get(qp_nerm_string_list[i]), query_nerm_price_14_bucket,start=-1)))
    list_29__ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_29__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_nerm_string_list[i]))))
    list_30 = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_30.append(query_price.query_nerm_price_30.get(qp_nerm_string_list[i])))
    list_30_ = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_30_.append(segment(query_price.query_nerm_price_30.get(qp_nerm_string_list[i]), query_nerm_price_30_bucket,start=-1)))
    list_30__ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_30__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_nerm_string_list[i]))))
    list_31 = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_31.append(query_price.query_nerm_price_90.get(qp_nerm_string_list[i])))
    list_31_ = loop(qp_nerm_string_list, lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_31_.append(segment(query_price.query_nerm_price_90.get(qp_nerm_string_list[i]), query_nerm_price_90_bucket,start=-1)))
    list_31__ = loop(qp_nerm_string_list,lambda i: logical_and(i < 50, i < qp_nerm_string_list.size()),lambda i: tmp_list_31__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_nerm_string_list[i]))))
    tmp_list_32, tmp_list_33, tmp_list_34 = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    tmp_list_32_, tmp_list_33_, tmp_list_34_ = I32List.variable(50), I32List.variable(50), I32List.variable(50)
    tmp_list_32__, tmp_list_33__, tmp_list_34__ = F32List.variable(50), F32List.variable(50), F32List.variable(50)
    list_32 = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_32.append(query_price.query_nerp_price_14.get(qp_nerp_string_list[i])))
    list_32_ = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_32_.append(segment(query_price.query_nerp_price_14.get(qp_nerp_string_list[i]), query_nerp_price_14_bucket,start=-1)))
    list_32__ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_32__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_nerp_string_list[i]))))
    list_33 = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_33.append(query_price.query_nerp_price_30.get(qp_nerp_string_list[i])))
    list_33_ = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_33_.append(segment(query_price.query_nerp_price_30.get(qp_nerp_string_list[i]), query_nerp_price_30_bucket,start=-1)))
    list_33__ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_33__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_nerp_string_list[i]))))
    list_34 = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_34.append(query_price.query_nerp_price_90.get(qp_nerp_string_list[i])))
    list_34_ = loop(qp_nerp_string_list, lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_34_.append(segment(query_price.query_nerp_price_90.get(qp_nerp_string_list[i]), query_nerp_price_90_bucket,start=-1)))
    list_34__ = loop(qp_nerp_string_list,lambda i: logical_and(i < 50, i < qp_nerp_string_list.size()),lambda i: tmp_list_34__.append(get_ratio_and_norm(query_price.query_brand_price_90.get(qp_nerp_string_list[i]))))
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
    fe.save_by_dict(
        {
            "10187_sparse_query_cat1_price_14": sparse(segment(float_2,query_cat1_price_14_bucket,start=-1), col_id=401,),
            "10187_dense_2": get_ratio_and_norm(float_2),
            "10187_sparse_query_cat2_price_14": sparse(segment(float_3,query_cat2_price_14_bucket,start=-1), col_id=402,),
            "10187_dense_3": get_ratio_and_norm(float_3),
            "10187_sparse_seq_query_cat3_price_14": sparse_seq(list_4[:50],col_id=403, fixed_length=50),
            "10187_sparse_seq_query_cat3_price_14_": sparse_seq(list_4_[:50], col_id=404, fixed_length=50),
            "10187_dense_seq_4": list_4__,
            "10187_sparse_query_cat1_price_30": sparse(segment(float_5,query_cat1_price_30_bucket,start=-1), col_id=405, ),
            "10187_dense_5": get_ratio_and_norm(float_5),
            "10187_sparse_query_cat2_price_30": sparse(segment(float_6,query_cat2_price_30_bucket,start=-1), col_id=406, ),
            "10187_dense_6": get_ratio_and_norm(float_6),
            "10187_sparse_seq_query_cat3_price_30": sparse_seq(list_7[:50], col_id=407, fixed_length=50),
            "10187_sparse_seq_query_cat3_price_30_": sparse_seq(list_7_[:50], col_id=408, fixed_length=50),
            "10187_dense_seq_7": list_7__,
            "10187_sparse_query_cat1_price_90": sparse(segment(float_8,query_cat1_price_90_bucket,start=-1), col_id=409, ),
            "10187_dense_8": get_ratio_and_norm(float_8),
            "10187_sparse_query_cat2_price_90": sparse(segment(float_9,query_cat2_price_90_bucket,start=-1), col_id=410, ),
            "10187_dense_9": get_ratio_and_norm(float_9),
            "10187_sparse_seq_query_cat3_price_90": sparse_seq(list_10[:50], col_id=411, fixed_length=50),
            "10187_sparse_seq_query_cat3_price_90_": sparse_seq(list_10_[:50], col_id=413, fixed_length=50),
            "10187_dense_seq_10": list_10__,
            "10187_sparse_seq_query_brand_price_14": sparse_seq(list_11[:50], col_id=414, fixed_length=50),
            "10187_sparse_seq_query_brand_price_30": sparse_seq(list_12[:50], col_id=415, fixed_length=50),
            "10187_sparse_seq_query_brand_price_90": sparse_seq(list_13[:50], col_id=416, fixed_length=50),
            "10187_sparse_seq_query_prop_price_14": sparse_seq(list_14[:50], col_id=417, fixed_length=50),
            "10187_sparse_seq_query_prop_price_30": sparse_seq(list_15[:50], col_id=418, fixed_length=50),
            "10187_sparse_seq_query_prop_price_90": sparse_seq(list_16[:50], col_id=419, fixed_length=50),
            "10187_sparse_seq_query_seg_price_14": sparse_seq(list_17[:50], col_id=420, fixed_length=50),
            "10187_sparse_seq_query_seg_price_30": sparse_seq(list_18[:50], col_id=421, fixed_length=50),
            "10187_sparse_seq_query_seg_price_90": sparse_seq(list_19[:50], col_id=422, fixed_length=50),
            "10187_sparse_seq_query_main_price_14": sparse_seq(list_20[:50], col_id=423, fixed_length=50),
            "10187_sparse_seq_query_main_price_30": sparse_seq(list_21[:50], col_id=424, fixed_length=50),
            "10187_sparse_seq_query_main_price_90": sparse_seq(list_22[:50], col_id=425, fixed_length=50),
            "10187_sparse_seq_query_ext_price_14": sparse_seq(list_23[:50], col_id=426, fixed_length=50),
            "10187_sparse_seq_query_ext_price_30": sparse_seq(list_24[:50], col_id=427, fixed_length=50),
            "10187_sparse_seq_query_ext_price_90": sparse_seq(list_25[:50], col_id=428, fixed_length=50),
            "10187_sparse_seq_query_nerw_price_14": sparse_seq(list_26[:50], col_id=429, fixed_length=50),
            "10187_sparse_seq_query_nerw_price_30": sparse_seq(list_27[:50], col_id=430, fixed_length=50),
            "10187_sparse_seq_query_nerw_price_90": sparse_seq(list_28[:50], col_id=431, fixed_length=50),
            "10187_sparse_seq_query_nerm_price_14": sparse_seq(list_29[:50], col_id=432, fixed_length=50),
            "10187_sparse_seq_query_nerm_price_30": sparse_seq(list_30[:50], col_id=433, fixed_length=50),
            "10187_sparse_seq_query_nerm_price_90": sparse_seq(list_31[:50], col_id=434, fixed_length=50),
            "10187_sparse_seq_query_nerp_price_14": sparse_seq(list_32[:50], col_id=435, fixed_length=50),
            "10187_sparse_seq_query_nerp_price_30": sparse_seq(list_33[:50], col_id=436, fixed_length=50),
            "10187_sparse_seq_query_nerp_price_90": sparse_seq(list_34[:50], col_id=437, fixed_length=50),
            "10187_sparse_seq_query_brand_price_14_": sparse_seq(list_11_[:50], col_id=438, fixed_length=50),
            "10187_sparse_seq_query_brand_price_30_": sparse_seq(list_12_[:50], col_id=439, fixed_length=50),
            "10187_sparse_seq_query_brand_price_90_": sparse_seq(list_13_[:50], col_id=440, fixed_length=50),
            "10187_sparse_seq_query_prop_price_14_": sparse_seq(list_14_[:50], col_id=441, fixed_length=50),
            "10187_sparse_seq_query_prop_price_30_": sparse_seq(list_15_[:50], col_id=442, fixed_length=50),
            "10187_sparse_seq_query_prop_price_90_": sparse_seq(list_16_[:50], col_id=443, fixed_length=50),
            "10187_sparse_seq_query_seg_price_14_": sparse_seq(list_17_[:50], col_id=444, fixed_length=50),
            "10187_sparse_seq_query_seg_price_30_": sparse_seq(list_18_[:50], col_id=445, fixed_length=50),
            "10187_sparse_seq_query_seg_price_90_": sparse_seq(list_19_[:50], col_id=446, fixed_length=50),
            "10187_sparse_seq_query_main_price_14_": sparse_seq(list_20_[:50], col_id=447, fixed_length=50),
            "10187_sparse_seq_query_main_price_30_": sparse_seq(list_21_[:50], col_id=448, fixed_length=50),
            "10187_sparse_seq_query_main_price_90_": sparse_seq(list_22_[:50], col_id=449, fixed_length=50),
            "10187_sparse_seq_query_ext_price_14_": sparse_seq(list_23_[:50], col_id=450, fixed_length=50),
            "10187_sparse_seq_query_ext_price_30_": sparse_seq(list_24_[:50], col_id=451, fixed_length=50),
            "10187_sparse_seq_query_ext_price_90_": sparse_seq(list_25_[:50], col_id=452, fixed_length=50),
            "10187_sparse_seq_query_nerw_price_14_": sparse_seq(list_26_[:50], col_id=453, fixed_length=50),
            "10187_sparse_seq_query_nerw_price_30_": sparse_seq(list_27_[:50], col_id=454, fixed_length=50),
            "10187_sparse_seq_query_nerw_price_90_": sparse_seq(list_28_[:50], col_id=455, fixed_length=50),
            "10187_sparse_seq_query_nerm_price_14_": sparse_seq(list_29_[:50], col_id=456, fixed_length=50),
            "10187_sparse_seq_query_nerm_price_30_": sparse_seq(list_30_[:50], col_id=457, fixed_length=50),
            "10187_sparse_seq_query_nerm_price_90_": sparse_seq(list_31_[:50], col_id=458, fixed_length=50),
            "10187_sparse_seq_query_nerp_price_14_": sparse_seq(list_32_[:50], col_id=459, fixed_length=50),
            "10187_sparse_seq_query_nerp_price_30_": sparse_seq(list_33_[:50], col_id=460, fixed_length=50),
            "10187_sparse_seq_query_nerp_price_90_": sparse_seq(list_34_[:50], col_id=461, fixed_length=50),
            "10187_dense_seq_11": list_11__,
            "10187_dense_seq_12": list_12__,
            "10187_dense_seq_13": list_13__,
            "10187_dense_seq_14": list_14__,
            "10187_dense_seq_15": list_15__,
            "10187_dense_seq_16": list_16__,
            "10187_dense_seq_17": list_17__,
            "10187_dense_seq_18": list_18__,
            "10187_dense_seq_19": list_19__,
            "10187_dense_seq_20": list_20__,
            "10187_dense_seq_21": list_21__,
            "10187_dense_seq_22": list_22__,
            "10187_dense_seq_23": list_23__,
            "10187_dense_seq_24": list_24__,
            "10187_dense_seq_25": list_25__,
            "10187_dense_seq_26": list_26__,
            "10187_dense_seq_27": list_27__,
            "10187_dense_seq_28": list_27__,
            "10187_dense_seq_29": list_29__,
            "10187_dense_seq_30": list_30__,
            "10187_dense_seq_31": list_31__,
            "10187_dense_seq_32": list_32__,
            "10187_dense_seq_33": list_33__,
            "10187_dense_seq_34": list_34__,
            "10187_sparse_qf_cat2_14": sparse(segment(float_35, qf_cat2_14_bucket, start=-1),col_id=462, ),
            "10187_dense_35": get_ratio_and_norm(float_35),
            "10187_sparse_qf_cat2_30": sparse(segment(float_36, qf_cat2_30_bucket, start=-1),col_id=463, ),
            "10187_dense_36": get_ratio_and_norm(float_36),
            "10187_sparse_qf_cat2_90": sparse(segment(float_37, qf_cat2_90_bucket, start=-1),col_id=464, ),
            "10187_dense_37": get_ratio_and_norm(float_37),
            "10187_sparse_qf_cat3_14": sparse(segment(float_38, qf_cat3_14_bucket, start=-1),col_id=465, ),
            "10187_dense_38": get_ratio_and_norm(float_38),
            "10187_sparse_qf_cat3_30": sparse(segment(float_39, qf_cat3_30_bucket, start=-1),col_id=466, ),
            "10187_dense_39": get_ratio_and_norm(float_39),
            "10187_sparse_qf_cat3_90": sparse(segment(float_40, qf_cat3_90_bucket, start=-1),col_id=467, ),
            "10187_dense_40": get_ratio_and_norm(float_40),
            "10187_sparse_qf_brand_14": sparse(segment(float_41, qf_brand_14_bucket, start=-1),col_id=468, ),
            "10187_dense_41": get_ratio_and_norm(float_41),
            "10187_sparse_qf_brand_30": sparse(segment(float_42, qf_brand_30_bucket, start=-1),col_id=469, ),
            "10187_dense_42": get_ratio_and_norm(float_42),
            "10187_sparse_qf_brand_90": sparse(segment(float_43, qf_brand_90_bucket, start=-1),col_id=470, ),
            "10187_dense_43": get_ratio_and_norm(float_43),

        }
    )
