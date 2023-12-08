insert overwrite table vip_searecap_sea.ads_ads_recall_cart_sample_enhanced partition(dt = '${dt}')
select
    request_id,
    mid,
    user_id,
    item_id,
    tb_base.search_query,
    is_clk,
    is_addcart,
    is_order,
    cat2_set,
    cat3_set,
    rand() as rand_data,
    cart_pv,
    cart_pv_rate,
    sample_rate
from
(

    select
        request_id,
        user_mid as mid,
        user_id,
        goods_id  as item_id,
        search_query,
        is_clk,
        is_spu_addcart as is_addcart,
        is_spu_order as is_order
    from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
    where dt = '${dt}'
        and imp_shuffle_flag in (1,2)
        and user_id is not null and user_id > 0
        and search_query is not null and search_query <> ''
        and request_id is not null
        and length(search_query) <= 66
    union all
    select
        request_id ,
        mid ,
        user_id ,
        item_id ,
        new_search_query as search_query,
        is_clk,
        is_addcart ,
        is_order
    from temp_vip_searecap_sea.rec_vec_qi_imp_syn_sql_v4_${dt}_p8
    where rewrite_type <> 'ori'
        and user_id is not null and user_id > 0
        and new_search_query is not null and new_search_query <> ''
        and request_id is not null
        and length(new_search_query) <= 66
)as tb_base
inner join
(
    select
        search_query
    from
    (
        select search_query
        from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
        where search_query is not null and search_query <> '' and dt = '${dt}'
        union all
        select new_search_query as search_query
        from temp_vip_searecap_sea.rec_vec_qi_imp_syn_sql_v4_${dt}_p8
        where rewrite_type <> 'ori'
            and new_search_query is not null and new_search_query <> ''
    )as tb_base
    group by search_query
    having count(*) > 3
) as tb_filter on tb_base.search_query = tb_filter.search_query
left join
(
    select
        search_query,
        collect_set(cat2_id) as cat2_set,
        collect_set(cat3_id) as cat3_set
    from
    (
        select
            goods_id  as item_id,
            search_query
        from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
        where dt = '${dt}'
            and imp_shuffle_flag in (1,2)
            and user_id is not null and user_id > 0
            and search_query is not null and search_query <> ''
            and request_id is not null
            and length(search_query) <= 66
        union all
        select
            item_id ,
            new_search_query as search_query
        from temp_vip_searecap_sea.rec_vec_qi_imp_syn_sql_v4_${dt}_p8
        where rewrite_type <> 'ori' and (is_addcart = 1 or is_order = 1)
            and user_id is not null and user_id > 0
            and new_search_query is not null and new_search_query <> ''
            and request_id is not null
            and length(new_search_query) <= 66
    )as tb_base
    inner join
    (
        select
            goods_id,
            cat2_id,
            cat3_id
        from vip_searecap.v_ads_common_item_entity
        where dt = if('20230910' > '${dt}', '20230910', '${dt}')
    )as tb_info on tb_base.item_id = tb_info.goods_id
    group by search_query
)as aaa on tb_base.search_query = aaa.search_query
left join
(
    select
        goods_id,
        cart_pv,
        cart_pv_rate,
        (sqrt(cart_pv_rate/0.00001) + 1) * 0.00001/cart_pv_rate as sample_rate
    from
    (
        select
            goods_id,
            cart_pv,
            cart_pv/(sum(cart_pv) over() + 0.0) as cart_pv_rate
        from
        (
            select
                goods_id,
                if(sum(cart_pv) = 0, 1, sum(cart_pv)) as cart_pv
            from vip_searecap_sea.ads_search_item_daily_statistic
            where dt = '${dt}'
            group by goods_id
        )as tb_base
    )as tb_base
)as tb_info on tb_base.item_id = tb_info.goods_id