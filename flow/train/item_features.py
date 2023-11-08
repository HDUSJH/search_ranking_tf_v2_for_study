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
    item_entity.item_id = row[0]
    item_entity.spu_id = row[1]
    item_entity.cat3_id = row[2]
    item_entity.brandsn = row[3]
    item_entity.brandsn_level = row[4]
    item_entity.is_new = row[5]
    item_entity.is_hot = row[6]
    item_entity.is_vip_special = row[7]
    item_entity.spu_age = row[8]
    item_entity.gender = row[9]
    item_entity.suit_season = row[10]
    item_entity.spu_item = row[11]
    item_entity.spu_sellpoint = row[12]
    item_entity.main_prod_id_st = row[13]
    item_entity.ext_prod_id_lst = row[14]
    item_entity.property_id_lst = row[15]
    item_entity.color = row[16]
    item_entity.size = row[17]
    item_entity.has_video = row[18]
    item_entity.pic_num = row[19]
    item_entity.cd_level = row[20]
    item_entity.bp_level = row[21]
    item_entity.arrival_price = row[22]
    item_entity.bucket_pv_ctr_smooth = row[23]
    item_entity.bucket_pv_car_smooth = row[24]
    item_entity.bucket_pv_cvr_smooth = row[25]
    item_entity.bucket_pv_ctcvr_smooth = row[26]
    item_entity.bucket_pv_ctr_30d = row[27]
    item_entity.bucket_pv_car_30d = row[28]
    item_entity.bucket_pv_cvr_30d = row[29]
    item_entity.bucket_pv_ctcvr_30d = row[30]
    item_entity.bucket_pv_ctr_5d = row[31]
    item_entity.bucket_pv_car_5d = row[32]
    item_entity.bucket_pv_cvr_5d = row[33]
    item_entity.bucket_pv_ctcvr_5d = row[34]
    item_entity.w2v_word_mean = row[35] if row[35] is not None else []
    item_entity.w2v_char_mean = row[36] if row[36] is not None else []
    item_entity.bert_emb = list(map(float, row[37].split(","))) if row[37] is not None else []
    item_entity.wear_tag_list = (row[38] if row[38] is not None else [])[:MAX_SEQ_LEN]
    item_entity.title_main_prods = _get_split(row[39])[:MAX_SEQ_LEN]
    item_entity.title_vice_prods = _get_split(row[40])[:MAX_SEQ_LEN]
    item_entity.title_props = _get_split(row[41])[:MAX_SEQ_LEN]
    item_entity.title_segs_add = _get_split(row[42])[:MAX_SEQ_LEN]
    item_entity.title_unigram = row[43][:MAX_SEQ_LEN]
    item_entity.title_bigram = row[44][:MAX_SEQ_LEN]
    item_entity.title_trigram = row[45][:MAX_SEQ_LEN]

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
    data = data.withColumn('title_segs_add', get_title_segs_add(data["title_segs"], data["brand_en"], data["brand_ch"]))
    data = data.drop("title_segs", "brand_en", "brand_ch")
    data = data.withColumn("title_unigram", title_ngram(data["title_segs_add"], F.lit(1)))
    data = data.withColumn("title_bigram", title_ngram(data["title_segs_add"], F.lit(2)))
    data = data.withColumn("title_trigram", title_ngram(data["title_segs_add"], F.lit(3)))
    data.repartition(2048).write.mode("overwrite").format('ORC').saveAsTable(f"temp_vip_searecap_sea.leo_check_recall_item_extra_v3_{dt}")
    data = data.rdd.map(pb_serialize).toDF(schema=schema)
    save_path = "hdfs://bipcluster08/ai/search/tess_data/leo04.zhang/entity/{dt}/search_item_extra".format(dt=dt)
    data.repartition(2048).write.format("orc").mode("overwrite").save(save_path)
