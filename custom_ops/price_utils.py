
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.repeated import UI32List, UI64List
from fepie.frontend.ast.primitive import F32, UI64
from fepie.frontend.ast.save import FeatureExtract


from typing import Callable, Type, Union
from fepie.frontend.ast.primitive import I32, UI32, PrimitiveVar
from fepie.frontend.ast.entity import (
    PBMapField,
    PBRepeatedPrimitiveField,
    PBRepeatedNestedField,
)
from fepie.frontend.ast.primitive import (
    F32,
    F64,
    I32,
    I64,
    UI32,
    UI64,
    Bool,
    PrimitiveVar,
    String,
    assert_number_type,
)



def fetch_list_within_time(
    context_time: Union[PrimitiveVar, str, int, float],
    duration: Union[PrimitiveVar, str, int, float],
    list_1: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    list_2: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    res_type: Type
) -> Set:
    ## 根据 duration（单位：秒）来卡序列长度，返回序列的元素做hash
    res = res_type.variable(size=-1)
    res: res_type = loop(
        list_1,
        lambda i: logical_and(i < list_1.size(), list_2[i]+duration >= context_time),
        lambda i: cond(list_2[i]<context_time, cond_true = lambda: res.append(list_1[i])),
    )
    return res

def get_avg_price_from_rt(
    context_time : Union[PrimitiveVar, str, int, float],
    back_time : Union[PrimitiveVar, str, int, float],
    list_1: Union[List, Set, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    goods_hour_price: Union[DefaultMap, map, PBMapField]
):
    context_time = cast(timestamp2str(context_time, "%Y%m%d%H"),UI32)
    back_time = cast(timestamp2str(back_time, "%Y%m%d%H"),UI32)
    res = UI32List.variable()
    res = loop(
        list_1,
        lambda i: i < list_1.size(),
        lambda i: cond(logical_and(list_1[i] <= context_time, list_1[i] >= back_time),
                       cond_true= lambda: res.append(list_1[i]))
    )

    price_list = F32List.variable()
    price_list = loop(
        res,
        lambda i: i < res.size(),
        lambda i: price_list.append(goods_hour_price.get(res[i]))
    )

    price_max = max_value(price_list, F32.variable(0.0))
    price_min = min_value(price_list, F32.variable(0.0))
    price_mean = mean(price_list)

    return price_mean,price_min,price_max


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
    res: res_type = loop(
            seq_1,
            lambda i: i < seq_1.size(),
            lambda i:
              cond(
                  logical_and(logical_not(reject_goods_set.contain(field_func1(seq_1[i]))), field_func3(seq_1[i]) < timestamp),
                  cond_true = lambda: res.append(field_func2(seq_1[i])),
              ),
    )
    return res



def get_solid_price_list(
    original_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_threshold: Union[PrimitiveVar, str, int, float],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = original_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            original_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  original_list[i] >= price_threshold,
                  cond_true = lambda: res.append(original_list[i])
              ),
    )
    # padding_default = F32.variable(0.0)
    #
    # if fixed_length != -1:
    #     res = res.padding(padding_default)
    return res


def sparse_hard_search_from_cat3_to_pricediff(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    goods_hour_price: Union[PrimitiveVar, str, int, float],
    price_divide_bucket: Union[PBRepeatedPrimitiveField, list],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    col_id: int=None,
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = UI64List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: UI64List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  cat3_id_list[i] == item_cat3_id,
                  cond_true = lambda: res.append(sparse(segment(goods_hour_price / price_list[i] , price_divide_bucket), col_id=col_id)),
              ),
    )
    padding_default = UI64.variable(0)

    if fixed_length != -1:

        res = res.padding(padding_default)
    return res
def hard_search_from_cat3_to_pricediff(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    goods_hour_price: Union[PrimitiveVar, str, int, float],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  cat3_id_list[i] == item_cat3_id,
                  cond_true = lambda: res.append(goods_hour_price / price_list[i]),
              ),
    )

    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res

def sparse_hard_search_from_cat3_to_pricediff_test(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    goods_hour_price: Union[PrimitiveVar, str, int, float],
    price_divide_bucket: Union[PBRepeatedPrimitiveField, list],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    col_id: int=None,
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  cat3_id_list[i] == item_cat3_id,
                  cond_true = lambda: res.append(goods_hour_price / price_list[i] ),
              ),
    )

    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res

def sparse_hard_search_from_sideinfo_key_to_price(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(price_list,lambda i: i< loop_size,lambda i:cond(cat3_id_list[i] == item_cat3_id,cond_true = lambda: res.append(price_list[i]),),)
    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res

def sparse_hard_search_from_cat3_to_price(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  cat3_id_list[i] == item_cat3_id,
                  cond_true = lambda: res.append(price_list[i]),
              ),
    )

    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res

def sparse_hard_search_from_sideinfo_list_to_price(
    query_cat3_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                 match_in( cat3_id_list[i], query_cat3_list)>0,
                  cond_true = lambda: res.append(price_list[i]),
              ),
    )

    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res

def sparse_hard_search_from_cat3_list_to_price(
    query_cat3_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                 match_in( cat3_id_list[i], query_cat3_list)>0,
                  cond_true = lambda: res.append(price_list[i]),
              ),
    )

    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res


def sparse_hard_search_from_cat3_to_list(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    res_type: Type,
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = res_type.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: res_type = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  cat3_id_list[i] == item_cat3_id,
                  cond_true = lambda: res.append(price_list[i]),
              ),
    )

    if fixed_length != -1:
        padding_default = res_type.variable(0)
        res = res.padding(padding_default)
    return res

def sparse_hard_search_from_brandid_to_price(
    item_brand_id: Union[PrimitiveVar, str, int, float],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    brand_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = UI32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  brand_id_list[i] == item_brand_id,
                  cond_true = lambda: res.append(price_list[i]),
              ),
    )
    # padding_default = F32.variable(0.0)
    #
    # if fixed_length != -1:
    #     res = res.padding(padding_default)
    return res



def sparse_hard_search_from_cat3_brandid_to_price(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    item_brand_id: Union[PrimitiveVar, str, int, float],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    brand_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = I32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  logical_and(brand_id_list[i] == item_brand_id, cat3_id_list[i] == item_cat3_id),
                  cond_true = lambda: res.append(price_list[i]),
              ),
    )
    if fixed_length != -1:
        padding_default = F32.variable(0.0)

        res = res.padding(padding_default)
    return res


