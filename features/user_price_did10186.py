from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.UserPrice import UserPriceSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.query_process_info import QueryProcessInfoSchema

def create_user_price_feature(user_price: UserPriceSchema,feedback:QueryFeedbackSchema,qp: QueryProcessInfoSchema,fe: FeatureExtract):
    # qf_cat3 = user.cat3_consumption_v2.get(feedback.v3_max_score_cat3_id)；map<uint32, float> cat3_consumption_v2 = 181;
    qf_cat3_uint32 = feedback.v3_max_score_cat3_id
    qf_cat2_uint32 = feedback.v6_max_score_cat2_id
    qf_brand_uint32 = feedback.v3_max_score_brandsn
    qp_seg_string_list = qp.query_seg_lst
    qp_main_string_list = qp.query_proc_intent.main_prod
    qp_ext_string_list = qp.query_proc_intent.ext_prod_lst
    qp_prop_string_list = qp.query_proc_intent.prop_lst
    qp_brandsn_uint64_list = qp.query_proc_intent.brandsn
    qp_ner_string_list = qp.query_process_result.words
    qp_nerm_string_list = qp.query_process_result.ner_main_product_words
    qp_nerp_string_list = qp.query_process_result.ner_property_words
    qp_cat1_uint32 = qp.query_proc_intent.cate1
    qp_cat2_uint32 = qp.query_proc_intent.cate2
    qp_cat3_uint32_list = qp.query_proc_intent.cate3[:50]

    fe.save_by_dict(
        {
            "10186_sparse_seq_user_price_list_14": sparse_seq(user_price.price_list_14,col_id=441,fixed_length=50),
            "sparse_seq_qry_segs": sparse_seq(qp.query_seg_lst, col_id=205, fixed_length=20),  # query分词列表
            "sparse_seq_qry_int_main_prod": sparse_seq(qp.query_proc_intent.main_prod, col_id=206, fixed_length=20),
            "sparse_seq_qry_int_ext_prod": sparse_seq(qp.query_proc_intent.ext_prod_lst, col_id=207, fixed_length=20),
            "sparse_seq_qry_int_props": sparse_seq(qp.query_proc_intent.prop_lst, col_id=208, fixed_length=20),  # 属性词意图
            "sparse_seq_qry_int_brand": sparse_seq(qp.query_proc_intent.brandsn, col_id=209, fixed_length=20),  # 品牌意图
            "sparse_seq_qry_res_crowd": sparse_seq(qp.query_process_result.crowd, col_id=210, fixed_length=20),  # 适用人群
            "sparse_seq_qry_res_cat3": sparse_seq(qp.query_process_result.cat3, col_id=305, fixed_length=20),
            # 全局反馈三级类目
            "sparse_seq_qry_res_cat3_fm": sparse_seq(qp.query_process_result.cat3_female, col_id=212, fixed_length=20),
            # 女性反馈三级类目
            "sparse_seq_qry_res_cat3_m": sparse_seq(qp.query_process_result.cat3_male, col_id=213, fixed_length=20),
            # 男性反馈三级类目


            "sparse_seq_10186_price_list_14": sparse_seq(user_price.price_list_14[:50], 401, fixed_length=50, ),
            "sparse_seq_10186_price_list_30": sparse_seq(user_price.price_list_30[:50], 401, fixed_length=50, ),
            "sparse_seq_10186_price_list_90": sparse_seq(user_price.price_list_90[:50], 401, fixed_length=50, ),

            "sparse_seq_10063_clk_g": sparse_seq(user_rt.user_click_item.item_info[:50],68,fixed_length=50,field_func=lambda x: x.goods_id,),
            "sparse_seq_10063_clk_s": sparse_seq(user_rt.user_click_item.item_info[:50],69,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_clk_c": sparse_seq(user_rt.user_click_item.item_info[:50],70,fixed_length=50,field_func=lambda x: x.ct3_id,),
            "sparse_seq_10063_clk_b": sparse_seq(user_rt.user_click_item.item_info[:50],71,fixed_length=50,field_func=lambda x: x.brand_id,),
            "sparse_seq_10063_lke_s": sparse_seq(user_rt.user_like_item.item_info[:50],72,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_cart_c": sparse_seq(user_rt.user_add_cart_item.item_info[:50],73,fixed_length=50,field_func=lambda x: x.ct3_id,),
            "sparse_seq_10063_cart_b": sparse_seq(user_rt.user_add_cart_item.item_info[:50],74,fixed_length=50,field_func=lambda x: x.brand_id,),
            "sparse_seq_10063_cart_s": sparse_seq(user_rt.user_add_cart_item.item_info[:50],75,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_ord_s": sparse_seq(user_rt.user_order_item.item_info[:50],76,fixed_length=50,field_func=lambda x: x.spu_id,),
            "sparse_seq_10063_ord_c": sparse_seq(user_rt.user_order_item.item_info[:50],77,fixed_length=50,field_func=lambda x: x.ct3_id,),
            "sparse_seq_10063_ord_b": sparse_seq(user_rt.user_order_item.item_info[:50],78,fixed_length=50,field_func=lambda x: x.brand_id,),
            "sparse_seq_10063_lke_b": sparse_seq(user_rt.user_like_brand.brand_id[:50],79,fixed_length=50,),
            "sparse_seq_10063_lke_c": sparse_seq(user_rt.user_like_ct3.ct3_id[:50],80,fixed_length=50,),
            "sparse_seq_10063_qry": sparse_seq(user_rt.user_query_info.query_info[:50],81,fixed_length=50,field_func=lambda x: x.query,),
        }
    )
