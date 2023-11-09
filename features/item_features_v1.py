from fepie.frontend.api import *
from fepie.frontend.ast.repeated import F32List
from fepie.frontend.ast.save import FeatureExtract

from schema.search_item_extra import SearchItemExtraSchema


def create_item_features(item: SearchItemExtraSchema, fe: FeatureExtract, tag=''):
    features = dict()

    # Item
    features_item = {
        # sparse 点击序使用的id特征
        f"sparse_goods_id{tag}": sparse(item.goods_id, col_id=301),  # goods_id
        f"sparse_spu_id{tag}": sparse(item.spu_id, col_id=302),  # spu_id
        f"sparse_cat3_id{tag}": sparse(item.cat3_id, col_id=305),  # 三级类目id
        f"sparse_brandsn{tag}": sparse(item.brandsn, col_id=306),  # 品牌sn
        f"sparse_brandsn_level{tag}": sparse(item.brandsn_level, col_id=307),  # 品牌等级
        f"sparse_is_new{tag}": sparse(item.is_new, col_id=308),  # 是否新款
        f"sparse_is_hot{tag}": sparse(item.is_hot, col_id=309),  # 是否爆款
        f"sparse_is_vip_special{tag}": sparse(item.is_vip_special, col_id=310),  # 是否唯品会专供
        f"sparse_seq_spu_age{tag}": sparse_seq(item.spu_age, col_id=311, fixed_length=50),  # 商品适用年龄
        f"sparse_seq_spu_season{tag}": sparse_seq(item.suit_season, col_id=312, fixed_length=50),  # 商品适用季节
        f"sparse_seq_spu_words{tag}": sparse_seq(item.spu_item, col_id=313, fixed_length=50),  # 商品物品词
        f"sparse_seq_spu_sellpoint{tag}": sparse_seq(item.spu_info.spu_sellpoint, col_id=314, fixed_length=50),  # 商品卖点
        f"sparse_seq_spu_main_prod_id{tag}": sparse_seq(item.spu_info.main_prod_id_st, col_id=315, fixed_length=50),  # 商品主产品词id
        f"sparse_seq_spu_ext_prod_id{tag}": sparse_seq(item.spu_info.ext_prod_id_lst, col_id=316, fixed_length=50),  # 商品副产品词id
        f"sparse_seq_spu_prop_id{tag}": sparse_seq(item.spu_info.property_id_lst, col_id=317, fixed_length=50),  # 商品属性词id
        f"sparse_seq_item_pic_color{tag}": sparse_seq(item.pic_info.color, col_id=318, fixed_length=50),  # 商品颜色
        f"sparse_seq_item_pic_size{tag}": sparse_seq(item.pic_info.size, col_id=319, fixed_length=50),  # 商品尺码
        f"sparse_has_video{tag}": sparse(item.pic_info.has_video, col_id=320),
        f"sparse_pic_num{tag}": sparse(segment(item.pic_info.pic_num, [0, 1, 2, 3, 4, 10, 20, 50, 100], start=-1), col_id=321),
        f"sparse_cd_level{tag}": sparse(item.cd_level, col_id=322),  # 穿戴品牌等级
        f"sparse_bp_level{tag}": sparse(item.bp_level, col_id=323),  # 标品品牌等级
        f"sparse_cat2_price{tag}": sparse(
            item.cat2_id,
            segment(item.goods_price_info.arrival_price, bucket=[0.000001, 25.0, 36.0, 47.4, 59.0, 69.0, 80.0, 94.0, 107.0, 121.0, 139.0, 158.0, 179.0, 205.02, 241.0, 288.0, 349.0, 444.6, 599.0, 999.0], start=-1),
            col_id=324
        ),

        f"sparse_pv_ctr_smooth{tag}": sparse(item.bucket_pv_ctr_smooth, col_id=325),
        f"sparse_pv_car_smooth{tag}": sparse(item.bucket_pv_car_smooth, col_id=326),
        f"sparse_pv_cvr_smooth{tag}": sparse(item.bucket_pv_cvr_smooth, col_id=327),
        f"sparse_pv_ctcvr_smooth{tag}": sparse(item.bucket_pv_ctcvr_smooth, col_id=328),

        f"sparse_pv_ctr_30d{tag}": sparse(item.bucket_pv_ctr_30d, col_id=329),
        f"sparse_pv_car_30d{tag}": sparse(item.bucket_pv_car_30d, col_id=330),
        f"sparse_pv_cvr_30d{tag}": sparse(item.bucket_pv_cvr_30d, col_id=331),
        f"sparse_pv_ctcvr_30d{tag}": sparse(item.bucket_pv_ctcvr_30d, col_id=332),

        f"sparse_pv_ctr_5d{tag}": sparse(item.bucket_pv_ctr_5d, col_id=333),
        f"sparse_pv_car_5d{tag}": sparse(item.bucket_pv_car_5d, col_id=334),
        f"sparse_pv_cvr_5d{tag}": sparse(item.bucket_pv_cvr_5d, col_id=335),
        f"sparse_pv_ctcvr_5d{tag}": sparse(item.bucket_pv_ctcvr_5d, col_id=336),

        f"dense_seq_item_emb_w2v_word{tag}": F32List.variable(size=128).assign(item.w2v_word_mean).padding(0.0),  # 商品标题 W2V向量 词粒度mean
        f"dense_seq_item_emb_w2v_char{tag}": F32List.variable(size=128).assign(item.w2v_char_mean).padding(0.0),  # 商品标题 W2V向量 字粒度mean
        f"dense_seq_item_emb_bert{tag}": F32List.variable(size=300).assign(item.bert_emb).padding(0.0),  # 商品标题 BERT向量
        f"sparse_seq_item_wear_tags_mining{tag}": sparse_seq(item.wear_tag_list, col_id=337, fixed_length=50),  # 穿戴类标签挖掘 (细粒度的颜色/版型/风格等标签)
        f"sparse_seq_item_ttl_main_prods{tag}": sparse_seq(item.title_main_prods, col_id=338, fixed_length=50),  # 商品标题NER结果-主产品词
        f"sparse_seq_item_ttl_vice_prods{tag}": sparse_seq(item.title_vice_prods, col_id=339, fixed_length=50),  # 商品标题NER结果-副产品词
        f"sparse_seq_item_ttl_props{tag}": sparse_seq(item.title_props, col_id=340, fixed_length=50),  # 商品标题NER结果-属性词
        f'sparse_seq_item_title_segs_add{tag}': sparse_seq(item.title_segs_add, col_id=341, fixed_length=50),

        f"sparse_seq_item_1gram{tag}": sparse_seq(item.unigram_list, col_id=342, fixed_length=50),  # 商品标题 unigram列表
        f"sparse_seq_item_2gram{tag}": sparse_seq(item.bigram_list, col_id=343, fixed_length=50),  # 商品标题 bigram列表
        f"sparse_seq_item_3gram{tag}": sparse_seq(item.trigram_list, col_id=344, fixed_length=50),  # 商品标题 trigram列表

    }

    features.update(features_item)
    fe.save_by_dict(features)