def sparse_hard_search_from_cat3_brandid_to_list(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    item_brand_id: Union[PrimitiveVar, str, int, float],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    brand_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    res_type: Type,
    fixed_length: int = -1,
    padding_default: F32 = 0.0,
) -> List:
    res = res_type.variable(size=fixed_length)
    fixed_size = I32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: res_type = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  logical_and(brand_id_list[i] == item_brand_id, cat3_id_list[i] == item_cat3_id),
                  cond_true = lambda: res.append(price_list[i]),
              ),
    )
    if fixed_length != -1:
        padding_default = res_type.variable(0)

        res = res.padding(padding_default)
    return res

def sparse_hard_search_from_cat3_brandid_to_pricediff(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    item_brand_id: Union[PrimitiveVar, str, int, float],
    goods_hour_price: Union[PrimitiveVar, str, int, float],
    price_divide_bucket: Union[PBRepeatedPrimitiveField, list],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    brand_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    col_id: int=None,
    fixed_length: int = -1,
    padding_default: F32 = 0.0
) -> List:
    res = UI64List.variable(size=fixed_length)
    fixed_size = I32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: UI64List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  logical_and(brand_id_list[i] == item_brand_id, cat3_id_list[i] == item_cat3_id),
                  cond_true = lambda: res.append(sparse(
                      segment(goods_hour_price / price_list[i], price_divide_bucket), col_id=col_id)),
              ),
    )
    # if fixed_length != -1:
    #     padding_default = UI64.variable(0)
    #     res = res.padding(padding_default)
    return res

def hard_search_from_cat3_brandid_to_pricediff(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    item_brand_id: Union[PrimitiveVar, str, int, float],
    goods_hour_price: Union[PrimitiveVar, str, int, float],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    brand_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    fixed_length: int = -1,
    padding_default: F32 = 0.0
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = I32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  logical_and(brand_id_list[i] == item_brand_id, cat3_id_list[i] == item_cat3_id),
                  cond_true = lambda: res.append(goods_hour_price / price_list[i] ),
              ),
    )
    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res


def sparse_hard_search_from_cat3_brandid_to_pricediff_test(
    item_cat3_id: Union[PrimitiveVar, str, int, float],
    item_brand_id: Union[PrimitiveVar, str, int, float],
    goods_hour_price: Union[PrimitiveVar, str, int, float],
    price_divide_bucket: Union[PBRepeatedPrimitiveField, list],
    cat3_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    brand_id_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    price_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    col_id: int=None,
    fixed_length: int = -1,
    padding_default: F32 = 0.0
) -> List:
    res = F32List.variable(size=fixed_length)
    fixed_size = I32.variable(fixed_length)
    seq_size = price_list.size()
    loop_size = UI32.variable(0)
    loop_size = case_when(
        (fixed_size < 1, lambda: loop_size.set(seq_size)),
        (fixed_size < seq_size, lambda: loop_size.set(fixed_length)),
        default=lambda: loop_size.set(seq_size),
    )
    res: F32List = loop(
            price_list,
            lambda i: i< loop_size,
            lambda i:
              cond(
                  logical_and(brand_id_list[i] == item_brand_id, cat3_id_list[i] == item_cat3_id),
                  cond_true = lambda: res.append(goods_hour_price / price_list[i]),
              ),
    )
    if fixed_length != -1:
        padding_default = F32.variable(0.0)
        res = res.padding(padding_default)
    return res




def get_solid_avg_price(
    solid_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    default_price: Union[PrimitiveVar, str, int, float]
) -> F32:
    res = F32.variable(0.0)
    res = case_when(
        (solid_list.size() >= 1, lambda: res.set(mean(solid_list))),
        default=lambda: res.set(default_price)
    )
    return res

def get_solid_variance_price(
    solid_list: Union[List, PBRepeatedPrimitiveField, PBRepeatedNestedField],
    mean_price : Union[PrimitiveVar, str, int, float],
    default_price: Union[PrimitiveVar, str, int, float]
)-> F32:
    pow = F32.variable(0.0)
    pow = loop(
        solid_list,
        lambda i: i<solid_list.size(),
        lambda i: accumulate((solid_list[i]-mean_price)** 2)
    )
    res = F32.variable(0.0)
    res = case_when(
        (solid_list.size()>0, lambda: res.set(pow / solid_list.size())),
        default=lambda: res.set(default_price)
    )

    return res


def get_pirce_level(
        item_price: Union[PrimitiveVar, str, int, float],
        item_price_level: Union[PBRepeatedPrimitiveField, list],
):
    res = UI32.variable(-1)
    # res_list=UI32List.variable()
    tmp=UI32.variable(0)
    tmp = loop(
            item_price_level,
            lambda i: i < item_price_level.size(),
            lambda i: cond(
                item_price > item_price_level[i],
                cond_true=lambda: accumulate(tmp),
        )
    )
    # res = res.set(tmp)
    return tmp


def get_price_level_list(
    item_price_level: Union[PBRepeatedPrimitiveField, list],
    price_list: Union[PBRepeatedPrimitiveField, list],
) -> UI32List:

    res = UI32List.variable()
    res = loop(
        price_list,
        lambda i: i<price_list.size(),
        lambda i: res.append(get_pirce_level(price_list[i],item_price_level))
    )


    return res

