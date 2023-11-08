from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, FloatType, IntegerType, MapType, StructField, StructType, ArrayType, BinaryType, ByteType, LongType
import pyspark.sql.functions as F

import warnings
warnings.filterwarnings('ignore')
import math, sys, time, os, random, subprocess, datetime, json, re


os.environ['HADOOP_USER_NAME'] = 'hdfs'

HIVE_TAB_SPU_EMB_GC = "vipreco.ads_log_spu_embedding"
HIVE_TAB_BERT_EMB_KY = "temp_vip_intelliap_crec_nlp.crec_nlp_relevance_model_vec_item_4wx_train_v2_d300"
HIVE_TAB_ITEM_MAIN_TAGS = "vipreco.ads_search_rel_item_main_tags_v3"
HIVE_TAB_ITEM_ENTITY = "vipreco.ads_item_entity"
HIVE_TAB_ITEM_INFO = "viprpdm.dm_prd_normal_merchandise_info"
HIVE_TAB_ITEM_UDB_TAGS = "vipup.ads_udb_input_goods_tags"

MAX_SEQ_LEN = 100


@F.udf(ArrayType(StringType()))
def title_ngram(ttl, n):
    # unigram: "一二三" -> ["一", "二", "三"]
    # bigram: "一二三" -> ["一二", "二三"], "一" -> ["一"]
    # trigram: "一二三四" -> ["一二三", "二三四"], "一" -> ["一"], "一二" -> ["一二"]
    ttl = ttl.replace(" ", "").replace(",", "")
    if ttl == "":
        return []
    ngram = []
    for i in range(max(1, len(ttl) - n + 1)):
        ngram.append(ttl[i:i+n])
    return ngram


@F.udf(StringType())
def get_title_segs_add(ttl_segs, brand_en, brand_ch):
    ttl_segs_add = ttl_segs if ttl_segs is not None else ""
    ben = brand_en if brand_en is not None else ""
    bch = brand_ch if brand_ch is not None else ""
    if ben != "" and ben not in ttl_segs_add:
        ttl_segs_add = ben + "," + ttl_segs_add
    if bch != "" and bch not in ttl_segs_add:
        ttl_segs_add = bch + "," + ttl_segs_add
    return ttl_segs_add


def pb_serialize(row):

    def _get_split(x):
        return list(set(x.split(","))) if x is not None and x != "" else []

    goods_id = row[0]

    w2v_word_mean = row[1] if row[1] is not None else []
    w2v_word_max = row[2] if row[2] is not None else []
    w2v_char_mean = row[3] if row[3] is not None else []
    w2v_char_max = row[4] if row[4] is not None else []
    bert_rel = list(map(float, row[5].split(","))) if row[5] is not None else []

    ttl_main_prods = _get_split(row[6])
    ttl_vice_prods = _get_split(row[7])
    ttl_props = _get_split(row[8])
    add_main_prods = _get_split(row[9])
    add_vice_prods = _get_split(row[10])
    add_props = _get_split(row[11])
    spu_qry_terms = _get_split(row[12])

    wear_tag_list = row[13] if row[13] is not None else []
    ttl_segs_add = _get_split(row[14])
    ttl_1gram = row[15]
    ttl_2gram = row[16]
    ttl_3gram = row[17]

    item_ent = ser_item_ent_pb2.SearchRecallItemExtra()
    item_ent.item_id = goods_id

    item_ent_emb = item_ent.item_emb
    item_ent_emb.emb_w2v_word_mean.extend(w2v_word_mean)
    item_ent_emb.emb_w2v_word_max.extend(w2v_word_max)
    item_ent_emb.emb_w2v_char_mean.extend(w2v_char_mean)
    item_ent_emb.emb_w2v_char_max.extend(w2v_char_max)
    item_ent_emb.emb_bert_rel.extend(bert_rel)

    item_ent_ngram = item_ent.item_title_ngram
    item_ent_ngram.unigram_list.extend(ttl_1gram[:MAX_SEQ_LEN])
    item_ent_ngram.bigram_list.extend(ttl_2gram[:MAX_SEQ_LEN])
    item_ent_ngram.trigram_list.extend(ttl_3gram[:MAX_SEQ_LEN])

    item_ent_tags = item_ent.item_tags
    item_ent_tags.title_words.extend(ttl_segs_add[:MAX_SEQ_LEN])
    item_ent_tags.title_main_prods.extend(ttl_main_prods[:MAX_SEQ_LEN])
    item_ent_tags.title_vice_prods.extend(ttl_vice_prods[:MAX_SEQ_LEN])
    item_ent_tags.title_props.extend(ttl_props[:MAX_SEQ_LEN])
    item_ent_tags.add_main_prods.extend(add_main_prods[:MAX_SEQ_LEN])
    item_ent_tags.add_vice_prods.extend(add_vice_prods[:MAX_SEQ_LEN])
    item_ent_tags.add_props.extend(add_props[:MAX_SEQ_LEN])

    item_ent_tags.clk_qry_terms.extend(spu_qry_terms[:MAX_SEQ_LEN])
    item_ent_tags.wear_tags_mining.extend(wear_tag_list[:MAX_SEQ_LEN])

    return [str(goods_id), bytearray(item_ent.SerializeToString())]


########################################################################


