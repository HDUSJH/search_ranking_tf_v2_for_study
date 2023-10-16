#***************************************************************************************************
# ** name: ads_search_recall_cart_sample
# ** description :  
# ** author : leo04.zhang
# ** create_date : 2023-10-11
# ** related_documents : wiki
# ** update log
# ** 2023-10-11  leo04.zhang   新增作业
# ** 
# ** -----------------------------------------------------------------------------------------------
# ** Copyright © 2021 vipdata.vip.vip.com, ALL Rights Reserved.
#***************************************************************************************************

-- 正样本  recall_positive_impression
drop table if exists temp_vip_searecap_sea.ads_search_recall_cart_positive_${dt};
create table if not exists temp_vip_searecap_sea.ads_search_recall_cart_positive_${dt} as
select
    request_id,
    mid,
    user_id,
    item_id,
    a.search_query,
    is_clk,
    is_addcart,
    is_order,
    row_number() over(partition by mid, a.search_query order by rand()) as rank_index
from
(
    select
        request_id,
        mid,
        user_id,
        item_id,
        search_query,
        is_clk,
        is_addcart,
        is_order
    from vip_searecap_sea.ads_search_recall_base_expose_log
    where dt = '${dt}'
        and is_addcart > 0
        and user_id > 0
        and search_query is not null and search_query <> '' and request_id is not null
) a
join
(
    select
        search_query
    from vip_searecap_sea.ads_search_recall_base_expose_log
    where dt = '${dt}' and search_query is not null and search_query <> ''
    group by search_query
    having count(1) > 3
) b on a.search_query = b.search_query;



drop table if exists temp_vip_searecap_sea.ads_search_recall_cart_negative_step1_${dt};
create table if not exists temp_vip_searecap_sea.ads_search_recall_cart_negative_step1_${dt} as
select
    a.mid,
    a.search_query,
    a.item_id,
    b.pos_cnt
from
(
    select
        mid,
        search_query,
        item_id
    from vip_searecap_sea.ads_search_recall_base_expose_log
    where dt = '${dt}' and is_addcart = 0 and is_order = 0
) a
join
(
    select mid, search_query, count(1) as pos_cnt
    from temp_vip_searecap_sea.ads_search_recall_cart_positive_${dt}
    group by mid, search_query
) b on a.mid = b.mid and a.search_query = b.search_query
left join
(
    select
        mid, search_query, item_id
    from temp_vip_searecap_sea.ads_search_recall_cart_positive_${dt}
    group by mid, search_query, item_id
) c on a.mid = c.mid and a.search_query = c.search_query and a.item_id = c.item_id
where c.item_id is null;

drop table if exists temp_vip_searecap_sea.ads_search_recall_cart_negative_${dt};
create table if not exists temp_vip_searecap_sea.ads_search_recall_cart_negative_${dt} as
select
    mid,
    search_query,
    item_id,
    row_num
from
(
    select
        mid,
        search_query,
        item_id,
        pos_cnt,
        row_number() over(partition by mid, search_query order by rand()) as row_num
    from temp_vip_searecap_sea.ads_search_recall_cart_negative_step1_${dt}
)as tb_base
where row_num <= pos_cnt;



drop table if exists temp_vip_searecap_sea.ads_search_recall_cart_sample_${dt};
create table if not exists temp_vip_searecap_sea.ads_search_recall_cart_sample_${dt} as
select
    tb_pos.request_id,
    tb_pos.mid,
    tb_pos.user_id,
    tb_pos.item_id,
    tb_pos.search_query,
    tb_pos.is_clk,
    tb_pos.is_addcart,
    tb_pos.is_order,
    tb_neg.item_id as neg_item_id,
    tb_info.global_neg_item,
    tb_info_2.global_neg_item_2
from
(
    select
        request_id,
        mid,
        user_id,
        item_id,
        search_query,
        is_clk,
        is_addcart,
        is_order,
        rank_index,
        cast(rand() * 5000000 as int) as global_rank_index
    from temp_vip_searecap_sea.ads_search_recall_cart_positive_${dt}
)as tb_pos
inner join
(
    select
        mid,
        search_query,
        item_id,
        row_num
    from temp_vip_searecap_sea.ads_search_recall_cart_negative_${dt}
)as tb_neg on tb_pos.mid = tb_neg.mid and tb_pos.search_query = tb_neg.search_query and tb_pos.rank_index = tb_neg.row_num
left join
(
    select
        goods_id as global_neg_item,
        row_number() over(order by rand()) as rank_index
    from vip_searecap_sea.ads_search_item_statistic_smooth
    where dt = '${dt}'
)as tb_info on tb_pos.global_rank_index = tb_info.rank_index
left join
(
    select
        goods_id as global_neg_item_2,
        row_number() over(order by rand()) as rank_index
    from vip_searecap_sea.ads_search_item_statistic_smooth
    where dt = '${dt}' and order_pv_30d = 0 and cart_pv_30d = 0
)as tb_info_2 on tb_pos.global_rank_index = tb_info_2.rank_index