#!/usr/bin/env python
# coding=utf-8

class FeatureConfig():
    UID_FEAT = 'sparse_1'
    USER_FEATS = list(['sparse_'+ str(u) for u in (set(list(range(2, 36))) - set([4, 16, 17, 23, 24, 25, 26, 27, 29, 31, 33, 35]))])

    GOODS_ID_FEAT = 'sparse_601'
    GOODS_SPU_ID_FEAT = 'sparse_602'
    GOODS_FEATS = ['sparse_'+ str(g) for g in [602] + list(range(609, 615)) + list(range(617, 622))]

    USER_ITEM_FEATS = ['sparse_386', 'sparse_732', 'sparse_704', 'sparse_1001', 'sparse_1003', 'sparse_1402', 'sparse_320', 'sparse_323', 'sparse_703', 'sparse_763', 'sparse_711', 'sparse_742']
    QUERY_ITEM_FEATS = ['sparse_754', 'sparse_1102', 'sparse_1034', 'sparse_1035', 'sparse_1118', 'sparse_1033', 'sparse_1119', 'sparse_390', 'sparse_1051']
    CONTEXT_ITEMS = ['sparse_1029']

    CONTEXT_FEATS = ['sparse_'+ str(g) for g in [201, 202, 203, 206] + list(range(208, 212))]

    QUERY_ID_FEAT = 'sparse_101'
    QUERY_FEATS = ['sparse_'+ str(q) for q in list(range(111, 115))]

    #XX_feat_list = (XX_feat_list & XX_WHITE_LIST) if XX_WHITE_LIST else XX_feat_list - XX_BLACK_LIST
    SPARSE_MASK_ALL = False
    SPARSE_WHITE_LIST = []
    SPARSE_BLACK_LIST = ['sparse_4', 'sparse_201', 'sparse_214', 'sparse_216', 'sparse_663', 'sparse_908', 'sparse_7', 'sparse_114', 'sparse_663', 'sparse_701', 'sparse_702', 'sparse_1104', 'sparse_1118', 'sparse_1119', 'sparse_1120',]

    SPARSE_SEQ_MASK_ALL = False
    SPARSE_SEQ_WHITE_LIST = []
    SPARSE_SEQ_BLACK_LIST = ['sparse_seq_qry', 'sparse_seq_prefer_sellpoint', 'sparse_seq_spu_style', 'sparse_seq_prefer_style']

    DENSE_MASK_ALL = True
    DENSE_WHITE_LIST = []
    DENSE_BLACK_LIST = []

    DENSE_SEQ_MASK_ALL = True
    DENSE_SEQ_WHITE_LIST = []
    DENSE_SEQ_BLACK_LIST = []
    
    DCN_SEQ = ['sparse_seq_rt_clk_cat3_cat3',
'sparse_seq_fb_clkrt_g',
'sparse_seq_clk_samecat3_spu_rt',
'sparse_seq_rt_clk_cat3_brandsn_brandsn',
'sparse_seq_cat3_query_seg_lst',
'sparse_seq_rt_clk_brandsn_brandsn',
'sparse_seq_clkrt_g',
'sparse_seq_query_seg_lst',
'sparse_seq_query_feedback_same_cat3_clk_gid',
'sparse_seq_clkrt_c',
'sparse_seq_clk_cat3_brandsn_brandsn_long',
'sparse_seq_spu_sellpoint',
'sparse_seq_clk_samebrandsn_spu_long',
'sparse_seq_clk_samecat3_spu_long',
'sparse_seq_ord_cat3_long',
'sparse_seq_fb_clkrt_s',
'sparse_seq_clk_samecat3_brandsn_rt',
'sparse_seq_cart_cat3_brandsn_brandsn_long',
'sparse_seq_rt_cart_cat3_cat3',
'sparse_seq_clkrt_s',
'sparse_seq_clk_samebrandsn_spu_rt',
'sparse_seq_ord_spuid_long',
'sparse_seq_crtrt_c',
'sparse_seq_fb_clkrt_b',
'sparse_seq_prefer_cat3',
'sparse_seq_clkrt_b',
'sparse_seq_size',
'sparse_seq_query_brand_seg_list',
'sparse_seq_clk_samebrandsn_cat3_rt',
'sparse_seq_query_feedback_same_cat3_clk_spu',
'sparse_seq_color',
'sparse_seq_cart_samebrandsn_spu_long',
'sparse_seq_cart_samecat3_spu_long',
'sparse_seq_ord_brsn_long',
'sparse_seq_query_feedback_same_cat3_cart_brand',
'sparse_seq_cat3_prop_lst',
'sparse_seq_col_spuid_long',
'sparse_seq_query_feedback_same_cat3_clk_brand',
'sparse_seq_lke_b',
'sparse_seq_spu_gender',
'sparse_seq_cart_spuid_long',
'sparse_seq_cart_samebrandsn_cat3_long',
'sparse_seq_query_feedback_same_cat3_cart_spu',
'sparse_seq_clk_spuid_long',
'sparse_seq_rt_cart_brandsn_brandsn',
'sparse_seq_order_cat3_cat3_long',
'sparse_seq_clk_samebrandsn_cat3_long',
'sparse_seq_query_seg_list_brand_gender',
'sparse_seq_decart_brandsn_brandsn_long',
'sparse_seq_cart_brsn_long',
'sparse_seq_col_brsn_long',
'sparse_seq_return_cat3_cat3_long',
'sparse_seq_decart_cat3_cat3_long',
'sparse_seq_order_brandsn_brandsn_long',
'sparse_seq_lkert_s',
'sparse_seq_cart_samecat3_brandsn_long',
'sparse_seq_col_cat3_long',
'sparse_seq_clk_cat3_long',
'sparse_seq_clk_brsn_long',
'sparse_seq_query_feedback_same_cat3_lik_spu',
'sparse_seq_fb_crtrt_s',
'sparse_seq_cart_cat3_cat3_long',
'sparse_seq_query_seg_list_cat3_gender',
'sparse_seq_rt_cart_spuid',
'sparse_seq_cart_brandsn_brandsn_long',
'sparse_seq_cart_cat3_long',
'sparse_seq_query_feedback_same_cat3_lik_brand',
'sparse_seq_main_prod',
'sparse_seq_fb_lkert_s',
'sparse_seq_rt_cart_brid',
'sparse_seq_lk_sn_brsn_recent',
'sparse_seq_lk_brandsn_brandsn_recent',
'sparse_seq_qfb_c',
'sparse_seq_clk_samecat3_brandsn_long',
'sparse_seq_delcollect_cat3_cat3_long',
'sparse_seq_decart_samebrandsn_spu_long',
'sparse_seq_decart_samecat3_spu_long',
'sparse_seq_clk_brandsn_brandsn_long',
'sparse_seq_delcollect_samecat3_spu_long',
'sparse_seq_qfb_m_c',]
    
    
    
    
    # new: old
    WARMUP_VARIABLE_MAP = {
        "rec_emb_variable":'emb_variable_16',
    }
