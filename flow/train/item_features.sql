create table if not exists temp_vip_searecap_sea.ads_search_recall_item_extra_${dt} as
select
    tb_base.goods_id,
    tb_info.spu_id ,
    tb_info.cat3_id ,
    tb_info.cat2_id ,
    tb_info.brandsn ,
    tb_info.brandsn_level ,
    tb_info.arrival_price ,
    tb_info.has_video ,
    tb_info.pic_num ,
    tb_info.color ,
    tb_info.size ,
    tb_info.comments_satisfied_ratio ,
    tb_info.spu_age ,
    tb_info.gender ,
    tb_info.suit_season ,
    tb_info.spu_item ,
    tb_info.spu_sellpoint  ,
    tb_info.is_new ,
    tb_info.is_hot ,
    tb_info.is_vip_special,
    tb_info.property_id_lst ,
    tb_info.main_prod_id_st ,
    tb_info.ext_prod_id_lst ,
    tb_info.cd_level ,
    tb_info.bp_level ,
    tb_info.spu_applicable_gender ,
    tb_info.cat1_brand_label ,
    tb_info.title_seg_list ,
    tb_info.mining_tags ,
    tb_info.image_feature_emb ,
    tb_info.cat3_important_tag ,
    tb_info.relate_cat3_list_v2 ,
    tb_info.relate_brand_list,
    bucket_pv_ctr_smooth,
    bucket_pv_car_smooth,
    bucket_pv_cvr_smooth,
    bucket_pv_ctcvr_smooth,
    bucket_uv_ctr_smooth,
    bucket_uv_car_smooth,
    bucket_uv_cvr_smooth,
    bucket_uv_ctcvr_smooth,
    bucket_pv_ctr_30d,
    bucket_pv_car_30d,
    bucket_pv_cvr_30d,
    bucket_pv_ctcvr_30d,
    bucket_pv_ctr_5d,
    bucket_pv_car_5d,
    bucket_pv_cvr_5d,
    bucket_pv_ctcvr_5d,
    bucket_pv_ctr_1d,
    bucket_pv_car_1d,
    bucket_pv_cvr_1d,
    bucket_pv_ctcvr_1d,
    title_segs,
    title_main_prods,
    title_vice_prods,
    title_props,
    add_main_prods,
    add_vice_prods,
    add_props,
    spu_qry_terms,
    w2v_word_mean,
    w2v_char_mean,
    bert_emb,
    wear_tag_list
