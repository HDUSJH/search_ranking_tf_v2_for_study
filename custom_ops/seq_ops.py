import os
import sys
from typing import Any, Callable, Type, Union
from fepie.frontend.ast.repeated import BoolList
from fepie.frontend.api import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.entity import *
from enum import Enum
# from fepie.frontend.ast.primitive import PrimitiveVar
from fepie.frontend.ast.entity import PBMessage
from enum import Enum
from custom_ops.price_utils import *
# ItemInfoTest相比item_info字段更丰富
from schema.item_info import ItemInfo
from schema.ItemEntitySearch import ItemSchema
from fepie.frontend.ast.repeated import MessageList, TupleList
from fepie.frontend.ast.repeated import MessageList
from schema.QueryAvgPrice import QueryAvgPriceSchema


sys.path.append(os.path.dirname(sys.path[0]))

ts_gap_buckects = [0, 10, 20, 40, 80, 160, 320, 640,1280, 2560, 5120, 10240, 20480, 40960, 81920, 163840,
                    245760, 368640, 552960,829440, 1244160, 1866240, 2799360, 4199040, 6298560,9447840, 14171760, 21257640]
query_quantile_50_bucket = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8,
                            1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3.0]



class FiledIndex(Enum):
    goods_id = 0
    spu_id = 1
    ct3_id = 2
    ct2_id = 3
    brand_id = 4
    timestamp = 5
    gender_label = 6
    brand_sn = 7
    stay_time = 8
    price = 9
    limited_price = 10
    session_id = 11
    pre_price = 12
    real_hand_price = 13
    auto_reserve_status = 14
    fake_cart = 15
    page_id = 16
    module_id = 17
    xxhash64_mid = 18
    image_id = 19
    cls = 20
    model_pic = 21
    cls_angle = 22
    bg_color = 23
    face_feature = 24
    body_feature = 25
    scene_feature = 26
    color_feature = 27
    ocrhottext_feature = 28
    pagetype = 29

