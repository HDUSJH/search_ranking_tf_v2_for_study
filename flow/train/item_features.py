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


for i, arg in enumerate(sys.argv):
     print("ARG#{}: {}".format(i, arg))

dt = sys.argv[2]

sc = SparkSession.builder.appName("TagsVortex,AggEverything").enableHiveSupport().getOrCreate()
sc.sparkContext.setLogLevel('WARN')

sc.sparkContext.addPyFile("hdfs://bipcluster/user/xin08.wen/spark/ser_item_extra_pb2.py")

import ser_item_extra_pb2 as ser_item_ent_pb2

# 1.读item向量数据: w2v(from甘超, spu粒度), bert(from匡宇, goods_id粒度)
# 2.读item标签数据: 包括商品标签聚合V3(item侧NER结果等), 穿戴精选标签(from迦吟)
# 3.构造n-gram特征: 从item entity的spu标题里构造
# 4.序列化并保存ORC
# ------------------------------------------------------------------------------------

# step1
sql_1_1 = \
    """
    select
        spu_id,
        vector_2 as w2v_word_mean,
        vector_3 as w2v_word_max,
        vector_4 as w2v_char_mean,
        vector_5 as w2v_char_max
    from vipreco.ads_log_spu_embedding
    where dt = '{dt}'
    """.format(dt=dt)

sql_1_2 = \
    """
    select
        cast(id as bigint) as goods_id,
        first(embedding) as bert_emb
    from temp_vip_intelliap_crec_nlp.crec_nlp_relevance_model_vec_item_4wx_train_v2_d300
    where dt = '{dt}'
        and embedding is not null
        and length(embedding) > 100
    group by id
    """.format(dt=dt)

df_w2v_emb = sc.sql(sql_1_1)
df_bert_emb = sc.sql(sql_1_2)


# step2
sql_2_1 = \
    """
    select
        a.*,
        b.brand_en,
        b.brand_ch
    from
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
    ) a
    left join
    (
        select
            merchandise_no as goods_id,
            brand_store_name_en as brand_en,
            brand_store_name_ch as brand_ch
        from viprpdm.dm_prd_normal_merchandise_info
        where dt = '${dt}'
    ) b
    on a.goods_id = b.goods_id
    """.format(
        tb1=HIVE_TAB_ITEM_MAIN_TAGS,
        tb2=HIVE_TAB_ITEM_INFO,
        dt=dt
    )

sql_2_2 = \
    """
    select
        goods_id,
        collect_set(wear_tag) as wear_tag_list
    from
    (
        select
            goods_id,
            concat_ws('_', cast(tag_group_id as string), cast(tag_id as string)) as wear_tag
        from vipup.ads_udb_input_goods_tags
        where dt = '{dt}'
        and from_table in ('temp_science.goods_color_tag_udb_input', 'vipscience.ads_style_goods_1d', 'vipscience.ads_goods_id_banxing')
    ) a
    group by goods_id
    """.format(
        tb=HIVE_TAB_ITEM_UDB_TAGS,
        dt=dt
    )

df_main_tag = sc.sql(sql_2_1)
df_udf_tag = sc.sql(sql_2_2)


# step_3
sql_3 = \
    """
    select
        t1.goods_id,
        t2.w2v_word_mean,
        t2.w2v_word_max,
        t2.w2v_char_mean,
        t2.w2v_char_max,
        t3.bert_emb,
        t4.title_main_prods,
        t4.title_vice_prods,
        t4.title_props,
        t4.add_main_prods,
        t4.add_vice_prods,
        t4.add_props,
        t4.spu_qry_terms,
        t5.wear_tag_list,
        t4.title_segs,
        t4.brand_en,
        t4.brand_ch
    from
    (
        select goods_id, spu_id from {tb} where dt = '{dt}'
    ) t1
    left join
    (
        select * from temp_table_df_w2v_emb
    ) t2
    on t1.spu_id = t2.spu_id
    left join
    (
        select * from temp_table_df_bert_emb
    ) t3
    on t1.goods_id = t3.id
    left join
    (
        select * from temp_table_df_main_tag
    ) t4
    on t1.goods_id = t4.goods_id
    left join
    (
        select * from temp_table_df_udf_tag
    ) t5
    on t1.goods_id = t5.goods_id
    """.format(
        tb=HIVE_TAB_ITEM_ENTITY,
        dt=dt
    )

df_w2v_emb.registerTempTable("temp_table_df_w2v_emb")
df_bert_emb.registerTempTable("temp_table_df_bert_emb")
df_main_tag.registerTempTable("temp_table_df_main_tag")
df_udf_tag.registerTempTable("temp_table_df_udf_tag")

df_item = sc.sql(sql_3)
df_item = df_item.withColumn("title_segs_add", get_title_segs_add(df_item["title_segs"], df_item["brand_en"], df_item["brand_ch"]))
df_item = df_item.drop("title_segs", "brand_en", "brand_ch")

df_item = df_item.withColumn("title_unigram", title_ngram(df_item["title_segs_add"], F.lit(1)))
df_item = df_item.withColumn("title_bigram", title_ngram(df_item["title_segs_add"], F.lit(2)))
df_item = df_item.withColumn("title_trigram", title_ngram(df_item["title_segs_add"], F.lit(3)))


# step4
schema = StructType([
    StructField("id", StringType(), True),
    StructField("value", BinaryType(), True)
])
df_item = df_item.rdd.map(pb_serialize).toDF(schema=schema)


save_path = "hdfs://bipcluster08/ai/search/tess_data/xin08.wen/entity/{}/ser_item_extra".format(dt)
df_item.repartition(200).write.format("orc").mode("overwrite").save(save_path)


########################################################################

try:
    sc.stop()
except:
    pass