from
(
	select
		goods_id
	from vip_searecap_sea.ads_search_item_daily_statistic
	where dt = '${dt}'
)as tb_base
left join
(
	select
		goods_id,
		spu_id ,
		cat3_id ,
		cat2_id ,
		brandsn ,
		brandsn_level ,
		arrival_price ,
		has_video ,
		pic_num ,
		color ,
		size ,
		comments_satisfied_ratio ,
		spu_age ,
		gender ,
		suit_season ,
		spu_item ,
		spu_sellpoint  ,
		is_new ,
		is_hot ,
		is_vip_special,
		property_id_lst ,
		main_prod_id_st ,
		ext_prod_id_lst ,
		cd_level ,
		bp_level ,
		spu_applicable_gender ,
		cat1_brand_label ,
		title_seg_list ,
		mining_tags ,
		image_feature_emb ,
		cat3_important_tag ,
		relate_cat3_list_v2 ,
		relate_brand_list
	from vipreco.ads_item_entity
	where dt = '${dt}'
)as tb_info on tb_base.goods_id = tb_info.goods_id
left join
(
	select
        tb_a.goods_id,
        bucket_pv_ctr_smooth,
        bucket_pv_car_smooth,
        bucket_pv_cvr_smooth,
        bucket_pv_ctcvr_smooth,
        bucket_uv_ctr_smooth,
        bucket_uv_car_smooth,
        bucket_uv_cvr_smooth,
        bucket_uv_ctcvr_smooth,
        bucket_pv_ctr_30d,
        bucket_pv_car_30d,
        bucket_pv_cvr_30d,
        bucket_pv_ctcvr_30d,
        bucket_pv_ctr_5d,
        bucket_pv_car_5d,
        bucket_pv_cvr_5d,
        bucket_pv_ctcvr_5d,
        bucket_pv_ctr_1d,
        bucket_pv_car_1d,
        bucket_pv_cvr_1d,
        bucket_pv_ctcvr_1d
    from
    (
        select
            goods_id,
            ntile(20) over(partition by 1 order by pv_ctr_smooth) as bucket_pv_ctr_smooth,
            ntile(20) over(partition by 1 order by pv_car_smooth) as bucket_pv_car_smooth,
            ntile(20) over(partition by 1 order by pv_cvr_smooth) as bucket_pv_cvr_smooth,
            ntile(20) over(partition by 1 order by pv_ctcvr_smooth) as bucket_pv_ctcvr_smooth
        from vip_searecap_sea.ads_search_item_statistic_smooth
        where dt = '${dt}'
    )as tb_a
    left join
    (
        select
            goods_id,
            ntile(20) over(partition by 1 order by uv_ctr_smooth) as bucket_uv_ctr_smooth,
            ntile(20) over(partition by 1 order by uv_car_smooth) as bucket_uv_car_smooth,
            ntile(20) over(partition by 1 order by uv_cvr_smooth) as bucket_uv_cvr_smooth,
            ntile(20) over(partition by 1 order by uv_ctcvr_smooth) as bucket_uv_ctcvr_smooth
        from vip_searecap_sea.ads_search_item_statistic_smooth
        where dt = '${dt}'
    )as tb_b on tb_a.goods_id = tb_b.goods_id
    left join
    (
        select
            goods_id,
            ntile(20) over(partition by 1 order by pv_ctr_30d) as bucket_pv_ctr_30d,
            ntile(20) over(partition by 1 order by pv_car_30d) as bucket_pv_car_30d,
            ntile(20) over(partition by 1 order by pv_cvr_30d) as bucket_pv_cvr_30d,
            ntile(20) over(partition by 1 order by pv_ctcvr_30d) as bucket_pv_ctcvr_30d
        from vip_searecap_sea.ads_search_item_statistic_smooth
        where dt = '${dt}'
    )as tb_c on tb_a.goods_id = tb_c.goods_id
    left join
    (
        select
            goods_id,
            ntile(20) over(partition by 1 order by pv_ctr_5d) as bucket_pv_ctr_5d,
            ntile(20) over(partition by 1 order by pv_car_5d) as bucket_pv_car_5d,
            ntile(20) over(partition by 1 order by pv_cvr_5d) as bucket_pv_cvr_5d,
            ntile(20) over(partition by 1 order by pv_ctcvr_5d) as bucket_pv_ctcvr_5d
        from vip_searecap_sea.ads_search_item_statistic_smooth
        where dt = '${dt}'
    )as tb_d on tb_a.goods_id = tb_d.goods_id
    left join
    (
        select
            goods_id,
            ntile(20) over(partition by 1 order by pv_ctr_1d) as bucket_pv_ctr_1d,
            ntile(20) over(partition by 1 order by pv_car_1d) as bucket_pv_car_1d,
            ntile(20) over(partition by 1 order by pv_cvr_1d) as bucket_pv_cvr_1d,
            ntile(20) over(partition by 1 order by pv_ctcvr_1d) as bucket_pv_ctcvr_1d
        from vip_searecap_sea.ads_search_item_statistic_smooth
        where dt = '${dt}'
    )as tb_e on tb_a.goods_id = tb_e.goods_id
)as tb_stat on tb_base.goods_id = tb_stat.goods_id
left join
(
    select
        spu_id,
        vector_2 as w2v_word_mean,
        vector_4 as w2v_char_mean
    from vipreco.ads_log_spu_embedding
    where dt = '${dt}'
)as tb_spu_emb on tb_info.spu_id = tb_spu_emb.spu_id
left join
(
    select
        cast(id as bigint) as goods_id,
        first(embedding) as bert_emb
    from temp_vip_intelliap_crec_nlp.crec_nlp_relevance_model_vec_item_4wx_train_v2_d300
    where dt = '${dt}' and embedding is not null and length(embedding) > 100
    group by id
)as tb_bert on tb_base.goods_id = tb_bert.goods_id
left join
(
    select
        goods_id,
        title_segs,
        title_main_prods,
        title_vice_prods,
        title_props,
        add_main_prods,
        add_vice_prods,
        add_props,
        spu_qry_terms
    from vipreco.ads_search_rel_item_main_tags_v3
    where dt = '${dt}'
)as tb_text on tb_base.goods_id = tb_text.goods_id
left join
(
    select
        goods_id,
        collect_set(wear_tag) as wear_tag_list
    from
    (
        select
            goods_id,
            concat_ws('_', cast(tag_group_id as string), cast(tag_id as string)) as wear_tag
        from vipup.ads_udb_input_goods_tags
        where dt = '${dt}'
        and from_table in ('temp_science.goods_color_tag_udb_input', 'vipscience.ads_style_goods_1d', 'vipscience.ads_goods_id_banxing')
    ) a
    group by goods_id
)as tb_tag on tb_base.goods_id = tb_tag.goods_id