def combine_rt_and_long_seq(
        user_rt_seq: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
        user_seq: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
        ts_now: UI64,
        seq_len: int):

    TupleType = Tuple[UI64,UI64,UI32,UI32,UI32,UI64,String,UI32,UI32,F32,F32,String,F32,F32,UI32,UI32,UI32,UI32,UI64,
    String,String,String,String,String,String,String,String,String,String,UI32]
    merged_seq = TupleList[TupleType].variable()


    timestamp_48h_ago = ts_now - 3600 * 48  * 1000
    # timestamp_730d_ago = ts_now - 86400 * 730 * 1000
    timestamp_730d_ago = ts_now - 86400 * 365 * 1000
    count = UI32.variable(0)
    last_ts = UI64.variable(17110881040 * 1000)


    """
    1. 先取 user_rt_seq 中 48h 内的，最多 seq_len 个
    2. 再取 user_seq 中 730d 内的，最多 seq_len 个
    """
    merged_seq, last_ts, count = loop(
        user_rt_seq,
        lambda i: logical_all(i < user_rt_seq.size(), count < seq_len, user_rt_seq[i].timestamp * 1000 > timestamp_48h_ago, user_rt_seq[i].price>0),
        lambda i: (
            merged_seq.append(TupleType.make_tuple(user_rt_seq[i].goods_id,user_rt_seq[i].spu_id,user_rt_seq[i].ct3_id,
                                                   user_rt_seq[i].ct2_id,user_rt_seq[i].brand_id,user_rt_seq[i].timestamp * 1000,# 与曝光序列时间戳单位对齐
                                                   user_rt_seq[i].gender_label,user_rt_seq[i].brand_sn,user_rt_seq[i].stay_time,
                                                   user_rt_seq[i].price,user_rt_seq[i].limited_price,user_rt_seq[i].session_id,
                                                   user_rt_seq[i].pre_price,user_rt_seq[i].real_hand_price,user_rt_seq[i].auto_reserve_status,
                                                   user_rt_seq[i].fake_cart,user_rt_seq[i].page_id,user_rt_seq[i].module_id,
                                                   user_rt_seq[i].xxhash64_mid,user_rt_seq[i].image_id,user_rt_seq[i].cls,
                                                   user_rt_seq[i].model_pic,user_rt_seq[i].cls_angle,user_rt_seq[i].bg_color,
                                                   user_rt_seq[i].face_feature,user_rt_seq[i].body_feature,user_rt_seq[i].scene_feature,
                                                   user_rt_seq[i].color_feature,user_rt_seq[i].ocrhottext_feature,
                                                   user_rt_seq[i].pagetype
                                                    )),
            last_ts.set(user_rt_seq[i].timestamp * 1000),
            accumulate(count)
        )
    )

    merged_seq, count = loop(
        user_seq,
        # lambda i: logical_all(i < user_seq.size(), count < seq_len, user_seq[i].timestamp * 1000 > timestamp_730d_ago,user_rt_seq[i].price>0),
        lambda i: logical_all(i < user_seq.size(), count < seq_len, user_seq[i].timestamp * 1000 > timestamp_730d_ago,user_seq[i].price > 0),

        lambda i: cond(
            user_seq[i].timestamp * 1000 < last_ts,
            cond_true=lambda: (
                merged_seq.append(
                    TupleType.make_tuple(user_seq[i].goods_id, user_seq[i].spu_id, user_seq[i].ct3_id,
                                         user_seq[i].ct2_id, user_seq[i].brand_id, user_seq[i].timestamp * 1000,
                                         user_seq[i].gender_label, user_seq[i].brand_sn, user_seq[i].stay_time,
                                         user_seq[i].price, user_seq[i].limited_price, user_seq[i].session_id,
                                         user_seq[i].pre_price, user_seq[i].real_hand_price,
                                         user_seq[i].auto_reserve_status,
                                         user_seq[i].fake_cart, user_seq[i].page_id, user_seq[i].module_id,
                                         user_seq[i].xxhash64_mid, user_seq[i].image_id, user_seq[i].cls,
                                         user_seq[i].model_pic, user_seq[i].cls_angle, user_seq[i].bg_color,
                                         user_seq[i].face_feature, user_seq[i].body_feature,
                                         user_seq[i].scene_feature,
                                         user_seq[i].color_feature, user_seq[i].ocrhottext_feature,
                                         user_seq[i].pagetype
                                         )),
                accumulate(count)
            ),
        )
    )

    return merged_seq


def get_seq_side_info(user_seq: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField], ts_now: UI64):
    ct3_list = UI32List.variable()
    ct2_list = UI32List.variable()
    brand_list = UI32List.variable()
    ts_gap_list = UI64List.variable()
    od_list = UI32List.variable()
    price_list = F32List.variable()
    pagetype_list = UI32List.variable()
    count = UI32.variable(0)
    last_ts = UI64.variable(0)
    (ct2_list, ct3_list, brand_list, ts_gap_list, od_list, pagetype_list, price_list) = loop(
        user_seq,
        lambda i: logical_all(i < user_seq.size()),
        lambda i: (
            ct3_list.append(user_seq[i][FiledIndex.ct3_id.value]),
            ct2_list.append(user_seq[i][FiledIndex.ct2_id.value]),
            brand_list.append(user_seq[i][FiledIndex.brand_id.value]),
            ts_gap_list.append(ts_now - user_seq[i][FiledIndex.timestamp.value]),
            od_list.append(count),
            pagetype_list.append(user_seq[i][FiledIndex.pagetype.value]),
            # accumulate(count),
            # last_ts.set(user_seq[i][FiledIndex.timestamp.value]),
            price_list.append(user_seq[i][FiledIndex.price.value])
        )
    )
    return (ct2_list,ct3_list,brand_list,ts_gap_list,od_list,pagetype_list,price_list)

