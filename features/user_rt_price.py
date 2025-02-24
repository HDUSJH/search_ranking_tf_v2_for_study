import os
import sys
from fepie.frontend.api import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.save import FeatureExtract
from typing import Callable, Type, Union
from fepie.frontend.ast.entity import PBMapField, PBRepeatedPrimitiveField, PBRepeatedNestedField
#
from schema.ItemEntitySearch import ItemSchema
from schema.UserEntity import UserSchema
from schema.context import ContextSchema
from schema.ItemRT import ItemRTSchema
from schema.userRT import UserRTSchema

def get_raw_seq_withou_return_goods_v4(
    seq_1: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    reject_goods_set: Union[Set, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    timestamp: Union[PrimitiveVar, str, int, float],
    field_func1: Callable,
    field_func2: Callable,
    field_func3: Callable,
    res_type: Type,
) -> List:
    res = res_type.variable()
    res: res_type = loop(seq_1,
            lambda i: i < seq_1.size(),
            lambda i:cond(logical_and(logical_not(reject_goods_set.contain(field_func1(seq_1[i]))), field_func3(seq_1[i]) < timestamp),
                  cond_true = lambda: res.append(field_func2(seq_1[i])),),
    )
    return res

def fetch_list_within_time(
    context_time: Union[PrimitiveVar, str, int, float],
    duration: Union[PrimitiveVar, str, int, float],
    list_1: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    list_2: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    res_type: Type
) -> Set:
    ## 根据 duration（单位：秒）来卡序列长度，返回序列的元素做hash
    res = res_type.variable(size=-1)
    res: res_type = loop(list_1,lambda i: logical_and(i < list_1.size(), list_2[i]+duration >= context_time),
        lambda i: cond(list_2[i]<context_time, cond_true = lambda: res.append(list_1[i])),
    )
    return res

def get_ratio_and_norm_user(input):
    if input < 0.01:
        return 0.0
    else:
        tmp = input/109.77
        res = truncate(tmp,0.1,6)
        return res

def create_user_rt_price(user: UserSchema,user_10061: UserSchema,user_rt: UserRTSchema,context: ContextSchema,fe: FeatureExtract):
    # user_rt.user_click_item 点击序列
    # user_rt.user_like_item  收藏序列
    # user_rt.user_add_cart_item 加购序列
    # user_rt.user_like_brand 品牌偏好序列
    # user_rt.user_like_ct3 三级品类偏好序列
    # user_rt.user_order_item_v2 成交序列
    now_time = context.timestamp
    reject_goods_set = fetch_set(user.seq_return, lambda x: x.goods_id, UI64Set)
    rt_click_timestamp_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.timestamp, UI64List)
    last_rt_click_timestamp = rt_click_timestamp_list.get_by_index(-1, 9999999999)
    rt_addcart_timestamp_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.timestamp, UI64List)
    last_rt_addcart_timestamp = rt_addcart_timestamp_list.get_by_index(-1, 9999999999)
    click_timestamp_list = get_raw_seq_withou_return_goods_v4(user_10061.seq_click_v2, reject_goods_set, last_rt_click_timestamp, field_func1=lambda x: x.goods_id, field_func2=lambda x: x.timestamp, field_func3=lambda x: x.timestamp, res_type=UI64List)
    addcart_timestamp_list = get_raw_seq_withou_return_goods_v4(user_10061.seq_cart_v2, reject_goods_set, last_rt_addcart_timestamp, field_func1=lambda x: x.goods_id, field_func2=lambda x: x.timestamp, field_func3=lambda x: x.timestamp, res_type=UI64List)
    #实时的点击商品的实时价格序列
    click_price_list = get_raw_seq_withou_return_goods_v4(user_10061.seq_click_v2, reject_goods_set, last_rt_click_timestamp, field_func1=lambda x: x.goods_id, field_func2=lambda x: x.real_hand_price, field_func3=lambda x: x.timestamp, res_type=F32List)
    #实时的加购商品的实时价格序列
    addcart_price_list = get_raw_seq_withou_return_goods_v4(user_10061.seq_cart_v2, reject_goods_set, last_rt_addcart_timestamp, field_func1=lambda x: x.goods_id, field_func2=lambda x: x.real_hand_price, field_func3=lambda x: x.timestamp, res_type=F32List)

    middle_click_price_list = fetch_list_within_time(context.timestamp-7*3600*24, 23*3600*24, click_price_list, click_timestamp_list, F32List)
    tmp_click_price_list = fetch_list_within_time(context.timestamp-2*3600*24, 5*3600*24, click_price_list, click_timestamp_list, F32List)
    short_click_price_list = fetch_seq(user_rt.user_click_item.item_info, lambda x: x.real_hand_price, F32List).extend(tmp_click_price_list)
    middle_addcart_price_list = fetch_list_within_time(context.timestamp-14*3600*24, 46*3600*24, addcart_price_list, addcart_timestamp_list, F32List)
    tmp_addcart_price_list = fetch_list_within_time(context.timestamp-2*3600*24, 12*3600*24, addcart_price_list, addcart_timestamp_list, F32List)
    short_addcart_price_list = fetch_seq(user_rt.user_add_cart_item.item_info, lambda x: x.real_hand_price, F32List).extend(tmp_addcart_price_list)

    # 自己的
    price_30_bucket = [27.51, 36.00, 45.00, 56.00, 68.50, 86.00, 109.00, 146.00, 217.00]
    a1 = short_click_price_list.padding(F32.constant(0.0),50)
    a2 = middle_click_price_list.padding(F32.constant(0.0),50)
    a3 = short_addcart_price_list.padding(F32.constant(0.0),50)
    a4 = middle_addcart_price_list.padding(F32.constant(0.0),50)
    alist1, alist2, alist3, alist4 = F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50),F32List.variable(size=50)
    alist1_,alist2_,alist3_,alist4_ = I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50), I32List.variable(size=50)
    b1 = loop(a1,lambda i: logical_and(i < 50, i < a1.size()),lambda i: alist1.append(get_ratio_and_norm_user(a1[i])))
    b2 = loop(a2,lambda i: logical_and(i < 50, i < a2.size()),lambda i: alist2.append(get_ratio_and_norm_user(a2[i])))
    b3 = loop(a3,lambda i: logical_and(i < 50, i < a3.size()),lambda i: alist3.append(get_ratio_and_norm_user(a3[i])))
    b4 = loop(a4,lambda i: logical_and(i < 50, i < a4.size()),lambda i: alist4.append(get_ratio_and_norm_user(a4[i])))
    c1 = loop(a1,lambda i: logical_and(i < 50, i < a1.size()),lambda i: alist1_.append(segment(a1[i],price_30_bucket,start=-1)))
    c2 = loop(a2,lambda i: logical_and(i < 50, i < a2.size()),lambda i: alist2_.append(segment(a2[i],price_30_bucket,start=-1)))
    c3 = loop(a3,lambda i: logical_and(i < 50, i < a3.size()),lambda i: alist3_.append(segment(a3[i],price_30_bucket,start=-1)))
    c4 = loop(a4,lambda i: logical_and(i < 50, i < a4.size()),lambda i: alist4_.append(segment(a4[i],price_30_bucket,start=-1)))
    d1 = max_value(a1,-1.0)
    d2 = max_value(a2,-1.0)
    d3 = max_value(a3,-1.0)
    d4 = max_value(a4,-1.0)
    e1 = min_value(a1,-2.0)
    e2 = min_value(a2,-2.0)
    e3 = min_value(a3,-2.0)
    e4 = min_value(a4,-2.0)
    f1 = mean(a1)
    f2 = mean(a2)
    f3 = mean(a3)
    f4 = mean(a4)
    d1_ = segment(d1,price_30_bucket,start=-1)
    d2_ = segment(d2,price_30_bucket,start=-1)
    d3_ = segment(d3,price_30_bucket,start=-1)
    d4_ = segment(d4,price_30_bucket,start=-1)
    e1_ = segment(e1,price_30_bucket,start=-1)
    e2_ = segment(e2,price_30_bucket,start=-1)
    e3_ = segment(e3,price_30_bucket,start=-1)
    e4_ = segment(e4,price_30_bucket,start=-1)
    f1_ = segment(f1,price_30_bucket,start=-1)
    f2_ = segment(f2,price_30_bucket,start=-1)
    f3_ = segment(f3,price_30_bucket,start=-1)
    f4_ = segment(f4,price_30_bucket,start=-1)
    fe.save_by_dict(
        {
            # "user_rt_price_dense_seq_a1": a1,
            # "user_rt_price_dense_seq_a2": a2,
            # "user_rt_price_dense_seq_a3": a3,
            # "user_rt_price_dense_seq_a4": a4,
            # "user_rt_price_dense_seq_b1": b1,
            # "user_rt_price_dense_seq_b2": b2,
            # "user_rt_price_dense_seq_b3": b3,
            # "user_rt_price_dense_seq_b4": b4,
            # "user_rt_price_sparse_seq_c1": sparse_seq(c1, col_id=342, fixed_length=50),
            # "user_rt_price_sparse_seq_c2": sparse_seq(c2, col_id=342, fixed_length=50),
            # "user_rt_price_sparse_seq_c3": sparse_seq(c3, col_id=342, fixed_length=50),
            # "user_rt_price_sparse_seq_c4": sparse_seq(c4, col_id=342, fixed_length=50),
            # "user_rt_price_dense_d1": d1,
            # "user_rt_price_dense_d2": d2,
            # "user_rt_price_dense_d3": d3,
            # "user_rt_price_dense_d4": d4,
            # "user_rt_price_dense_e1": e1,
            # "user_rt_price_dense_e2": e2,
            # "user_rt_price_dense_e3": e3,
            # "user_rt_price_dense_e4": e4,
            # "user_rt_price_dense_f1": f1,
            # "user_rt_price_dense_f2": f2,
            # "user_rt_price_dense_f3": f3,
            # "user_rt_price_dense_f4": f4,
            # "user_rt_price_sparse_d1_": sparse(d1_, col_id=342),
            # "user_rt_price_sparse_d2_": sparse(d2_, col_id=342),
            # "user_rt_price_sparse_d3_": sparse(d3, col_id=342),
            # "user_rt_price_sparse_d4_": sparse(d4, col_id=342),
            # "user_rt_price_sparse_e1_": sparse(e1, col_id=342),
            # "user_rt_price_sparse_e2_": sparse(e2, col_id=342),
            # "user_rt_price_sparse_e3_": sparse(e3, col_id=342),
            # "user_rt_price_sparse_e4_": sparse(e4, col_id=342),
            # "user_rt_price_sparse_f1_": sparse(f1, col_id=342),
            # "user_rt_price_sparse_f2_": sparse(f2, col_id=342),
            # "user_rt_price_sparse_f3_": sparse(f3, col_id=342),
            # "user_rt_price_sparse_f4_": sparse(f4, col_id=342),
            # 以上是特征没有精简过的版本，20250224更改
            "user_rt_price_sparse_d1_": sparse(d1_, col_id=342),
            "user_rt_price_sparse_d2_": sparse(d2_, col_id=342),
            "user_rt_price_sparse_f2_": sparse(f2, col_id=342),
            "user_rt_price_sparse_f3_": sparse(f3, col_id=342),
            "user_rt_price_sparse_f4_": sparse(f4, col_id=342),
            "user_rt_price_sparse_seq_c1": sparse_seq(c1, col_id=342, fixed_length=50),
            "user_rt_price_sparse_seq_c3": sparse_seq(c3, col_id=342, fixed_length=50),
            "user_rt_price_dense_d2": d2,
            "user_rt_price_dense_f1": f1,
            "user_rt_price_dense_seq_a1": a1,

        }
    )