if __name__ == '__main__':
    base_sql = """
        select 
            tb_sample.goods_id,
            tb_base.spu_id ,
            tb_base.cat3_id,
            tb_base.brandsn,
            tb_base.brandsn_level,
            tb_base.is_new,
            tb_base.is_hot,
            tb_base.is_vip_special, 
            tb_base.spu_age,
            tb_base.gender,
            tb_base.suit_season,
            tb_base.spu_item,
            tb_base.spu_sellpoint,
            tb_base.main_prod_id_st,
            tb_base.ext_prod_id_lst,
            tb_base.property_id_lst,
            tb_base.color ,
            tb_base.size,
            tb_base.has_video,
            tb_base.pic_num,
            tb_base.cd_level,
            tb_base.bp_level,
            tb_base.arrival_price,
            bucket_pv_ctr_smooth,
            bucket_pv_car_smooth,
            bucket_pv_cvr_smooth,
            bucket_pv_ctcvr_smooth,
            bucket_pv_ctr_30d,
            bucket_pv_car_30d,
            bucket_pv_cvr_30d,
            bucket_pv_ctcvr_30d,
            bucket_pv_ctr_5d,
            bucket_pv_car_5d,
            bucket_pv_cvr_5d,
            bucket_pv_ctcvr_5d,
            w2v_word_mean,
            w2v_char_mean,
            bert_emb,
            wear_tag_list
            title_segs ,
            title_main_prods ,
            title_vice_prods ,
            title_props 
        from
        (
            select
                goods_id
            from vip_searecap_sea.ads_log_impression_search_groundtruth_cpv_v2_1d_ds
            where dt = '${dt}'
                    and imp_shuffle_flag in (1,2)
                    and user_id is not null and user_id > 0
                    and search_query is not null and search_query <> ''
                    and request_id is not null
            group by goods_id
        )as tb_sample
        left join
        (
            select 
                goods_id,
                spu_info['spu_id'] as spu_id ,
                cat3_id,
                brandsn,
                brandsn_level,
                spu_info['is_new'] as is_new,
                spu_info['is_hot'] as is_hot,
                spu_info['is_vip_special'] as is_vip_special, 
                spu_info['spu_age'] as spu_age,
                spu_info['gender'] as gender,
                spu_info['suit_season'] as suit_season,
                spu_info['spu_item'] as spu_item,
                spu_info['spu_sellpoint'] as spu_sellpoint,
                spu_info['main_prod_id_st'] as main_prod_id_st,
                spu_info['ext_prod_id_lst'] as ext_prod_id_lst,
                spu_info['property_id_lst'] as property_id_lst,
                pic_info['color'] as color ,
                pic_info['size'] as size,
                pic_info['has_video'] as has_video,
                pic_info['pic_num'] as pic_num,
                cd_level,
                bp_level,
                goods_price_info['arrival_price'] as arrival_price
            from vip_searecap.v_ads_common_item_entity
            where dt = '${dt}'
        )as tb_base on tb_sample.goods_id = tb_base.goods_id
        left join
        (
            select
                goods_id,
                ntile(20) over(partition by 1 order by pv_ctr_smooth) as bucket_pv_ctr_smooth,
                ntile(20) over(partition by 1 order by pv_car_smooth) as bucket_pv_car_smooth,
                ntile(20) over(partition by 1 order by pv_cvr_smooth) as bucket_pv_cvr_smooth,
                ntile(20) over(partition by 1 order by pv_ctcvr_smooth) as bucket_pv_ctcvr_smooth
            from vip_searecap_sea.ads_search_item_statistic_smooth
            where dt = '${dt}'
        )as tb_smooth_pv on tb_sample.goods_id = tb_smooth_pv.goods_id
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
        )as tb_30d_pv on tb_sample.goods_id = tb_30d_pv.goods_id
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
        )as tb_5d_pv on tb_sample.goods_id = tb_5d_pv.goods_id
        left join
        (
            select 
                spu_id,
                vector_2 as w2v_word_mean,
                vector_4 as w2v_char_mean
            from vipreco.ads_log_spu_embedding
            where dt = '${dt}'
        )as tb_w2v on tb_base.spu_id = tb_w2v.spu_id
        left join
        (
            select
                cast(id as bigint) as goods_id,
                first(embedding) as bert_emb
            from temp_vip_intelliap_crec_nlp.crec_nlp_relevance_model_vec_item_4wx_train_v2_d300
            where dt = '${dt}'
                and embedding is not null
                and length(embedding) > 100
            group by id
        )as tb_bert on tb_sample.goods_id = tb_bert.goods_id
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
        )as tb_tag on tb_sample.goods_id = tb_tag.goods_id
        left join
        (
            select 
                goods_id,
                title_segs ,
                title_main_prods ,
                title_vice_prods ,
                title_props 
            from
            (
                select 
                    goods_id,
                    row_number() over(partition by goods_id order by rand()) as rank_index,
                    title_segs ,
                    title_main_prods ,
                    title_vice_prods ,
                    title_props 
                from vipreco.ads_search_rel_item_main_tags_v3
                where dt = '${dt}'
            )as tb_base
            where rank_index = 1
        )as tb_title on tb_sample.goods_id = tb_tag.goods_id
    """

dt = sys.argv[2]

sc = SparkSession.builder.appName("TagsVortex,AggEverything").enableHiveSupport().getOrCreate()
sc.sparkContext.setLogLevel('WARN')

sc.sparkContext.addPyFile("hdfs://bipcluster/user/xin08.wen/spark/ser_item_extra_pb2.py")

import ser_item_extra_pb2 as ser_item_ent_pb2
