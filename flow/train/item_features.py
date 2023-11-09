import warnings

import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, StructField, StructType, ArrayType, BinaryType

warnings.filterwarnings('ignore')
import sys, os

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
        ngram.append(ttl[i:i + n])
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

    item_entity = search_item_extra.SearchItemExtra()
    item_entity.goods_id = row[0]
    item_entity.spu_id = row[1] if row[1] is not None else 9999999
    item_entity.cat3_id = row[2] if row[2] is not None else 9999999
    item_entity.brandsn = row[3] if row[3] is not None else 9999999
    item_entity.brandsn_level = row[4] if row[4] is not None else '-1'
    item_entity.is_new = row[5] if row[5] is not None else 9999999
    item_entity.is_hot = row[6] if row[6] is not None else 9999999
    item_entity.is_vip_special = row[7] if row[7] is not None else 9999999
    item_entity.spu_age.extend(row[8] if row[8] is not None else [])
    item_entity.gender.extend(row[9] if row[9] is not None else [])
    item_entity.suit_season.extend(row[10] if row[10] is not None else [])
    item_entity.spu_item.extend(row[11] if row[11] is not None else [])
    item_entity.spu_sellpoint.extend(row[12] if row[12] is not None else [])
    item_entity.main_prod_id_st.extend(row[13] if row[13] is not None else [])
    item_entity.ext_prod_id_lst.extend(row[14] if row[14] is not None else [])
    item_entity.property_id_lst.extend(row[15] if row[15] is not None else [])
    item_entity.color.extend(row[16] if row[16] is not None else [])
    item_entity.size.extend(row[17] if row[17] is not None else [])
    item_entity.has_video = row[18] if row[18] is not None else 9999999
    item_entity.pic_num = row[19] if row[19] is not None else 9999999
    item_entity.cd_level = row[20] if row[20] is not None else 9999999
    item_entity.bp_level = row[21] if row[21] is not None else 9999999
    item_entity.arrival_price = row[22] if row[22] is not None else 0.
    item_entity.bucket_pv_ctr_smooth = row[23] if row[23] is not None else 9999999
    item_entity.bucket_pv_car_smooth = row[24] if row[24] is not None else 9999999
    item_entity.bucket_pv_cvr_smooth = row[25] if row[25] is not None else 9999999
    item_entity.bucket_pv_ctcvr_smooth = row[26] if row[26] is not None else 9999999
    item_entity.bucket_pv_ctr_30d = row[27] if row[27] is not None else 9999999
    item_entity.bucket_pv_car_30d = row[28] if row[28] is not None else 9999999
    item_entity.bucket_pv_cvr_30d = row[29] if row[29] is not None else 9999999
    item_entity.bucket_pv_ctcvr_30d = row[30] if row[30] is not None else 9999999
    item_entity.bucket_pv_ctr_5d = row[31] if row[31] is not None else 9999999
    item_entity.bucket_pv_car_5d = row[32] if row[32] is not None else 9999999
    item_entity.bucket_pv_cvr_5d = row[33] if row[33] is not None else 9999999
    item_entity.bucket_pv_ctcvr_5d = row[34] if row[34] is not None else 9999999
    item_entity.w2v_word_mean.extend(row[35] if row[35] is not None else [])
    item_entity.w2v_char_mean.extend(row[36] if row[36] is not None else [])
    item_entity.bert_emb.extend(list(map(float, row[37].split(","))) if row[37] is not None else [])
    item_entity.wear_tag_list.extend((row[38] if row[38] is not None else [])[:MAX_SEQ_LEN])
    item_entity.title_main_prods.extend(_get_split(row[39])[:MAX_SEQ_LEN])
    item_entity.title_vice_prods.extend(_get_split(row[40])[:MAX_SEQ_LEN])
    item_entity.title_props.extend(_get_split(row[41])[:MAX_SEQ_LEN])
    item_entity.title_segs_add.extend(_get_split(row[42])[:MAX_SEQ_LEN])
    item_entity.unigram_list.extend(row[43][:MAX_SEQ_LEN])
    item_entity.bigram_list.extend(row[44][:MAX_SEQ_LEN])
    item_entity.trigram_list.extend(row[45][:MAX_SEQ_LEN])

    return [str(row[0]), bytearray(item_entity.SerializeToString())]


########################################################################

schema = StructType([
    StructField("id", StringType(), True),
    StructField("value", BinaryType(), True)
])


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


if __name__ == '__main__':
    dt = sys.argv[2]  # 外部传入的日期参数

    sc = SparkSession.builder.appName("Generate item extra").enableHiveSupport().getOrCreate()
    sc.sparkContext.setLogLevel('WARN')
    sc.sparkContext.addPyFile("hdfs://bipcluster08/ai/vip_searecap_sea/user/leo04.zhang/pb/search_item_extra_pb2.py")
    import search_item_extra_pb2 as search_item_extra

    base_sql = """
        select 
            goods_id,
            spu_id,
            cat3_id,
            brandsn,
            brandsn_level,
            is_new,
            is_hot,
            is_vip_special,
            spu_age,
            gender,
            suit_season,
            spu_item,
            spu_sellpoint,
            main_prod_id_st,
            ext_prod_id_lst,
            property_id_lst,
            color,
            size,
            has_video,
            pic_num,
            cd_level,
            bp_level,
            arrival_price,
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
            wear_tag_list,
            title_segs,
            title_main_prods ,
            title_vice_prods ,
            title_props ,
            brand_en,
            brand_ch
        from vip_searecap_sea.ads_search_recall_item_extra_v2
        where dt = '{dt}'
    """.format(dt=dt)
    data = sc.sql(base_sql)
    data = data.repartition(2048).withColumn('title_segs_add', get_title_segs_add(data["title_segs"], data["brand_en"], data["brand_ch"]))
    data = data.drop("title_segs", "brand_en", "brand_ch")
    data = data.withColumn("title_unigram", title_ngram(data["title_segs_add"], F.lit(1)))
    data = data.withColumn("title_bigram", title_ngram(data["title_segs_add"], F.lit(2)))
    data = data.withColumn("title_trigram", title_ngram(data["title_segs_add"], F.lit(3)))
    data.write.mode("overwrite").format('ORC').saveAsTable(f"temp_vip_searecap_sea.leo_check_recall_item_extra_v3_{dt}")
    data = data.rdd.map(pb_serialize).toDF(schema=schema)
    save_path = "hdfs://bipcluster08/ai/search/tess_data/leo04.zhang/entity/{dt}/search_item_extra".format(dt=dt)
    data.write.format("orc").mode("overwrite").save(save_path)