def get_same_cat3_price_level_goods(
    item_price_level : Union[PrimitiveVar, str, int, float],
    price_level_list : Union[PBRepeatedPrimitiveField, list],
    ct3_goods_list :  Union[PBRepeatedPrimitiveField, list],
    ct3_spu_list :Union[PBRepeatedPrimitiveField, list],
    ct3_brand_list :Union[PBRepeatedPrimitiveField, list],
    ct3_tm_list :Union[PBRepeatedPrimitiveField, list],
    tm_now : Union[PrimitiveVar, str, int, float]
):
    goods_list = UI64List.variable()
    spu_list = UI64List.variable()
    brand_list = UI32List.variable()
    tm_list = I32List.variable()
    od_list = UI32List.variable()
    count = UI32.variable(0)


    (goods_list, spu_list, brand_list, tm_list, od_list) = loop(
        price_level_list,
        lambda i: logical_and(i < price_level_list.size(), count < price_level_list.size()),
        lambda i: cond(
            price_level_list[i] == item_price_level,
            cond_true= lambda: (
                goods_list.append(ct3_goods_list[i]),
                spu_list.append(ct3_spu_list[i]),
                brand_list.append(ct3_brand_list[i]),
                tm_list.append(segment(tm_now - ct3_tm_list[i], [0, 10, 20, 40, 80, 160, 320, 640,
                                                                           1280, 2560, 5120, 10240, 20480, 40960, 81920,
                                                                           163840, 245760, 368640, 552960,
                                                                           829440, 1244160, 1866240, 2799360, 4199040,
                                                                           6298560, 9447840, 14171760, 21257640])),
                od_list.append(accumulate(count))
            )
        )
    )
    return goods_list, spu_list, brand_list, tm_list, od_list
def get_same_cat3_brand_price_level_goods(
    item_price_level : Union[PrimitiveVar, str, int, float],
    price_level_list : Union[PBRepeatedPrimitiveField, list],
    ct3_goods_list :  Union[PBRepeatedPrimitiveField, list],
    ct3_spu_list :Union[PBRepeatedPrimitiveField, list],
    ct3_tm_list :Union[PBRepeatedPrimitiveField, list],
    tm_now : Union[PrimitiveVar, str, int, float]
):
    goods_list = UI64List.variable()
    spu_list = UI64List.variable()
    # brand_list = UI32List.variable()
    tm_list = I32List.variable()
    od_list = UI32List.variable()
    count = UI32.variable(0)

    (goods_list, spu_list, tm_list, od_list) = loop(
        price_level_list,
        lambda i: logical_and(i < price_level_list.size(), count < price_level_list.size()),
        lambda i: cond(
            price_level_list[i] == item_price_level,
            cond_true= lambda: (
                goods_list.append(ct3_goods_list[i]),
                spu_list.append(ct3_spu_list[i]),

                tm_list.append(segment(tm_now - ct3_tm_list[i], [0, 10, 20, 40, 80, 160, 320, 640,
                                                                           1280, 2560, 5120, 10240, 20480, 40960, 81920,
                                                                           163840, 245760, 368640, 552960,
                                                                           829440, 1244160, 1866240, 2799360, 4199040,
                                                                           6298560, 9447840, 14171760, 21257640])),
                od_list.append(accumulate(count))
            )
        )
    )
    return goods_list, spu_list, tm_list, od_list




def match_in_times(candidate_id, seq_id):
    count = UI32.variable(0)
    count = loop(seq_id, lambda i: i < seq_id.size(),
         lambda i: cond(seq_id[i] == candidate_id, cond_true=lambda: accumulate(count)))
    return count

def get_long_price_level_cnt(
        long_user_price_level: Union[PBRepeatedPrimitiveField, list],
        item_price_level: Union[PBRepeatedPrimitiveField, list]
)-> UI32List:
    # price_level_cnt = I32.variable(0)
    price_level_cnt = UI32List.variable()

    price_level_cnt = loop(
        item_price_level,
        lambda i: i<item_price_level.size(),
        lambda i: price_level_cnt.append(match_in_times(item_price_level[i], long_user_price_level))
        )
    # price_level_cnt = loop(
    #     user_short_price_level,
    #     lambda i: i<user_short_price_level.size(),
    #     lambda i: accumulate(price_level_cnt[user_short_price_level[i]])
    # )
    #
    # price_level_cnt = loop(
    #     user_middle_price_level,
    #     lambda i: i < user_middle_price_level.size(),
    #     lambda i:  accumulate(price_level_cnt[user_middle_price_level[i]])
    # )

    return price_level_cnt


# def get_rt_price_level_cnt(
#         user_rt_price_level: Union[PBRepeatedPrimitiveField, list],
#         item_price_level: Union[PBRepeatedPrimitiveField, list]
# )-> UI32List:
#     # price_level_cnt = I32.variable(0)
#     price_level_cnt = UI32List.variable()
#     price_level_cnt = loop(
#         item_price_level,
#         lambda i: i<item_price_level.size(),
#         lambda i: price_level_cnt.append(0)
#     )
#
#     price_level_cnt = loop(
#         user_rt_price_level,
#         lambda i: i<user_rt_price_level.size(),
#         lambda i: accumulate(price_level_cnt[user_rt_price_level[i]])
#     )
#     return price_level_cnt

def get_clk_add_target_item_cnt(
    user_clk_goods_id_list : Union[PBRepeatedPrimitiveField, list],
    user_add_goods_id_list : Union[PBRepeatedPrimitiveField, list],
    target_item:  Union[PrimitiveVar, str, int, float],
    # user_clk_price_list: Union[PBRepeatedPrimitiveField, list],
):
    clk_res = UI32.variable(0)
    add_res = UI32.variable(0)
    clk_res = loop(
        user_clk_goods_id_list,
        lambda i: i < user_clk_goods_id_list.size(),
        lambda i: cond(
            user_clk_goods_id_list[i] == target_item,
            cond_true = lambda : accumulate(clk_res,1)
        )
    )
    add_res = loop(
        user_add_goods_id_list,
        lambda i: i < user_add_goods_id_list.size(),
        lambda i: cond(
            user_add_goods_id_list[i] == target_item,
            cond_true = lambda : accumulate(add_res,1)
        )
    )


    return clk_res, add_res


def get_query_price_rate_sparse(
        query_price_level_list: Union[PBRepeatedPrimitiveField, list],
        cat_id_list: Union[PBRepeatedPrimitiveField, list],
        query_price_level_clk_list: Union[PBRepeatedPrimitiveField, list],
        query_price_level_imp_list: Union[PBRepeatedPrimitiveField, list],
        cut_off_bucket: Union[PBRepeatedPrimitiveField, list],
        col_id: int = None,
        fixed_length: int = 50
):
    res = UI64List.variable(size=fixed_length)
    res = loop(
        query_price_level_list,
        lambda i: i < query_price_level_list.size(),
        lambda i: res.append(
            sparse( cat_id_list[i],
                query_price_level_list[i],
                segment(query_price_level_clk_list[i] / (query_price_level_imp_list[i] + 1), cut_off_bucket, start=-1),
                   col_id= col_id)
        )
    )
    return res