def get_max_min_avg_in_bucket(seq_1:Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],query_quantile_50):
    price_max = max_value(seq_1, F32.variable(0.0))/query_quantile_50
    price_min = min_value(seq_1, F32.variable(0.0))/query_quantile_50
    price_mean = mean(seq_1)/query_quantile_50
    a1 = sparse(price_max,706)
    a2 = sparse(price_min,706)
    a3 = sparse(price_mean,706)

    return a1,a2,a3

def norm_ratio(
    list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    res_type: Type,
    fenmu: int = 100
)-> List:
    res = res_type.variable()
    res: res_type=loop(
            list,
            lambda i: i< list.size(),
            lambda i: cond(list[i]>0,
                    cond_true = lambda: res.append(list[i]/fenmu),
                      ),)
    return res
def get_price_query_quantile_50_bucket_back(query_avg_price,click_price_list,add_price_list,order_price_list,like_price_list,switch_price_list,clicka_price_list,clickl_price_list,clickc_price_list,clicks_price_list,find_price_list):

    a1 = sparse_seq(norm_ratio(click_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a2 = sparse_seq(norm_ratio(add_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a3 = sparse_seq(norm_ratio(order_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a4 = sparse_seq(norm_ratio(like_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a5 = sparse_seq(norm_ratio(switch_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a6 = sparse_seq(norm_ratio(clicka_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a7 = sparse_seq(norm_ratio(clickl_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a8 = sparse_seq(norm_ratio(clickc_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a9 = sparse_seq(norm_ratio(clicks_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))
    a10 = sparse_seq(norm_ratio(find_price_list,F32List,query_avg_price.query_quantile_50),706,fixed_length=200,field_func=lambda x: segment(x, query_quantile_50_bucket))

    return a1,a2,a3,a4,a5,a6,a7,a8,a9,a10
def get_price_query_quantile_50_bucket(query_avg_price,click_price_list,add_price_list,order_price_list,like_price_list,switch_price_list,clicka_price_list,clickl_price_list,clickc_price_list,clicks_price_list,find_price_list):
    fenmu = query_avg_price.query_quantile_50
    a1 = sparse_seq(click_price_list,701,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a2 = sparse_seq(add_price_list,702,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a3 = sparse_seq(order_price_list,703,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a4 = sparse_seq(like_price_list,704,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a5 = sparse_seq(switch_price_list,705,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a6 = sparse_seq(clicka_price_list,706,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a7 = sparse_seq(clickl_price_list,707,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a8 = sparse_seq(clickc_price_list,708,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a9 = sparse_seq(clicks_price_list,709,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    a10 = sparse_seq(find_price_list,710,fixed_length=200,field_func=lambda x: segment(x/fenmu, query_quantile_50_bucket))
    # 求统计值
    sparse_a1_max = sparse(max_value(click_price_list,999999.9),701)
    sparse_a1_min = sparse(min_value(click_price_list,0.0), 701)
    sparse_a1_avg = sparse(mean(click_price_list), 701)
    sparse_a2_max = sparse(max_value(add_price_list,999999.9),702)
    sparse_a2_min = sparse(min_value(add_price_list,0.0), 702)
    sparse_a2_avg = sparse(mean(add_price_list), 702)
    sparse_a3_max = sparse(max_value(order_price_list,999999.9),703)
    sparse_a3_min = sparse(min_value(order_price_list,0.0), 703)
    sparse_a3_avg = sparse( mean(order_price_list), 703)
    sparse_a4_max = sparse(max_value(like_price_list,999999.9),704)
    sparse_a4_min = sparse(min_value(like_price_list,0.0), 704)
    sparse_a4_avg = sparse(mean(like_price_list), 704)
    sparse_a5_max = sparse( max_value(switch_price_list,999999.9),705)
    sparse_a5_min = sparse(min_value(switch_price_list,0.0), 705)
    sparse_a5_avg = sparse(mean(switch_price_list), 705)
    sparse_a6_max = sparse(max_value(clicka_price_list,999999.9),706)
    sparse_a6_min = sparse(min_value(clicka_price_list,0.0), 706)
    sparse_a6_avg = sparse( mean(clicka_price_list), 706)
    sparse_a7_max = sparse(max_value(clickl_price_list,999999.9),707)
    sparse_a7_min = sparse( min_value(clickl_price_list,0.0), 707)
    sparse_a7_avg = sparse(mean(clickl_price_list), 707)
    sparse_a8_max = sparse(max_value(clickc_price_list,999999.9),708)
    sparse_a8_min = sparse(min_value(clickc_price_list,0.0), 708)
    sparse_a8_avg = sparse(mean(clickc_price_list), 708)
    sparse_a9_max = sparse(max_value(clicks_price_list,999999.9),709)
    sparse_a9_min = sparse(min_value(clicks_price_list,0.0), 709)
    sparse_a9_avg = sparse(mean(clicks_price_list), 709)
    sparse_a10_max = sparse(max_value(find_price_list,999999.9),710)
    sparse_a10_min = sparse(min_value(find_price_list,0.0), 710)
    sparse_a10_avg = sparse(mean(find_price_list), 710)

    return a1,a2,a3,a4,a5,a6,a7,a8,a9,a10,sparse_a1_max,sparse_a1_min,sparse_a1_avg,sparse_a2_max,sparse_a2_min,sparse_a2_avg,sparse_a3_max,sparse_a3_min,sparse_a3_avg \
           ,sparse_a4_max,sparse_a4_min,sparse_a4_avg,sparse_a5_max,sparse_a5_min,sparse_a5_avg,sparse_a6_max,sparse_a6_min,sparse_a6_avg,sparse_a7_max,sparse_a7_min,sparse_a7_avg \
           ,sparse_a8_max,sparse_a8_min,sparse_a8_avg,sparse_a9_max,sparse_a9_min,sparse_a9_avg,sparse_a10_max,sparse_a10_min,sparse_a10_avg
def get_price_query_quantile_bucket(query_avg_price,click_price_list,add_price_list,order_price_list,like_price_list,switch_price_list,clicka_price_list,clickl_price_list,clickc_price_list,clicks_price_list,find_price_list):
    # query_quantile_bucket = UI32List.variable([10,20,30,40])
    # query_quantile_bucket = F32List.variable([query_avg_price.query_quantile_10,query_avg_price.query_quantile_25,query_avg_price.query_quantile_50,query_avg_price.query_quantile_75,query_avg_price.query_quantile_90])
    query_quantile_bucket = F32List.variable()
    query_quantile_bucket = query_quantile_bucket.append(query_avg_price.query_quantile_10)
    query_quantile_bucket = query_quantile_bucket.append(query_avg_price.query_quantile_25)
    query_quantile_bucket = query_quantile_bucket.append(query_avg_price.query_quantile_50)
    query_quantile_bucket = query_quantile_bucket.append(query_avg_price.query_quantile_75)
    query_quantile_bucket = query_quantile_bucket.append(query_avg_price.query_quantile_90)

    a1 = get_price_level_list(query_quantile_bucket, click_price_list)
    a2 = get_price_level_list(query_quantile_bucket, add_price_list)
    a3 = get_price_level_list(query_quantile_bucket, order_price_list)
    a4 = get_price_level_list(query_quantile_bucket, like_price_list)
    a5 = get_price_level_list(query_quantile_bucket, switch_price_list)
    a6 = get_price_level_list(query_quantile_bucket, clicka_price_list)
    a7 = get_price_level_list(query_quantile_bucket, clickl_price_list)
    a8 = get_price_level_list(query_quantile_bucket, clickc_price_list)
    a9 = get_price_level_list(query_quantile_bucket, clicks_price_list)
    a10 = get_price_level_list(query_quantile_bucket, find_price_list)
    # 求统计值
    sparse_a1_max = sparse(max_value(a1,999999),711)
    sparse_a1_min = sparse(min_value(a1,0), 711)
    sparse_a1_avg = sparse(mean(a1), 711)
    sparse_a2_max = sparse(max_value(a2,999999),712)
    sparse_a2_min = sparse(min_value(a2,0), 712)
    sparse_a2_avg = sparse(mean(a2), 712)
    sparse_a3_max = sparse(max_value(a3,999999),713)
    sparse_a3_min = sparse(min_value(a3,0), 713)
    sparse_a3_avg = sparse(mean(a3), 713)
    sparse_a4_max = sparse(max_value(a4,999999),714)
    sparse_a4_min = sparse(min_value(a4,0), 714)
    sparse_a4_avg = sparse(mean(a4), 714)
    sparse_a5_max = sparse(max_value(a5,999999),715)
    sparse_a5_min = sparse(min_value(a5,0), 715)
    sparse_a5_avg = sparse(mean(a5), 715)
    sparse_a6_max = sparse(max_value(a6,999999),716)
    sparse_a6_min = sparse(min_value(a6,0), 716)
    sparse_a6_avg = sparse(mean(a6), 716)
    sparse_a7_max = sparse(max_value(a7,999999),717)
    sparse_a7_min = sparse(min_value(a7,0), 717)
    sparse_a7_avg = sparse(mean(a7), 717)
    sparse_a8_max = sparse(max_value(a8,999999),718)
    sparse_a8_min = sparse(min_value(a8,0), 718)
    sparse_a8_avg = sparse(mean(a8), 718)
    sparse_a9_max = sparse(max_value(a9,999999),719)
    sparse_a9_min = sparse(min_value(a9,0), 719)
    sparse_a9_avg = sparse(mean(a9), 719)
    sparse_a10_max = sparse(max_value(a10,999999),720)
    sparse_a10_min = sparse(min_value(a10,0), 720)
    sparse_a10_avg = sparse(mean(a10), 720)

    a1s = sparse_seq(a1, 711, fixed_length=200)
    a2s = sparse_seq(a2, 712, fixed_length=200)
    a3s = sparse_seq(a3, 713, fixed_length=200)
    a4s = sparse_seq(a4, 714, fixed_length=200)
    a5s = sparse_seq(a5, 715, fixed_length=200)
    a6s = sparse_seq(a6, 716, fixed_length=200)
    a7s = sparse_seq(a7, 717, fixed_length=200)
    a8s = sparse_seq(a8, 718, fixed_length=200)
    a9s = sparse_seq(a9, 719, fixed_length=200)
    a10s = sparse_seq(a10, 720, fixed_length=200)
    return a1s,a2s,a3s,a4s,a5s,a6s,a7s,a8s,a9s,a10s,sparse_a1_max,sparse_a1_min,sparse_a1_avg,sparse_a2_max,sparse_a2_min,sparse_a2_avg,sparse_a3_max,sparse_a3_min,sparse_a3_avg \
           ,sparse_a4_max,sparse_a4_min,sparse_a4_avg,sparse_a5_max,sparse_a5_min,sparse_a5_avg,sparse_a6_max,sparse_a6_min,sparse_a6_avg,sparse_a7_max,sparse_a7_min,sparse_a7_avg \
           ,sparse_a8_max,sparse_a8_min,sparse_a8_avg,sparse_a9_max,sparse_a9_min,sparse_a9_avg,sparse_a10_max,sparse_a10_min,sparse_a10_avg

def get_hardsearch_seq_from_ct2(seq,target_info,fix_length):
    count = UI32.variable(0)
    ct2_list = UI32List.variable()
    ct3_list = UI32List.variable()
    brand_list = UI32List.variable()
    ts_list = UI64List.variable()
    od_list = UI32List.variable()
    page_type_list = UI32List.variable()
    price_list = F32List.variable()
    last_ts = UI64.variable(0)

    (count,ct2_list,ct3_list,brand_list,ts_list,od_list,page_type_list,price_list,last_ts)= loop(
        seq,
        lambda i:i<seq.size(),
        lambda i:(
            cond(
                # qp_cat2_int32=qp.query_proc_intent.cate2
                # qp_cat3_int32_list = qp.query_process_result.cat3
                seq[i][FiledIndex.ct2_id.value] == target_info,
                # match_in(seq[i][FiledIndex.ct2_id.value],target_info)>0,
                cond_true=lambda :(
                    accumulate(count),
                    ct2_list.append(seq[i][FiledIndex.ct2_id.value]),
                    ct3_list.append(seq[i][FiledIndex.ct3_id.value]),
                    brand_list.append(seq[i][FiledIndex.brand_id.value]),
                    ts_list.append(seq[i][FiledIndex.timestamp.value]),
                    od_list.append(count),
                    page_type_list.append(seq[i][FiledIndex.pagetype.value]),
                    price_list.append(seq[i][FiledIndex.price.value]),
                    last_ts.set(seq[i][FiledIndex.timestamp.value])
                )
            )
        )
    )
    # return (ct2_list,ct3_list,brand_list, ts_list, od_list, page_type_list,price_list)
    return (ct2_list[:fix_length],ct3_list[:fix_length],brand_list[:fix_length], ts_list[:fix_length], od_list[:fix_length], page_type_list[:fix_length],price_list[:fix_length])


def get_hardsearch_seq_from_qfbrand(seq,target_info,fix_length):
    count = UI32.variable(0)
    ct2_list = UI32List.variable()
    ct3_list = UI32List.variable()
    brand_list = UI32List.variable()
    ts_list = UI64List.variable()
    od_list = UI32List.variable()
    page_type_list = UI32List.variable()
    price_list = F32List.variable()
    last_ts = UI64.variable(0)

    (count,ct2_list,ct3_list,brand_list,ts_list,od_list,page_type_list,price_list,last_ts)= loop(
        seq,
        lambda i:i<seq.size(),
        lambda i:(
            cond(
                seq[i][FiledIndex.brand_id.value] == target_info,
                cond_true=lambda :(
                    accumulate(count),
                    ct2_list.append(seq[i][FiledIndex.ct2_id.value]),
                    ct3_list.append(seq[i][FiledIndex.ct3_id.value]),
                    brand_list.append(seq[i][FiledIndex.brand_id.value]),
                    ts_list.append(seq[i][FiledIndex.timestamp.value]),
                    od_list.append(count),
                    page_type_list.append(seq[i][FiledIndex.pagetype.value]),
                    price_list.append(seq[i][FiledIndex.price.value]),
                    last_ts.set(seq[i][FiledIndex.timestamp.value])
                )
            )
        )
    )
    # return (ct2_list,ct3_list,brand_list, ts_list, od_list, page_type_list,price_list)
    return (ct2_list[:fix_length],ct3_list[:fix_length],brand_list[:fix_length], ts_list[:fix_length], od_list[:fix_length], page_type_list[:fix_length],price_list[:fix_length])

def get_hardsearch_seq_from_brandlist(seq,target_info,fix_length):
    count = UI32.variable(0)
    ct2_list = UI32List.variable()
    ct3_list = UI32List.variable()
    brand_list = UI32List.variable()
    ts_list = UI64List.variable()
    od_list = UI32List.variable()
    page_type_list = UI32List.variable()
    price_list = F32List.variable()
    last_ts = UI64.variable(0)

    (count,ct2_list,ct3_list,brand_list,ts_list,od_list,page_type_list,price_list,last_ts)= loop(
        seq,
        lambda i:i<seq.size(),
        lambda i:(
            cond(
                match_in(seq[i][FiledIndex.brand_id.value],target_info)>0,
                cond_true=lambda :(
                    accumulate(count),
                    ct2_list.append(seq[i][FiledIndex.ct2_id.value]),
                    ct3_list.append(seq[i][FiledIndex.ct3_id.value]),
                    brand_list.append(seq[i][FiledIndex.brand_id.value]),
                    ts_list.append(seq[i][FiledIndex.timestamp.value]),
                    od_list.append(count),
                    page_type_list.append(seq[i][FiledIndex.pagetype.value]),
                    price_list.append(seq[i][FiledIndex.price.value]),
                    last_ts.set(seq[i][FiledIndex.timestamp.value])
                )
            )
        )
    )
    # return (ct2_list,ct3_list,brand_list, ts_list, od_list, page_type_list,price_list)
    return (ct2_list[:fix_length],ct3_list[:fix_length],brand_list[:fix_length], ts_list[:fix_length], od_list[:fix_length], page_type_list[:fix_length],price_list[:fix_length])

def get_hardsearch_seq_from_ct3list(seq,target_info,fix_length):
    count = UI32.variable(0)
    ct2_list = UI32List.variable()
    ct3_list = UI32List.variable()
    brand_list = UI32List.variable()
    ts_list = UI64List.variable()
    od_list = UI32List.variable()
    page_type_list = UI32List.variable()
    price_list = F32List.variable()
    last_ts = UI64.variable(0)

    (count,ct2_list,ct3_list,brand_list,ts_list,od_list,page_type_list,price_list,last_ts)= loop(
        seq,
        lambda i:i<seq.size(),
        lambda i:(
            cond(
                match_in(seq[i][FiledIndex.ct3_id.value],target_info)>0,
                cond_true=lambda :(
                    accumulate(count),
                    ct2_list.append(seq[i][FiledIndex.ct2_id.value]),
                    ct3_list.append(seq[i][FiledIndex.ct3_id.value]),
                    brand_list.append(seq[i][FiledIndex.brand_id.value]),
                    ts_list.append(seq[i][FiledIndex.timestamp.value]),
                    od_list.append(count),
                    page_type_list.append(seq[i][FiledIndex.pagetype.value]),
                    price_list.append(seq[i][FiledIndex.price.value]),
                    last_ts.set(seq[i][FiledIndex.timestamp.value])
                )
            )
        )
    )
    # return (ct2_list,ct3_list,brand_list, ts_list, od_list, page_type_list,price_list)
    return (ct2_list[:fix_length],ct3_list[:fix_length],brand_list[:fix_length], ts_list[:fix_length], od_list[:fix_length], page_type_list[:fix_length],price_list[:fix_length])

def get_hardsearch_seq_from_qfct3(seq,target_info,fix_length):
    count = UI32.variable(0)
    ct2_list = UI32List.variable()
    ct3_list = UI32List.variable()
    brand_list = UI32List.variable()
    ts_list = UI64List.variable()
    od_list = UI32List.variable()
    page_type_list = UI32List.variable()
    price_list = F32List.variable()
    last_ts = UI64.variable(0)

    (count,ct2_list,ct3_list,brand_list,ts_list,od_list,page_type_list,price_list,last_ts)= loop(
        seq,
        lambda i:i<seq.size(),
        lambda i:(
            cond(
                seq[i][FiledIndex.brand_id.value] == target_info,
                cond_true=lambda :(
                    accumulate(count),
                    ct2_list.append(seq[i][FiledIndex.ct2_id.value]),
                    ct3_list.append(seq[i][FiledIndex.ct3_id.value]),
                    brand_list.append(seq[i][FiledIndex.brand_id.value]),
                    ts_list.append(seq[i][FiledIndex.timestamp.value]),
                    od_list.append(count),
                    page_type_list.append(seq[i][FiledIndex.pagetype.value]),
                    price_list.append(seq[i][FiledIndex.price.value]),
                    last_ts.set(seq[i][FiledIndex.timestamp.value])
                )
            )
        )
    )
    # return (ct2_list,ct3_list,brand_list, ts_list, od_list, page_type_list,price_list)
    return (ct2_list[:fix_length],ct3_list[:fix_length],brand_list[:fix_length], ts_list[:fix_length], od_list[:fix_length], page_type_list[:fix_length],price_list[:fix_length])