def get_cat_level_from_map(cat2, cat_level):
    res = String.variable('')
    price_level = cat_level.get(cat2).level
    res = loop(
        price_level,
        lambda i: i < price_level.size(),
        lambda i: res.set(str_concat(cat2, '_', price_level[i]))
    )
    return res
def get_query_cat2_price_level(
        cat2_level: Union[PBRepeatedPrimitiveField, list]
):
    # cat2_list = fetch_seq(cat2_level, lambda x:x.cat2_id, UI32List)
    # price_level = fetch_seq(cat2_level, lambda x: x.level, List)
    cat2_list = get_map_keys(cat2_level).to_list()
    # price_level = get_map_values(cat2_level).to_list()

    res = StringList.variable()
    res = loop(
        cat2_list,
        lambda i: i < cat2_list.size(),
        lambda i: res.append(get_cat_level_from_map(cat2_list[i], cat2_level))
    )
    return res


# level_quantile = cat3_level_map.get(cat3_id,[47.61,74.00,99.00,129.00,161.00,208.00,279.00,379.00,592.20])
cat3_level_map = DefaultDict[UI32, F32List].variable()
cat3_level_map = cat3_level_map.insert(314,[38.30,46.00,53.00,60.00,68.00,79.00,93.61,114.00,164.00])
cat3_level_map = cat3_level_map.insert(372,[129.00,187.00,238.00,289.00,360.00,458.00,605.00,898.00,1588.00])
cat3_level_map = cat3_level_map.insert(434,[46.41,51.41,56.00,61.20,68.00,76.00,79.00,89.00,104.72])
cat3_level_map = cat3_level_map.insert(506,[51.00,76.50,90.00,140.60,175.00,188.10,208.00,293.00,408.00])
cat3_level_map = cat3_level_map.insert(509,[41.00,55.14,68.00,80.00,99.00,123.00,156.00,259.00,579.00])
cat3_level_map = cat3_level_map.insert(638,[89.00,119.00,134.00,156.00,179.00,214.00,264.00,341.00,559.00])
cat3_level_map = cat3_level_map.insert(656,[64.00,71.10,80.00,99.00,141.00,179.00,219.00,288.00,429.00])
cat3_level_map = cat3_level_map.insert(779,[45.00,53.10,67.00,79.00,93.00,108.00,126.00,152.00,214.00])
cat3_level_map = cat3_level_map.insert(841,[26.00,30.00,32.00,35.00,39.00,57.60,89.00,107.00,243.00])
cat3_level_map = cat3_level_map.insert(842,[128.00,139.00,159.00,168.00,179.00,194.00,219.00,289.00,391.00])
cat3_level_map = cat3_level_map.insert(1022,[29.00,32.00,34.30,37.00,41.00,48.00,58.00,69.00,96.10])
cat3_level_map = cat3_level_map.insert(1089,[7.80,9.90,12.50,14.70,16.10,19.00,24.00,30.50,45.00])
cat3_level_map = cat3_level_map.insert(1098,[242.65,420.00,534.00,658.00,801.00,984.00,1257.00,1596.00,2287.00])
cat3_level_map = cat3_level_map.insert(7504,[27.00,30.00,31.00,33.00,35.20,37.20,44.00,52.00,65.00])
cat3_level_map = cat3_level_map.insert(42326,[31.50,35.10,39.00,46.00,52.00,57.00,70.00,102.00,168.00])
cat3_level_map = cat3_level_map.insert(46124,[1620.00,1920.00,2249.00,2399.00,2789.00,3499.00,3980.00,5699.00,7999.00])
cat3_level_map = cat3_level_map.insert(74069,[49.00,68.00,85.00,99.00,114.00,129.00,148.50,185.00,283.00])
cat3_level_map = cat3_level_map.insert(74075,[13.52,17.00,19.50,24.12,29.40,32.30,35.10,42.00,64.00])
cat3_level_map = cat3_level_map.insert(74124,[79.00,115.00,144.00,169.00,198.00,239.00,289.00,362.00,479.00])
cat3_level_map = cat3_level_map.insert(74131,[13.00,18.00,24.60,29.90,33.90,36.00,41.00,46.90,59.00])
cat3_level_map = cat3_level_map.insert(74144,[8.80,9.90,12.30,12.51,12.90,14.36,17.10,19.90,22.91])
cat3_level_map = cat3_level_map.insert(80387,[11.70,14.40,17.81,20.70,24.90,30.90,37.00,48.00,90.42])
cat3_level_map = cat3_level_map.insert(95468,[26.00,30.00,36.30,39.00,42.00,44.10,46.00,49.00,59.30])
cat3_level_map = cat3_level_map.insert(191361,[1.00,1.00,10.00,10.00,10.00,20.00,49.00,79.00,199.00])
cat3_level_map = cat3_level_map.insert(191375,[26.91,65.55,98.10,116.10,152.10,179.00,269.00,313.00,430.00])
cat3_level_map = cat3_level_map.insert(317348,[89.00,99.00,112.90,126.90,135.90,156.90,199.00,239.00,269.90])
cat3_level_map = cat3_level_map.insert(328415,[67.50,74.10,89.10,99.00,128.00,141.55,149.00,159.00,193.00])
cat3_level_map = cat3_level_map.insert(353899,[49.00,82.00,141.00,308.00,634.00,768.00,818.00,898.00,1068.00])
cat3_level_map = cat3_level_map.insert(358606,[19.90,27.90,31.50,34.30,37.20,42.30,49.00,59.00,82.00])
cat3_level_map = cat3_level_map.insert(361031,[12.42,15.12,17.00,17.82,19.90,23.00,26.82,29.00,32.00])
cat3_level_map = cat3_level_map.insert(361034,[14.90,16.90,18.90,20.90,22.72,24.90,26.90,33.21,45.93])
cat3_level_map = cat3_level_map.insert(361040,[28.00,33.00,37.00,41.36,48.92,60.72,76.32,89.00,139.92])
cat3_level_map = cat3_level_map.insert(381636,[39.10,59.00,72.00,116.10,129.00,152.10,161.10,189.00,299.00])
cat3_level_map = cat3_level_map.insert(384336,[105.00,133.00,154.00,185.00,229.00,280.00,341.00,419.00,557.00])
cat3_level_map = cat3_level_map.insert(384342,[112.75,126.65,144.00,179.00,263.00,309.00,348.00,396.00,496.00])
cat3_level_map = cat3_level_map.insert(384364,[82.00,123.00,136.00,140.00,149.00,159.00,255.00,332.00,538.00])
cat3_level_map = cat3_level_map.insert(384370,[11.90,13.90,17.00,21.80,26.50,31.00,36.00,39.20,55.00])
cat3_level_map = cat3_level_map.insert(384375,[35.00,41.40,48.00,53.00,60.00,68.00,71.10,79.20,99.00])
cat3_level_map = cat3_level_map.insert(384377,[24.90,26.00,29.80,38.20,59.00,68.00,80.10,98.10,138.00])
cat3_level_map = cat3_level_map.insert(384389,[338.92,417.63,557.00,767.00,1287.44,1863.00,2542.00,3546.62,6147.00])
cat3_level_map = cat3_level_map.insert(384415,[31.00,37.80,41.60,53.00,74.00,98.00,116.00,135.00,168.00])
cat3_level_map = cat3_level_map.insert(384418,[124.00,139.00,156.00,176.00,195.00,216.00,234.00,266.00,303.00])
cat3_level_map = cat3_level_map.insert(384419,[69.00,84.00,99.00,117.00,132.00,148.00,165.00,197.00,253.00])
cat3_level_map = cat3_level_map.insert(384423,[69.00,79.90,89.00,96.00,107.00,127.50,149.00,169.00,203.00])
cat3_level_map = cat3_level_map.insert(384427,[33.15,36.10,39.19,44.09,49.00,55.90,66.00,77.48,99.00])
cat3_level_map = cat3_level_map.insert(384428,[32.13,35.48,41.53,46.70,54.20,58.90,67.55,82.90,104.49])
cat3_level_map = cat3_level_map.insert(384431,[59.00,68.30,71.95,75.95,97.00,109.80,121.00,126.00,136.90])
cat3_level_map = cat3_level_map.insert(384459,[73.00,99.00,128.00,151.00,204.00,251.00,278.00,328.00,428.00])
cat3_level_map = cat3_level_map.insert(384468,[78.40,92.00,124.00,149.90,159.00,174.00,183.00,188.00,243.00])
cat3_level_map = cat3_level_map.insert(384489,[11.00,27.45,46.55,59.00,76.00,97.30,129.00,183.00,228.00])
cat3_level_map = cat3_level_map.insert(384498,[33.00,48.00,48.00,52.00,58.00,69.00,83.00,98.00,124.20])
cat3_level_map = cat3_level_map.insert(384507,[79.90,96.00,98.00,116.00,136.00,147.00,156.00,185.00,239.00])
cat3_level_map = cat3_level_map.insert(384513,[123.00,199.00,296.00,342.00,399.00,468.00,782.00,850.00,979.00])
cat3_level_map = cat3_level_map.insert(384519,[8.90,11.61,14.00,17.91,21.90,30.20,32.40,35.00,37.20])
cat3_level_map = cat3_level_map.insert(384525,[15.90,19.90,24.00,31.40,34.40,38.80,44.10,53.10,70.10])
cat3_level_map = cat3_level_map.insert(384529,[16.00,18.05,19.84,21.00,23.75,26.56,30.40,34.86,42.70])
cat3_level_map = cat3_level_map.insert(384537,[49.90,78.00,91.10,98.00,126.00,159.00,199.00,265.00,343.67])
cat3_level_map = cat3_level_map.insert(384559,[26.00,38.10,52.90,65.00,84.00,99.00,128.00,158.00,239.00])
cat3_level_map = cat3_level_map.insert(384589,[7.71,8.01,9.40,10.00,11.90,13.90,15.90,19.90,28.80])
cat3_level_map = cat3_level_map.insert(384590,[9.90,12.90,17.80,20.00,26.00,33.94,41.80,60.80,99.00])
cat3_level_map = cat3_level_map.insert(384596,[26.00,29.90,37.00,39.90,46.00,54.00,62.00,78.00,91.97])
cat3_level_map = cat3_level_map.insert(384607,[17.00,22.90,25.80,27.00,33.15,39.00,45.80,54.00,75.90])
cat3_level_map = cat3_level_map.insert(384627,[1039.00,2499.00,2599.00,2699.00,2999.00,3106.00,3699.00,4499.00,5699.00])
cat3_level_map = cat3_level_map.insert(384642,[14.30,20.00,20.00,22.00,25.00,29.00,36.00,49.00,68.00])
cat3_level_map = cat3_level_map.insert(384660,[450.00,500.00,500.00,500.00,500.00,999.00,2999.00,3980.00,4750.00])
cat3_level_map = cat3_level_map.insert(384679,[6.20,8.00,8.91,11.00,12.90,14.00,17.00,22.68,33.67])
cat3_level_map = cat3_level_map.insert(384779,[13.15,13.15,14.50,14.50,14.50,14.50,14.50,14.50,14.50])
cat3_level_map = cat3_level_map.insert(384799,[8.50,11.76,15.21,19.80,25.80,32.00,41.00,67.00,95.00])
cat3_level_map = cat3_level_map.insert(384804,[11.90,19.80,26.90,32.90,39.00,47.00,54.90,69.00,118.00])
cat3_level_map = cat3_level_map.insert(384810,[19.50,24.90,34.00,39.00,49.00,59.00,76.00,99.00,158.00])
cat3_level_map = cat3_level_map.insert(384824,[9.80,10.80,11.44,12.80,13.80,15.80,17.80,22.80,28.80])
cat3_level_map = cat3_level_map.insert(384831,[15.01,22.96,28.80,35.10,41.00,47.60,58.10,69.70,105.30])
cat3_level_map = cat3_level_map.insert(384832,[7.20,10.40,12.70,15.70,17.60,19.80,22.80,31.50,58.70])
cat3_level_map = cat3_level_map.insert(384855,[2.52,5.90,12.10,16.60,19.80,25.80,32.80,43.70,60.90])
cat3_level_map = cat3_level_map.insert(390568,[69.00,89.00,101.00,116.00,129.00,141.00,160.00,191.00,259.00])
cat3_level_map = cat3_level_map.insert(390573,[113.00,135.00,152.00,170.00,195.00,226.00,268.00,309.00,446.00])
cat3_level_map = cat3_level_map.insert(390586,[46.00,55.90,60.00,65.10,73.00,81.00,93.91,112.00,140.00])
cat3_level_map = cat3_level_map.insert(390606,[35.00,39.90,47.50,53.90,63.90,75.00,87.00,110.00,142.00])
cat3_level_map = cat3_level_map.insert(390623,[119.00,158.00,185.00,209.00,239.00,268.20,310.00,359.00,500.65])
cat3_level_map = cat3_level_map.insert(390628,[259.00,269.00,299.00,329.00,359.00,399.00,459.00,539.00,599.00])
cat3_level_map = cat3_level_map.insert(390631,[449.10,569.00,699.00,989.00,1199.00,1879.00,2099.00,2474.00,3599.00])
cat3_level_map = cat3_level_map.insert(390649,[17.00,21.98,25.90,28.00,34.00,39.00,45.00,54.00,69.00])
cat3_level_map = cat3_level_map.insert(390651,[35.00,47.00,57.00,69.00,80.00,93.00,109.00,138.00,176.00])
cat3_level_map = cat3_level_map.insert(390662,[23.40,29.00,31.30,33.30,36.30,39.00,47.00,55.00,72.00])
cat3_level_map = cat3_level_map.insert(390668,[64.00,90.00,107.00,125.00,148.00,168.00,194.00,233.00,392.00])
cat3_level_map = cat3_level_map.insert(390678,[29.78,31.90,40.00,44.90,47.00,48.00,55.00,62.90,75.00])
cat3_level_map = cat3_level_map.insert(390688,[32.00,33.00,35.00,38.80,39.00,48.00,57.00,60.00,63.00])
cat3_level_map = cat3_level_map.insert(390718,[23.00,29.40,32.40,35.00,39.00,46.00,60.00,79.00,207.00])
cat3_level_map = cat3_level_map.insert(390732,[35.10,39.20,43.61,49.00,54.00,63.00,82.00,84.00,89.00])
cat3_level_map = cat3_level_map.insert(390742,[35.00,45.90,58.00,68.00,76.11,84.90,98.00,133.20,168.00])
cat3_level_map = cat3_level_map.insert(390747,[77.00,87.00,97.00,109.00,126.00,139.00,159.00,179.00,233.00])
cat3_level_map = cat3_level_map.insert(390755,[83.00,114.00,169.00,251.00,299.00,365.00,1493.00,2397.00,3399.00])
cat3_level_map = cat3_level_map.insert(390770,[13.41,15.00,19.90,29.90,31.40,33.00,35.00,36.00,39.00])
cat3_level_map = cat3_level_map.insert(390772,[8.91,9.90,12.25,13.90,15.80,17.01,18.90,21.00,30.30])
cat3_level_map = cat3_level_map.insert(390776,[10.90,17.90,21.90,26.10,29.90,32.50,35.90,40.11,54.90])
cat3_level_map = cat3_level_map.insert(390792,[11.61,14.22,15.90,19.00,21.80,24.00,27.00,32.40,40.00])
cat3_level_map = cat3_level_map.insert(390808,[16.71,18.51,19.90,23.40,29.00,31.50,33.99,36.00,39.00])
cat3_level_map = cat3_level_map.insert(390809,[9.90,10.80,12.80,13.90,15.80,17.90,19.71,25.64,33.00])
cat3_level_map = cat3_level_map.insert(390824,[12.42,14.80,15.80,16.90,18.81,21.12,25.80,29.61,31.50])
cat3_level_map = cat3_level_map.insert(390827,[29.90,35.10,39.90,46.00,57.00,69.00,106.00,139.00,244.00])
cat3_level_map = cat3_level_map.insert(390828,[11.60,15.21,17.91,20.61,25.90,30.50,34.00,37.20,45.00])
cat3_level_map = cat3_level_map.insert(390835,[14.91,22.20,30.60,34.00,35.10,36.00,38.70,43.00,57.00])
cat3_level_map = cat3_level_map.insert(390841,[12.80,21.20,30.00,33.30,36.00,39.80,45.90,54.00,72.80])
cat3_level_map = cat3_level_map.insert(390843,[13.50,18.00,21.85,28.00,31.40,34.30,37.00,41.40,54.90])
cat3_level_map = cat3_level_map.insert(390879,[29.40,32.00,34.40,37.05,41.10,45.00,50.00,55.00,64.00])
cat3_level_map = cat3_level_map.insert(390884,[53.00,70.00,78.00,94.00,114.00,145.00,173.00,209.00,254.00])
cat3_level_map = cat3_level_map.insert(390910,[24.00,34.00,48.00,59.00,70.00,81.00,106.00,129.00,160.00])
cat3_level_map = cat3_level_map.insert(390912,[89.10,108.00,108.00,108.00,118.00,118.00,147.80,229.50,255.00])
cat3_level_map = cat3_level_map.insert(390920,[94.00,149.00,281.10,417.00,567.00,852.00,1129.00,1709.00,2849.05])
cat3_level_map = cat3_level_map.insert(390923,[18.00,25.40,35.00,41.00,48.50,55.00,61.00,68.00,82.00])
cat3_level_map = cat3_level_map.insert(390927,[40.00,53.00,68.00,87.00,107.00,133.00,168.00,243.00,339.25])
cat3_level_map = cat3_level_map.insert(390971,[37.90,39.90,79.00,89.00,169.00,197.80,329.00,1271.81,1588.20])
cat3_level_map = cat3_level_map.insert(391041,[35.00,39.00,46.00,52.00,58.00,62.00,71.00,89.00,189.00])
cat3_level_map = cat3_level_map.insert(391044,[141.00,167.00,189.00,221.50,259.00,284.00,329.00,402.20,599.00])
cat3_level_map = cat3_level_map.insert(391052,[13.90,15.80,16.80,17.01,18.00,18.00,18.80,18.80,19.80])
cat3_level_map = cat3_level_map.insert(391076,[104.40,168.00,228.24,301.00,419.06,539.10,665.05,882.00,1554.67])
cat3_level_map = cat3_level_map.insert(391085,[49.80,72.90,88.00,106.80,146.00,214.99,319.00,449.00,999.00])
cat3_level_map = cat3_level_map.insert(391089,[919.54,1169.00,1400.60,1718.00,1950.00,2347.04,3019.16,4264.00,5577.00])
cat3_level_map = cat3_level_map.insert(391105,[62.00,83.00,136.80,180.00,253.00,333.15,421.00,573.64,934.20])
cat3_level_map = cat3_level_map.insert(391114,[379.00,1224.00,1802.00,2369.20,2902.00,3229.00,4214.00,5649.00,9499.00])
cat3_level_map = cat3_level_map.insert(391130,[15.12,18.00,23.80,27.55,32.00,35.00,38.20,42.70,52.00])
cat3_level_map = cat3_level_map.insert(391137,[33.00,39.00,48.00,54.00,62.00,79.00,102.25,147.00,234.00])
cat3_level_map = cat3_level_map.insert(391143,[34.39,43.00,52.00,61.72,76.00,89.10,106.00,139.00,213.00])
cat3_level_map = cat3_level_map.insert(391144,[43.61,51.20,59.00,70.00,87.00,121.10,183.10,309.00,493.00])
cat3_level_map = cat3_level_map.insert(391155,[296.00,538.00,968.40,1458.00,1868.00,2218.00,2598.00,4013.00,7320.00])
cat3_level_map = cat3_level_map.insert(391157,[26.00,32.30,36.00,40.00,44.86,49.00,55.00,62.00,74.00])
cat3_level_map = cat3_level_map.insert(391164,[44.85,54.80,66.00,70.00,79.00,94.00,104.00,129.00,168.00])
cat3_level_map = cat3_level_map.insert(391170,[49.90,59.00,66.90,72.00,79.00,88.00,100.00,119.00,158.10])
cat3_level_map = cat3_level_map.insert(391176,[35.00,41.60,48.00,53.10,58.37,63.00,69.00,80.19,100.55])
cat3_level_map = cat3_level_map.insert(391181,[38.80,44.11,48.90,49.90,56.00,60.20,68.00,73.90,89.10])
cat3_level_map = cat3_level_map.insert(391182,[36.30,49.00,58.00,64.00,69.00,77.90,87.00,100.00,126.00])
cat3_level_map = cat3_level_map.insert(391184,[70.00,84.10,94.90,109.00,126.00,141.00,164.00,199.00,269.00])
cat3_level_map = cat3_level_map.insert(391198,[33.50,39.00,42.42,49.00,57.90,63.90,74.80,89.00,117.00])
cat3_level_map = cat3_level_map.insert(391209,[35.00,44.00,49.00,54.00,60.00,64.00,71.00,84.00,102.00])
cat3_level_map = cat3_level_map.insert(391215,[29.00,31.00,34.00,36.67,39.00,44.59,50.00,56.00,62.10])
cat3_level_map = cat3_level_map.insert(391218,[28.40,44.00,54.90,64.00,73.00,83.00,96.00,118.00,158.00])
cat3_level_map = cat3_level_map.insert(391230,[49.00,68.00,94.00,106.00,119.00,129.00,158.00,217.00,290.00])
cat3_level_map = cat3_level_map.insert(391237,[30.40,41.00,53.00,69.00,93.00,122.00,147.00,169.00,242.00])
cat3_level_map = cat3_level_map.insert(391239,[116.00,159.00,179.00,219.00,248.00,269.00,297.00,359.00,517.00])
cat3_level_map = cat3_level_map.insert(391257,[33.00,37.00,42.00,56.00,59.00,76.00,84.00,104.00,117.00])
cat3_level_map = cat3_level_map.insert(391258,[59.00,70.00,79.00,88.00,107.00,126.00,138.00,149.00,169.00])
cat3_level_map = cat3_level_map.insert(391267,[17.00,29.61,36.00,48.00,58.90,80.10,122.00,163.00,225.00])
cat3_level_map = cat3_level_map.insert(391269,[8.82,17.91,28.80,37.30,52.00,69.30,88.00,109.00,150.00])
cat3_level_map = cat3_level_map.insert(391273,[15.12,25.00,32.80,39.00,49.00,61.00,76.00,95.20,150.10])
cat3_level_map = cat3_level_map.insert(391275,[20.00,30.60,37.00,44.00,53.00,62.00,77.00,96.00,131.00])
cat3_level_map = cat3_level_map.insert(391276,[44.00,99.00,176.00,186.00,199.00,206.00,214.00,238.00,298.00])
cat3_level_map = cat3_level_map.insert(391282,[10.35,15.36,18.00,20.90,27.36,34.20,39.00,49.00,69.00])
cat3_level_map = cat3_level_map.insert(391287,[128.70,160.00,189.00,234.00,268.00,282.00,293.00,303.00,359.10])
cat3_level_map = cat3_level_map.insert(391300,[24.21,27.80,35.00,44.10,52.92,61.00,69.90,94.00,126.00])
cat3_level_map = cat3_level_map.insert(391320,[18.00,26.60,34.20,37.60,45.15,50.40,58.65,79.15,105.00])
cat3_level_map = cat3_level_map.insert(391330,[8.91,10.00,13.90,16.00,19.80,26.80,33.00,44.91,69.00])
cat3_level_map = cat3_level_map.insert(391392,[88.00,103.00,119.00,138.00,154.00,169.00,180.00,229.00,249.00])
cat3_level_map = cat3_level_map.insert(391404,[26.80,26.80,32.40,37.80,40.00,45.00,187.00,203.00,222.00])
cat3_level_map = cat3_level_map.insert(391410,[87.22,133.00,135.00,151.00,160.20,205.20,232.20,250.20,277.20])
cat3_level_map = cat3_level_map.insert(391412,[30.00,30.00,30.00,30.00,30.00,32.40,32.40,32.40,32.40])
cat3_level_map = cat3_level_map.insert(391439,[9.80,14.15,17.80,19.90,22.32,25.00,30.69,35.00,39.00])
cat3_level_map = cat3_level_map.insert(391446,[24.21,26.90,30.07,35.90,39.77,49.47,51.00,70.29,91.00])
cat3_level_map = cat3_level_map.insert(391454,[84.00,98.01,107.10,121.00,154.00,178.00,236.00,267.00,304.00])
cat3_level_map = cat3_level_map.insert(391468,[14.20,20.70,26.10,32.40,43.61,52.20,58.00,68.00,102.00])
cat3_level_map = cat3_level_map.insert(391473,[10.80,12.00,18.00,19.90,31.50,36.00,41.00,45.49,69.00])
cat3_level_map = cat3_level_map.insert(391494,[16.20,16.20,17.82,17.90,19.80,26.10,29.90,36.70,49.00])
cat3_level_map = cat3_level_map.insert(396732,[32.00,37.00,43.20,49.40,56.00,64.60,73.00,84.00,105.00])
cat3_level_map = cat3_level_map.insert(396736,[14.91,21.51,29.90,34.00,36.80,39.80,44.10,45.00,64.00])
cat3_level_map = cat3_level_map.insert(396739,[26.91,38.20,50.00,56.80,69.00,89.00,109.00,195.00,299.00])
cat3_level_map = cat3_level_map.insert(396757,[46.00,59.00,100.00,118.00,142.00,170.00,238.00,320.00,476.00])
cat3_level_map = cat3_level_map.insert(399809,[17.80,17.80,19.90,29.90,35.90,38.00,39.00,43.20,55.00])
cat3_level_map = cat3_level_map.insert(400954,[133.20,160.20,208.00,268.00,439.20,798.00,1058.00,1169.00,1398.00])
cat3_level_map = cat3_level_map.insert(409613,[28.40,32.30,37.00,42.00,47.00,49.45,56.01,62.10,78.10])
cat3_level_map = cat3_level_map.insert(409614,[26.00,32.10,37.00,41.40,47.00,50.00,55.00,67.00,84.00])
cat3_level_map = cat3_level_map.insert(409622,[245.00,311.00,373.00,429.00,499.00,593.00,718.00,908.00,1323.00])
cat3_level_map = cat3_level_map.insert(413790,[39.00,41.76,45.00,50.00,55.44,61.60,78.00,103.75,134.46])
cat3_level_map = cat3_level_map.insert(413791,[22.00,29.00,36.00,41.00,44.00,53.00,59.00,70.00,215.00])
cat3_level_map = cat3_level_map.insert(417201,[122.55,165.00,217.55,333.00,350.55,385.00,854.05,3494.00,8035.84])
cat3_level_map = cat3_level_map.insert(417211,[34.30,48.00,53.00,57.00,65.00,74.00,79.00,85.00,106.00])
cat3_level_map = cat3_level_map.insert(417850,[15.01,21.80,27.90,35.00,41.00,58.00,76.90,105.97,208.00])
cat3_level_map = cat3_level_map.insert(418203,[35.91,41.00,46.00,63.00,83.79,168.00,234.00,268.00,289.00])
cat3_level_map = cat3_level_map.insert(418223,[35.00,77.00,114.93,161.30,202.00,249.00,301.53,354.00,532.00])
cat3_level_map = cat3_level_map.insert(418226,[121.85,156.00,188.00,219.00,258.00,299.00,323.10,384.42,468.95])
cat3_level_map = cat3_level_map.insert(418232,[31.68,44.00,61.68,79.50,91.13,108.00,126.00,196.20,288.00])
cat3_level_map = cat3_level_map.insert(418248,[24.90,35.50,79.10,112.00,132.00,143.10,167.00,276.00,405.00])
cat3_level_map = cat3_level_map.insert(418254,[9.90,18.90,24.00,32.00,37.00,41.31,53.10,60.00,72.60])
cat3_level_map = cat3_level_map.insert(418261,[9.90,11.61,15.00,17.00,19.00,23.00,26.90,33.00,44.00])
cat3_level_map = cat3_level_map.insert(600021,[15.30,19.80,22.80,29.90,33.90,36.00,38.90,46.00,72.00])
cat3_level_map = cat3_level_map.insert(600052,[8.80,11.80,15.10,19.00,23.00,28.46,34.90,44.80,76.00])
cat3_level_map = cat3_level_map.insert(600066,[7.92,10.80,14.60,19.00,23.46,26.80,29.25,32.44,39.80])
cat3_level_map = cat3_level_map.insert(600082,[5.81,7.80,10.26,11.80,13.80,15.80,18.80,21.80,27.50])
cat3_level_map = cat3_level_map.insert(600090,[2.80,10.80,13.80,18.80,22.94,27.80,32.40,39.60,56.80])
cat3_level_map = cat3_level_map.insert(600092,[5.20,7.50,9.80,11.80,14.80,19.80,26.80,34.00,43.50])
cat3_level_map = cat3_level_map.insert(600095,[17.70,22.50,24.90,26.60,29.20,32.00,37.30,47.00,113.00])
cat3_level_map = cat3_level_map.insert(600097,[15.20,21.50,24.80,26.90,28.00,31.00,36.00,46.80,98.40])
cat3_level_map = cat3_level_map.insert(600101,[17.40,21.00,24.50,26.98,31.20,35.80,41.40,49.10,69.80])
cat3_level_map = cat3_level_map.insert(602324,[138.00,318.00,429.00,549.00,659.00,799.00,959.00,1249.00,1699.00])
cat3_level_map = cat3_level_map.insert(602456,[1777.50,1935.00,1998.00,2079.00,2298.00,2456.10,2674.00,2844.24,3016.24])
cat3_level_map = cat3_level_map.insert(605062,[21.20,24.10,30.20,34.00,35.20,38.00,42.10,55.50,82.00])
cat3_level_map = cat3_level_map.insert(605140,[84.60,115.20,142.20,158.00,188.00,199.00,216.00,236.00,264.10])
cat3_level_map = cat3_level_map.insert(605152,[73.40,86.00,102.50,129.00,199.00,249.00,352.00,659.00,1299.00])
cat3_level_map = cat3_level_map.insert(605178,[28.92,34.11,39.99,46.00,55.00,66.00,84.00,112.00,138.00])
cat3_level_map = cat3_level_map.insert(605191,[9.79,12.50,14.23,17.39,21.80,24.80,29.90,37.80,49.90])
cat3_level_map = cat3_level_map.insert(605316,[529.00,675.12,818.05,858.35,895.00,979.00,4819.90,7436.80,10510.12])
cat3_level_map = cat3_level_map.insert(605358,[40.20,47.00,48.30,50.00,50.00,53.00,53.00,53.00,59.00])
