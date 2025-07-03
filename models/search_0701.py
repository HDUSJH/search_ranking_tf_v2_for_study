#!/usr/bin/env python
# coding=utf-8
import os
import tensorflow as tf
import tensorps_tf as ts
from absl import logging
from datetime import timedelta, datetime
from frameworks.inputs import get_sparse_embedded_0627, get_sparse_seq_embedded, get_dense_feature_input, \
    get_dense_seq_feature_input, label_handler, get_sparse_seq_embedded_0627, get_dense_feature
from layers.dcn import build_cross_net_m
from layers.layer_utils import experts_layer_with_mmoe, build_fc_nets, experts_layer_with_dice
from layers.senet import build_senet_v2
from layers.embedding_look_up import sparse_embedding_lookup, sparse_seq_embedding_lookup
from utils.model_utils import get_optimizer, extract_fea, remove_attn_feas
from tensorps_tf.python.training import distributed_utils


def cal_seq_att_detail(rtclk_attention_v_emb, rtclk_attention_qk_emb, units, scope):
    net = rtclk_attention_qk_emb
    for idx, unit in enumerate(units):
        net = tf.compat.v1.layers.dense(inputs=net,
                                        units=unit,
                                        activation=tf.nn.relu,
                                        use_bias=True,
                                        name="att_mlp_{}_{}".format(idx, scope))
    att_w = tf.compat.v1.layers.dense(inputs=net,
                                      units=1,
                                      activation=tf.math.sigmoid,
                                      use_bias=True,
                                      name="att_mlp_out_{}".format(scope))
    att_wo = tf.squeeze(att_w, axis=2)
    att_w2 = tf.expand_dims(att_wo, axis=1)
    att_emb = tf.squeeze(tf.matmul(att_w2, rtclk_attention_v_emb), axis=1)
    # att_emb=tf.compat.v1.Print(att_emb,[att_w,rtclk_attention_v_emb,att_emb,
    #                        rtclk_attention_qk_emb],message='cal_seq_att_detail_'+scope,summarize=100)
    return att_emb, att_wo


def tran_att_w_to_emb(rclk_att_w0, rtclk_goods, attn_w_emb_variable, batch_size):
    rclk_att_w = tf.stop_gradient(rclk_att_w0 * tf.cast(tf.not_equal(rtclk_goods, 0), tf.float32))

    # rclk_att_w_bk=tf.cast(tf.math.ceil(rclk_att_w*20.0),tf.int32)
    # c=tf.tile(tf.constant([[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]]),[batch_size,1])
    # rclk_att_w_bk=tf.concat([rclk_att_w_bk,c],axis=-1)
    # hist_w=tf.reshape(tf.cast( tf.math.bincount(rclk_att_w_bk,axis=-1),tf.float32)-1,[batch_size,21])*0.01

    rclk_att_w1 = tf.cast(tf.math.ceil(50 * tf.math.reduce_sum(rclk_att_w, axis=1)), tf.int64) + 100
    rclk_att_w2 = tf.cast(tf.math.ceil(50 * tf.math.reduce_max(rclk_att_w, axis=1)), tf.int64)

    emb1 = ts.embedding_lookup_ops.embedding_lookup(
        params=attn_w_emb_variable,
        ids=rclk_att_w1,
        name="attn_w_embedding_lookup")
    emb2 = ts.embedding_lookup_ops.embedding_lookup(
        params=attn_w_emb_variable,
        ids=rclk_att_w2,
        name="attn_w_embedding_lookup")
    # emb=tf.compat.v1.Print(emb,[emb,hist_w,rclk_att_w0,
    #                          rtclk_goods],message='tran_att_w',summarize=100)
    return tf.concat([emb1, emb2], axis=-1)


def cal_seq_att(ct2_list, ct3_list, brand_list, ts_gap_list, od_list, page_id_list, price_list_ratio,
                price_list_quantile,
                target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                query_seg_list_mlp_emb_tile,
                attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode, task_yaml,
                scope):
    # logging.info("target_query_emb_tile : {}".format(target_query_emb_tile))#shape=(None, 200, 24), dtype=float32
    # logging.info("target_cate2_tile : {}".format(target_cate2_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_cate3_tile : {}".format(target_cate3_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_brand_tile : {}".format(target_brand_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct2_list : {}".format(ct2_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct3_list : {}".format(ct3_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("brand_list : {}".format(brand_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("ts_gap_list : {}".format(ts_gap_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("od_list : {}".format(od_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("page_id_list : {}".format(page_id_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_ratio : {}".format(price_list_ratio))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_quantile : {}".format(price_list_quantile))#shape=(None, 200, 6), dtype=float32
    # logging.info("query_seg_list_mlp_emb_tile : {}".format(query_seg_list_mlp_emb_tile)) #shape=(None, 200, 48), dtype=float32
    # 新版本attn_emb_look_up
    ct2_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, ct2_list, 'attn_seq_emb_lookup_ct2_list_emb', 0,
                                               batch_size, mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                               'normal', False)
    ct3_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, ct3_list, 'attn_seq_emb_lookup_ct3_list_emb', 0,
                                               batch_size, mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                               'normal', False)
    brand_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, brand_list,
                                                 'attn_seq_emb_lookup_brand_list_emb', 0, batch_size, mode,
                                                 task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal', False)
    ts_gap_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, ts_gap_list,
                                                  'attn_seq_emb_lookup_ts_gap_list_emb', 0, batch_size, mode,
                                                  task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal', False)
    od_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, od_list, 'attn_seq_emb_lookup_od_list_emb', 0,
                                              batch_size, mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                              'normal', False)
    page_id_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, page_id_list,
                                                   'attn_seq_emb_lookup_page_id_list_emb', 0, batch_size, mode,
                                                   task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal', False)
    price_list_ratio_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, price_list_ratio,
                                                       'attn_seq_emb_lookup_price_list_ratio_emb', 0, batch_size, mode,
                                                       task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal',
                                                       False)
    price_list_quantile_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, price_list_quantile,
                                                          'attn_seq_emb_lookup_price_list_quantile_emb', 0, batch_size,
                                                          mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                                          'normal', False)
    # logging.info("target_query_emb_tile : {}".format(target_query_emb_tile))#shape=(None, 200, 24), dtype=float32
    # logging.info("target_cate2_tile : {}".format(target_cate2_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_cate3_tile : {}".format(target_cate3_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_brand_tile : {}".format(target_brand_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct2_list_emb : {}".format(ct2_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct3_list_emb : {}".format(ct3_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("brand_list_emb : {}".format(brand_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("ts_gap_list_emb : {}".format(ts_gap_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("od_list_emb : {}".format(od_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("page_id_list_emb : {}".format(page_id_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_ratio_emb : {}".format(price_list_ratio_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_quantile_emb : {}".format(price_list_quantile_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("query_seg_list_mlp_emb_tile : {}".format(query_seg_list_mlp_emb_tile)) #shape=(None, 200, 48), dtype=float32
    attention_qk_lst = [target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                        ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                        price_list_ratio_emb, price_list_quantile_emb,
                        target_cate2_tile * ct2_list_emb, target_cate3_tile * ct3_list_emb,
                        target_brand_tile * brand_list_emb,
                        query_seg_list_mlp_emb_tile * tf.concat(
                            [target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                             target_cate3_tile], axis=-1),
                        query_seg_list_mlp_emb_tile * tf.concat(
                            [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                             price_list_ratio_emb, price_list_quantile_emb], axis=-1),
                        query_seg_list_mlp_emb_tile * tf.concat(
                            [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                             price_list_ratio_emb, price_list_quantile_emb], axis=-1) * tf.concat(
                            [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                             price_list_ratio_emb, price_list_quantile_emb], axis=-1)]
    attention_qk_emb = tf.concat(attention_qk_lst, axis=-1)
    attention_v_emb = tf.concat(
        [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
         price_list_ratio_emb, price_list_quantile_emb], axis=-1)

    att_out, att_w = cal_seq_att_detail(attention_v_emb, attention_qk_emb, units=[16], scope=scope)
    att_w = tf.stop_gradient(att_w)
    return att_out


def model_fn(features, mode, params):
    logging.info("[DEBUG] params.args.task_steps:{}".format(params.args.task_steps))
    logging.info("features : {}".format(features))
    task_yaml = params.task_yaml
    feature_conf = params.feature_conf

    # 新加的部分1
    attn_feature_list = task_yaml['attn_feature_list']
    redund_feature_list = []
    # batch_size = tf.shape(features['sparse_610'])[0]    # 精排选择一个 level 1的非csr特征，获取 batch_size
    user_id_sparse_id = ['user_10060_sparse_user_id'][0]
    batch_size = tf.shape(features[user_id_sparse_id])[0]
    is_train = (mode == "train")
    if task_yaml['kernel_initializer'] != '':
        kernel_initializer = tf.compat.v1.keras.initializers.get(task_yaml['kernel_initializer'])
    else:
        kernel_initializer = None

    sparse_feat_num = sum([len(sparse_feat) for sparse_feat in list(feature_conf.sparse_feat.values())])
    sparse_seq_num = len(feature_conf.sparse_seq_feat)
    dense_feat_num = len(feature_conf.dense_feat)
    dense_seq_feat_num = len(feature_conf.dense_seq_feat)
    logging.info(
        "debug>>> feature_overview sparse_feat_num:{},sparse_seq_num:{},dense_num:{},dense_seq_num:{},show user_id batch_size: {}".format(
            sparse_feat_num, sparse_seq_num, dense_feat_num, dense_seq_feat_num, batch_size)
    )
    logging.info("debug>>> ------ build embeddings -------")

    if params.args.feature_importance:
        # for auc shuffle - begin
        feature_conf_sparse_feat = []
        for i in list(feature_conf.sparse_feat.values()):
            feature_conf_sparse_feat += i
        total_fea = feature_conf_sparse_feat + feature_conf.sparse_seq_feat
        logging.info("total_fea before sort:{}".format(total_fea))
        total_fea.sort()
        logging.info("total_fea after sort:{}".format(total_fea))
        tf_config = distributed_utils.TFClusterConfig()
        task_number = len(tf_config.worker_cluster) + 1  # not include chief
        epoch = int(len(total_fea) / (task_number + 1)) + 1

        task_index = tf_config.task_index
        if tf_config.task_type == 'worker':
            task_index = task_index + 1
        # t_index=0
        feat_index = task_index + params.args.eval_index * task_yaml[
            "fea_importance_worker_number"]  # + task_number * t_index
        if feat_index >= len(total_fea):
            mask_col = total_fea[0]
        else:
            mask_col = total_fea[feat_index]
        single_auc_feat = mask_col
        logging.info(
            "task_number:{} type:{},index:{},epoch: {},mask fea:{}, feat_index:{}".format(task_number,
                                                                                          tf_config.task_type,
                                                                                          task_index, epoch,
                                                                                          single_auc_feat, feat_index))
        features[single_auc_feat] = tf.random.shuffle(features[single_auc_feat])
        # for auc shuffle - end

    emb_variables = {}
    # 创建embdding_table
    for embedding_size in task_yaml['afm_emb_size']:
        emb_variable = ts.srm_variable.get_variable(name="emb_variable_" + str(embedding_size),
                                                    value_dim=embedding_size,
                                                    initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                    freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                    ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
        emb_variables[embedding_size] = emb_variable

    # 新增64维度embdding_table
    # 0初始化
    embedding_size = 64
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_dense_seq_lm64_emb", value_dim=embedding_size,
                                                initializer=tf.constant_initializer(0.0),
                                                freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable
    # 新增1维度embdding_table,随机初始化
    embedding_size = 1
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_sim_dim{}_emb".format(embedding_size),
                                                value_dim=embedding_size,
                                                initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable
    # 要attention的特征和不要的区分开
    features, attn_feas = remove_attn_feas(features, attn_feature_list, redund_feature_list, mode)
    # 要attention的特征和不要的区分开end
    logging.info("debug>>> ------ build sparse feature -------")
    # sparse_fc_inputs = get_sparse_embedded(features,emb_variables,params, mode,attn_feature_list) 佳林写法
    # attn_feature_list 作为back_list，不在这生产emb
    sparse_fc_inputs = get_sparse_embedded_0627(features, emb_variables, params, mode, attn_feature_list)
    logging.info("debug>>>sparse_fc_inputs shape {}".format(sparse_fc_inputs))
    logging.info("debug>>> ------ build sparse seq feature -------")
    # sparse_seq_fc_input,lm_fc_inputs = get_sparse_seq_embedded(features, emb_variables, emb_variables_cos24,params, mode,attn_feature_list,'padding_mean')
    sparse_seq_fc_input = get_sparse_seq_embedded_0627(features, emb_variables, params, mode, attn_feature_list)
    logging.info("debug>>>sparse_seq_fc_input shape {}".format(sparse_seq_fc_input))
    logging.info("debug>>> ------ build attn feature -------")
    # 新加的部分2
    attn_seq_emb_variable_24 = emb_variables[24]
    attn_tgt_emb_variable_24 = attn_seq_emb_variable_24
    attn_seq_emb_variable_6 = ts.srm_variable.get_variable(name="emb_variable_seqattn8", value_dim=6,
                                                           initializer=tf.compat.v1.truncated_normal_initializer(0.0,
                                                                                                                 1e-2),
                                                           freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                           ts_now=params.train_ts, is_train=is_train,
                                                           key_dtype=tf.int64)
    attn_tgt_emb_variable_8 = attn_seq_emb_variable_6
    attn_w_emb_variable_8 = ts.srm_variable.get_variable(name="emb_variable_attnw8", value_dim=8,
                                                         initializer=tf.compat.v1.truncated_normal_initializer(0.0,
                                                                                                               1e-2),
                                                         freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                         ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)

    # 全部序列
    all_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_click_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_click_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_add_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_order_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_order_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_like_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])

    # hardsearch子序列
    same_ct2_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_price_list_ratio',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_price_list_ratio',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_price_list_quantile = extract_fea(attn_feas,'up0617_sparse_seq_same_brand_click_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_price_list_ratio',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_price_list_quantile = extract_fea(attn_feas,'up0617_sparse_seq_same_brand_order_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_price_list_quantile = extract_fea(attn_feas,'up0617_sparse_seq_same_brand_like_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    query_seg_list_fea = extract_fea(features, 'qp_10050_sparse_seq_query_seg_lst', mode,task_yaml['sparse_seq_len'])#Tensor("Placeholder:0", shape=(None,), dtype=int64)
    # 准备attention
    # target_query_feature,shape=(None, 1), dtype=int64;target_cate2_feature,shape=(None, 1), dtype=int64;features['qp_10050_sparse_seq_cate3'][0] shape=(200,), dtype=int64
    target_user_feature, target_query_feature, target_cate2_feature, target_cate3_feature, target_brand_feature = \
    features['user_10060_sparse_user_id'], features['qp_10050_sparse_query'], features['qp_10050_sparse_cate2'], \
    features['qp_10050_sparse_seq_cate3'], features['qp_10050_sparse_seq_brandsn']
    if mode == "serving":
        target_cate3_feature_first = target_cate3_feature[0: 1]
        target_brand_feature_first = target_brand_feature[0: 1]
        query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])
    else:
        target_cate3_feature_first = target_cate3_feature[:, 0: 1]
        target_brand_feature_first = target_brand_feature[:, 0: 1]
        query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])  # shape=(None, 200), dtype=int64
    # target_cate3_feature_first = target_cate3_feature[:,0: 1]  # shape=(None, 200), dtype=int64;shape=(None, 1), dtype=int64
    # target_brand_feature_first = target_brand_feature[:,0: 1]  # shape=(None, 200), dtype=int64;shape=(None, 1), dtype=int64
    # query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])  # shape=(None, 200), dtype=int64
    # target_user_id_emb=sparse_embedding_lookup(attn_tgt_emb_variable_24,target_user_feature,"att_emb_lookup_target_user",batch_size,mode,True)
    target_query_emb = sparse_embedding_lookup(attn_tgt_emb_variable_24, target_query_feature,
                                               "att_emb_lookup_target_query", batch_size, mode, True)
    target_cate2_emb = sparse_embedding_lookup(attn_tgt_emb_variable_8, target_cate2_feature,
                                               "att_emb_lookup_target_cat2", batch_size, mode, True)
    target_cate3_emb = sparse_embedding_lookup(attn_tgt_emb_variable_8, target_cate3_feature_first,
                                               "att_emb_lookup_target_cat3", batch_size, mode, True)
    target_brand_emb = sparse_embedding_lookup(attn_tgt_emb_variable_8, target_brand_feature_first,
                                               "att_emb_lookup_target_brand", batch_size, mode, True)
    query_seg_lst_emb = sparse_seq_embedding_lookup(params=attn_tgt_emb_variable_8, ids=query_seg_list,
                                                    name="query_seg_list_emb", ts=0, batch_size=batch_size, mode=mode,
                                                    seq_len=task_yaml['sparse_seq_behavior_len'], is_level0=1,
                                                    emb_dim=24, reduce_combiner='none', sample_type='normal',
                                                    is_reduce=False)
    query_seg_list_mlp_emb = tf.compat.v1.layers.dense(inputs=query_seg_lst_emb, units=48, activation=None,use_bias=True, name="query_fuse_mlp1")
    # logging.info("debug>>>target_query_emb shape {}".format(target_query_emb)) #shape=(None, 1, 24)
    # logging.info("debug>>>target_cate2_emb shape {}".format(target_cate2_emb)) #shape=(None, 1, 6)
    # logging.info("debug>>>target_cate3_emb shape {}".format(target_cate3_emb)) #shape=(None, 1, 6)
    # logging.info("debug>>>target_brand_emb shape {}".format(target_brand_emb)) #shape=(None, 1, 6)
    # logging.info("debug>>>query_seg_lst_emb shape {}".format(query_seg_lst_emb))#(None, 200, 6)
    # logging.info("debug>>>query_seg_list_mlp_emb shape {}".format(query_seg_list_mlp_emb))#(None, 200, 48)
    target_query_emb_tile = tf.tile(target_query_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])  # (None, 200, 24)
    target_cate2_tile = tf.tile(target_cate2_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])  # (None, 200, 6)
    target_cate3_tile = tf.tile(target_cate3_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])
    target_brand_tile = tf.tile(target_brand_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])
    # logging.info("before cal_seq_att,all_click_ct2_list shape {}".format(all_click_ct2_list)) #shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_ct3_list shape {}".format(all_click_ct3_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_brand_list shape {}".format(all_click_brand_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_ts_gap_list shape {}".format(all_click_ts_gap_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_od_list shape {}".format(all_click_od_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_page_id_list shape {}".format(all_click_page_id_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    all_click_ct2_att_out = cal_seq_att(all_click_ct2_list, all_click_ct3_list, all_click_brand_list,
                                        all_click_ts_gap_list, all_click_od_list, all_click_page_id_list,
                                        all_click_price_list_ratio, all_click_price_list_quantile,
                                        target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                                        query_seg_list_mlp_emb, attn_seq_emb_variable_24, attn_seq_emb_variable_6,
                                        attn_w_emb_variable_8, batch_size, mode, task_yaml, 'all_click_ct2_att')
    all_add_ct2_att_out = cal_seq_att(all_add_ct2_list, all_add_ct3_list, all_add_brand_list, all_add_ts_gap_list,
                                      all_add_od_list, all_add_page_id_list, all_add_price_list_ratio,
                                      all_add_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                      target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                      attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                      batch_size, mode, task_yaml, 'all_add_ct2_att')
    all_order_ct2_att_out = cal_seq_att(all_order_ct2_list, all_order_ct3_list, all_order_brand_list,
                                        all_order_ts_gap_list, all_order_od_list, all_order_page_id_list,
                                        all_order_price_list_ratio, all_order_price_list_quantile,
                                        target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                                        query_seg_list_mlp_emb, attn_seq_emb_variable_24, attn_seq_emb_variable_6,
                                        attn_w_emb_variable_8, batch_size, mode, task_yaml, 'all_order_ct2_att')
    all_like_ct2_att_out = cal_seq_att(all_like_ct2_list, all_like_ct3_list, all_like_brand_list, all_like_ts_gap_list,
                                       all_like_od_list, all_like_page_id_list, all_like_price_list_ratio,
                                       all_like_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                       target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                       attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                       batch_size, mode, task_yaml, 'all_like_ct2_att')
    same_ct2_click_ct2_att_out = cal_seq_att(same_ct2_click_ct2_list, same_ct2_click_ct3_list,
                                             same_ct2_click_brand_list, same_ct2_click_ts_gap_list,
                                             same_ct2_click_od_list, same_ct2_click_page_id_list,
                                             same_ct2_click_price_list_ratio, same_ct2_click_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct2_click_ct2_att')
    same_ct2_add_ct2_att_out = cal_seq_att(same_ct2_add_ct2_list, same_ct2_add_ct3_list, same_ct2_add_brand_list,
                                           same_ct2_add_ts_gap_list, same_ct2_add_od_list, same_ct2_add_page_id_list,
                                           same_ct2_add_price_list_ratio, same_ct2_add_price_list_quantile,
                                           target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                           target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                           attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode, task_yaml,
                                           'same_ct2_add_ct2_att')
    same_ct2_order_ct2_att_out = cal_seq_att(same_ct2_order_ct2_list, same_ct2_order_ct3_list,
                                             same_ct2_order_brand_list, same_ct2_order_ts_gap_list,
                                             same_ct2_order_od_list, same_ct2_order_page_id_list,
                                             same_ct2_order_price_list_ratio, same_ct2_order_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct2_order_ct2_att')
    same_ct2_like_ct2_att_out = cal_seq_att(same_ct2_like_ct2_list, same_ct2_like_ct3_list, same_ct2_like_brand_list,
                                            same_ct2_like_ts_gap_list, same_ct2_like_od_list,
                                            same_ct2_like_page_id_list, same_ct2_like_price_list_ratio,
                                            same_ct2_like_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                            target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                            attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                            batch_size, mode, task_yaml, 'same_ct2_like_ct2_att')
    same_ct3_click_ct2_att_out = cal_seq_att(same_ct3_click_ct2_list, same_ct3_click_ct3_list,
                                             same_ct3_click_brand_list, same_ct3_click_ts_gap_list,
                                             same_ct3_click_od_list, same_ct3_click_page_id_list,
                                             same_ct3_click_price_list_ratio, same_ct3_click_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct3_click_ct2_att')
    same_ct3_add_ct2_att_out = cal_seq_att(same_ct3_add_ct2_list, same_ct3_add_ct3_list, same_ct3_add_brand_list,
                                           same_ct3_add_ts_gap_list, same_ct3_add_od_list, same_ct3_add_page_id_list,
                                           same_ct3_add_price_list_ratio, same_ct3_add_price_list_quantile,
                                           target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                           target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                           attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode, task_yaml,
                                           'same_ct3_add_ct2_att')
    same_ct3_order_ct2_att_out = cal_seq_att(same_ct3_order_ct2_list, same_ct3_order_ct3_list,
                                             same_ct3_order_brand_list, same_ct3_order_ts_gap_list,
                                             same_ct3_order_od_list, same_ct3_order_page_id_list,
                                             same_ct3_order_price_list_ratio, same_ct3_order_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct3_order_ct2_att')
    same_ct3_like_ct2_att_out = cal_seq_att(same_ct3_like_ct2_list, same_ct3_like_ct3_list, same_ct3_like_brand_list,
                                            same_ct3_like_ts_gap_list, same_ct3_like_od_list,
                                            same_ct3_like_page_id_list, same_ct3_like_price_list_ratio,
                                            same_ct3_like_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                            target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                            attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                            batch_size, mode, task_yaml, 'same_ct3_like_ct2_att')
    same_brand_click_ct2_att_out = cal_seq_att(same_brand_click_ct2_list, same_brand_click_ct3_list,
                                               same_brand_click_brand_list, same_brand_click_ts_gap_list,
                                               same_brand_click_od_list, same_brand_click_page_id_list,
                                               same_brand_click_price_list_ratio, same_brand_click_price_list_quantile,
                                               target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                               target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                               attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                               task_yaml, 'same_brand_click_ct2_att')
    same_brand_add_ct2_att_out = cal_seq_att(same_brand_add_ct2_list, same_brand_add_ct3_list,
                                             same_brand_add_brand_list, same_brand_add_ts_gap_list,
                                             same_brand_add_od_list, same_brand_add_page_id_list,
                                             same_brand_add_price_list_ratio, same_brand_add_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_brand_add_ct2_att')
    same_brand_order_ct2_att_out = cal_seq_att(same_brand_order_ct2_list, same_brand_order_ct3_list,
                                               same_brand_order_brand_list, same_brand_order_ts_gap_list,
                                               same_brand_order_od_list, same_brand_order_page_id_list,
                                               same_brand_order_price_list_ratio, same_brand_order_price_list_quantile,
                                               target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                               target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                               attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                               task_yaml, 'same_brand_order_ct2_att')
    same_brand_like_ct2_att_out = cal_seq_att(same_brand_like_ct2_list, same_brand_like_ct3_list,
                                              same_brand_like_brand_list, same_brand_like_ts_gap_list,
                                              same_brand_like_od_list, same_brand_like_page_id_list,
                                              same_brand_like_price_list_ratio, same_brand_like_price_list_quantile,
                                              target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                              target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                              attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                              task_yaml, 'same_brand_like_ct2_att')

    din_emb_list = [all_click_ct2_att_out, all_add_ct2_att_out, all_order_ct2_att_out, all_like_ct2_att_out,
                    same_ct2_click_ct2_att_out, same_ct2_add_ct2_att_out, same_ct2_order_ct2_att_out,
                    same_ct2_like_ct2_att_out,
                    same_ct3_click_ct2_att_out, same_ct3_add_ct2_att_out, same_ct3_order_ct2_att_out,
                    same_ct3_like_ct2_att_out,
                    same_brand_click_ct2_att_out, same_brand_add_ct2_att_out, same_brand_order_ct2_att_out,
                    same_brand_like_ct2_att_out
                    ]
    logging.info("debug>>> din_emb_list: {}".format(din_emb_list))
    din_emb_list_2 = [tf.expand_dims(tensor, axis=1) for tensor in
                      din_emb_list]  # all_click_ct2_att_out单一个，shape=(None, 1, 48)
    din_inputs = tf.concat(din_emb_list_2, axis=1)
    # INFO:absl:debug>>> din_emb_list: [<tf.Tensor 'ExpandDims_56:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_57:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_58:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_59:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_60:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_61:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_62:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_63:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_64:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_65:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_66:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_67:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_68:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_69:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_70:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_71:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_72:0' shape=(None, 1, 24) dtype=float32>]
    # INFO:absl:debug>>> din_emb_list: [<tf.Tensor 'mul_126:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_1:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_3:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_5:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_7:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_9:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_11:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_13:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_15:0' shape=(None, 60) dtype=float32>]
    # INFO:absl:debug>>> din_emb_list: [<tf.Tensor 'ExpandDims_73:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_74:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_75:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_76:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_77:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_78:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_79:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_80:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_81:0' shape=(None, 1, 60) dtype=float32>]
    logging.info("debug>>> ------ build dense feature -------")
    logging.info("debug>>> ------ build dense seq feature -------")

    logging.info("debug>>> ------ build labels -------")
    if task_yaml['label_version'] == 'unified':
        has_label = True if 'ratio' in features else False#!/usr/bin/env python
# coding=utf-8
import os
import tensorflow as tf
import tensorps_tf as ts
from absl import logging
from datetime import timedelta, datetime
from frameworks.inputs import get_sparse_embedded_0627, get_sparse_seq_embedded, get_dense_feature_input, \
    get_dense_seq_feature_input, label_handler, get_sparse_seq_embedded_0627, get_dense_feature
from layers.dcn import build_cross_net_m
from layers.layer_utils import experts_layer_with_mmoe, build_fc_nets, experts_layer_with_dice
from layers.senet import build_senet_v2
from layers.embedding_look_up import sparse_embedding_lookup, sparse_seq_embedding_lookup
from utils.model_utils import get_optimizer, extract_fea, remove_attn_feas
from tensorps_tf.python.training import distributed_utils


def cal_seq_att_detail(rtclk_attention_v_emb, rtclk_attention_qk_emb, units, scope):
    net = rtclk_attention_qk_emb
    for idx, unit in enumerate(units):
        net = tf.compat.v1.layers.dense(inputs=net,
                                        units=unit,
                                        activation=tf.nn.relu,
                                        use_bias=True,
                                        name="att_mlp_{}_{}".format(idx, scope))
    att_w = tf.compat.v1.layers.dense(inputs=net,
                                      units=1,
                                      activation=tf.math.sigmoid,
                                      use_bias=True,
                                      name="att_mlp_out_{}".format(scope))
    att_wo = tf.squeeze(att_w, axis=2)
    att_w2 = tf.expand_dims(att_wo, axis=1)
    att_emb = tf.squeeze(tf.matmul(att_w2, rtclk_attention_v_emb), axis=1)
    # att_emb=tf.compat.v1.Print(att_emb,[att_w,rtclk_attention_v_emb,att_emb,
    #                        rtclk_attention_qk_emb],message='cal_seq_att_detail_'+scope,summarize=100)
    return att_emb, att_wo


def tran_att_w_to_emb(rclk_att_w0, rtclk_goods, attn_w_emb_variable, batch_size):
    rclk_att_w = tf.stop_gradient(rclk_att_w0 * tf.cast(tf.not_equal(rtclk_goods, 0), tf.float32))

    # rclk_att_w_bk=tf.cast(tf.math.ceil(rclk_att_w*20.0),tf.int32)
    # c=tf.tile(tf.constant([[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]]),[batch_size,1])
    # rclk_att_w_bk=tf.concat([rclk_att_w_bk,c],axis=-1)
    # hist_w=tf.reshape(tf.cast( tf.math.bincount(rclk_att_w_bk,axis=-1),tf.float32)-1,[batch_size,21])*0.01

    rclk_att_w1 = tf.cast(tf.math.ceil(50 * tf.math.reduce_sum(rclk_att_w, axis=1)), tf.int64) + 100
    rclk_att_w2 = tf.cast(tf.math.ceil(50 * tf.math.reduce_max(rclk_att_w, axis=1)), tf.int64)

    emb1 = ts.embedding_lookup_ops.embedding_lookup(
        params=attn_w_emb_variable,
        ids=rclk_att_w1,
        name="attn_w_embedding_lookup")
    emb2 = ts.embedding_lookup_ops.embedding_lookup(
        params=attn_w_emb_variable,
        ids=rclk_att_w2,
        name="attn_w_embedding_lookup")
    # emb=tf.compat.v1.Print(emb,[emb,hist_w,rclk_att_w0,
    #                          rtclk_goods],message='tran_att_w',summarize=100)
    return tf.concat([emb1, emb2], axis=-1)


def cal_seq_att(ct2_list, ct3_list, brand_list, ts_gap_list, od_list, page_id_list, price_list_ratio,
                price_list_quantile,
                target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                query_seg_list_mlp_emb_tile,
                attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode, task_yaml,
                scope):
    # logging.info("target_query_emb_tile : {}".format(target_query_emb_tile))#shape=(None, 200, 24), dtype=float32
    # logging.info("target_cate2_tile : {}".format(target_cate2_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_cate3_tile : {}".format(target_cate3_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_brand_tile : {}".format(target_brand_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct2_list : {}".format(ct2_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct3_list : {}".format(ct3_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("brand_list : {}".format(brand_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("ts_gap_list : {}".format(ts_gap_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("od_list : {}".format(od_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("page_id_list : {}".format(page_id_list))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_ratio : {}".format(price_list_ratio))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_quantile : {}".format(price_list_quantile))#shape=(None, 200, 6), dtype=float32
    # logging.info("query_seg_list_mlp_emb_tile : {}".format(query_seg_list_mlp_emb_tile)) #shape=(None, 200, 48), dtype=float32
    # 新版本attn_emb_look_up
    ct2_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, ct2_list, 'attn_seq_emb_lookup_ct2_list_emb', 0,
                                               batch_size, mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                               'normal', False)
    ct3_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, ct3_list, 'attn_seq_emb_lookup_ct3_list_emb', 0,
                                               batch_size, mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                               'normal', False)
    brand_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, brand_list,
                                                 'attn_seq_emb_lookup_brand_list_emb', 0, batch_size, mode,
                                                 task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal', False)
    ts_gap_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, ts_gap_list,
                                                  'attn_seq_emb_lookup_ts_gap_list_emb', 0, batch_size, mode,
                                                  task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal', False)
    od_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, od_list, 'attn_seq_emb_lookup_od_list_emb', 0,
                                              batch_size, mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                              'normal', False)
    page_id_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, page_id_list,
                                                   'attn_seq_emb_lookup_page_id_list_emb', 0, batch_size, mode,
                                                   task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal', False)
    price_list_ratio_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, price_list_ratio,
                                                       'attn_seq_emb_lookup_price_list_ratio_emb', 0, batch_size, mode,
                                                       task_yaml['sparse_seq_behavior_len'], 1, 8, None, 'normal',
                                                       False)
    price_list_quantile_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_6, price_list_quantile,
                                                          'attn_seq_emb_lookup_price_list_quantile_emb', 0, batch_size,
                                                          mode, task_yaml['sparse_seq_behavior_len'], 1, 8, None,
                                                          'normal', False)
    # logging.info("target_query_emb_tile : {}".format(target_query_emb_tile))#shape=(None, 200, 24), dtype=float32
    # logging.info("target_cate2_tile : {}".format(target_cate2_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_cate3_tile : {}".format(target_cate3_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("target_brand_tile : {}".format(target_brand_tile))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct2_list_emb : {}".format(ct2_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("ct3_list_emb : {}".format(ct3_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("brand_list_emb : {}".format(brand_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("ts_gap_list_emb : {}".format(ts_gap_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("od_list_emb : {}".format(od_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("page_id_list_emb : {}".format(page_id_list_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_ratio_emb : {}".format(price_list_ratio_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("price_list_quantile_emb : {}".format(price_list_quantile_emb))#shape=(None, 200, 6), dtype=float32
    # logging.info("query_seg_list_mlp_emb_tile : {}".format(query_seg_list_mlp_emb_tile)) #shape=(None, 200, 48), dtype=float32
    attention_qk_lst = [target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                        ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                        price_list_ratio_emb, price_list_quantile_emb,
                        target_cate2_tile * ct2_list_emb, target_cate3_tile * ct3_list_emb,
                        target_brand_tile * brand_list_emb,
                        query_seg_list_mlp_emb_tile * tf.concat(
                            [target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                             target_cate3_tile], axis=-1),
                        query_seg_list_mlp_emb_tile * tf.concat(
                            [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                             price_list_ratio_emb, price_list_quantile_emb], axis=-1),
                        query_seg_list_mlp_emb_tile * tf.concat(
                            [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                             price_list_ratio_emb, price_list_quantile_emb], axis=-1) * tf.concat(
                            [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
                             price_list_ratio_emb, price_list_quantile_emb], axis=-1)]
    attention_qk_emb = tf.concat(attention_qk_lst, axis=-1)
    attention_v_emb = tf.concat(
        [ct2_list_emb, ct3_list_emb, brand_list_emb, ts_gap_list_emb, od_list_emb, page_id_list_emb,
         price_list_ratio_emb, price_list_quantile_emb], axis=-1)

    att_out, att_w = cal_seq_att_detail(attention_v_emb, attention_qk_emb, units=[16], scope=scope)
    att_w = tf.stop_gradient(att_w)
    return att_out


def model_fn(features, mode, params):
    logging.info("[DEBUG] params.args.task_steps:{}".format(params.args.task_steps))
    logging.info("features : {}".format(features))
    task_yaml = params.task_yaml
    feature_conf = params.feature_conf

    # 新加的部分1
    attn_feature_list = task_yaml['attn_feature_list']
    redund_feature_list = []
    # batch_size = tf.shape(features['sparse_610'])[0]    # 精排选择一个 level 1的非csr特征，获取 batch_size
    user_id_sparse_id = ['user_10060_sparse_user_id'][0]
    batch_size = tf.shape(features[user_id_sparse_id])[0]
    is_train = (mode == "train")
    if task_yaml['kernel_initializer'] != '':
        kernel_initializer = tf.compat.v1.keras.initializers.get(task_yaml['kernel_initializer'])
    else:
        kernel_initializer = None

    sparse_feat_num = sum([len(sparse_feat) for sparse_feat in list(feature_conf.sparse_feat.values())])
    sparse_seq_num = len(feature_conf.sparse_seq_feat)
    dense_feat_num = len(feature_conf.dense_feat)
    dense_seq_feat_num = len(feature_conf.dense_seq_feat)
    logging.info(
        "debug>>> feature_overview sparse_feat_num:{},sparse_seq_num:{},dense_num:{},dense_seq_num:{},show user_id batch_size: {}".format(
            sparse_feat_num, sparse_seq_num, dense_feat_num, dense_seq_feat_num, batch_size)
    )
    logging.info("debug>>> ------ build embeddings -------")

    if params.args.feature_importance:
        # for auc shuffle - begin
        feature_conf_sparse_feat = []
        for i in list(feature_conf.sparse_feat.values()):
            feature_conf_sparse_feat += i
        total_fea = feature_conf_sparse_feat + feature_conf.sparse_seq_feat
        logging.info("total_fea before sort:{}".format(total_fea))
        total_fea.sort()
        logging.info("total_fea after sort:{}".format(total_fea))
        tf_config = distributed_utils.TFClusterConfig()
        task_number = len(tf_config.worker_cluster) + 1  # not include chief
        epoch = int(len(total_fea) / (task_number + 1)) + 1

        task_index = tf_config.task_index
        if tf_config.task_type == 'worker':
            task_index = task_index + 1
        # t_index=0
        feat_index = task_index + params.args.eval_index * task_yaml[
            "fea_importance_worker_number"]  # + task_number * t_index
        if feat_index >= len(total_fea):
            mask_col = total_fea[0]
        else:
            mask_col = total_fea[feat_index]
        single_auc_feat = mask_col
        logging.info(
            "task_number:{} type:{},index:{},epoch: {},mask fea:{}, feat_index:{}".format(task_number,
                                                                                          tf_config.task_type,
                                                                                          task_index, epoch,
                                                                                          single_auc_feat, feat_index))
        features[single_auc_feat] = tf.random.shuffle(features[single_auc_feat])
        # for auc shuffle - end

    emb_variables = {}
    # 创建embdding_table
    for embedding_size in task_yaml['afm_emb_size']:
        emb_variable = ts.srm_variable.get_variable(name="emb_variable_" + str(embedding_size),
                                                    value_dim=embedding_size,
                                                    initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                    freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                    ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
        emb_variables[embedding_size] = emb_variable

    # 新增64维度embdding_table
    # 0初始化
    embedding_size = 64
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_dense_seq_lm64_emb", value_dim=embedding_size,
                                                initializer=tf.constant_initializer(0.0),
                                                freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable
    # 新增1维度embdding_table,随机初始化
    embedding_size = 1
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_sim_dim{}_emb".format(embedding_size),
                                                value_dim=embedding_size,
                                                initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable
    # 要attention的特征和不要的区分开
    features, attn_feas = remove_attn_feas(features, attn_feature_list, redund_feature_list, mode)
    # 要attention的特征和不要的区分开end
    logging.info("debug>>> ------ build sparse feature -------")
    # sparse_fc_inputs = get_sparse_embedded(features,emb_variables,params, mode,attn_feature_list) 佳林写法
    # attn_feature_list 作为back_list，不在这生产emb
    sparse_fc_inputs = get_sparse_embedded_0627(features, emb_variables, params, mode, attn_feature_list)
    logging.info("debug>>>sparse_fc_inputs shape {}".format(sparse_fc_inputs))
    logging.info("debug>>> ------ build sparse seq feature -------")
    # sparse_seq_fc_input,lm_fc_inputs = get_sparse_seq_embedded(features, emb_variables, emb_variables_cos24,params, mode,attn_feature_list,'padding_mean')
    sparse_seq_fc_input = get_sparse_seq_embedded_0627(features, emb_variables, params, mode, attn_feature_list)
    logging.info("debug>>>sparse_seq_fc_input shape {}".format(sparse_seq_fc_input))
    logging.info("debug>>> ------ build attn feature -------")
    # 新加的部分2
    attn_seq_emb_variable_24 = emb_variables[24]
    attn_tgt_emb_variable_24 = attn_seq_emb_variable_24
    attn_seq_emb_variable_6 = ts.srm_variable.get_variable(name="emb_variable_seqattn8", value_dim=6,
                                                           initializer=tf.compat.v1.truncated_normal_initializer(0.0,
                                                                                                                 1e-2),
                                                           freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                           ts_now=params.train_ts, is_train=is_train,
                                                           key_dtype=tf.int64)
    attn_tgt_emb_variable_8 = attn_seq_emb_variable_6
    attn_w_emb_variable_8 = ts.srm_variable.get_variable(name="emb_variable_attnw8", value_dim=8,
                                                         initializer=tf.compat.v1.truncated_normal_initializer(0.0,
                                                                                                               1e-2),
                                                         freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                         ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)

    # 全部序列
    all_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_click_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_click_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_add_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_order_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_order_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    all_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_like_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])

    # hardsearch子序列
    same_ct2_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_price_list_ratio',mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_price_list_ratio',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_click_price_list_quantile = extract_fea(attn_feas,'up0617_sparse_seq_same_brand_click_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_price_list_quantile',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_price_list_ratio',mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_order_price_list_quantile = extract_fea(attn_feas,'up0617_sparse_seq_same_brand_order_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_price_list_ratio', mode,task_yaml['sparse_seq_behavior_len'])
    same_brand_like_price_list_quantile = extract_fea(attn_feas,'up0617_sparse_seq_same_brand_like_price_list_quantile', mode,task_yaml['sparse_seq_behavior_len'])
    query_seg_list_fea = extract_fea(features, 'qp_10050_sparse_seq_query_seg_lst', mode,task_yaml['sparse_seq_len'])#Tensor("Placeholder:0", shape=(None,), dtype=int64)
    # 准备attention
    # target_query_feature,shape=(None, 1), dtype=int64;target_cate2_feature,shape=(None, 1), dtype=int64;features['qp_10050_sparse_seq_cate3'][0] shape=(200,), dtype=int64
    target_user_feature, target_query_feature, target_cate2_feature, target_cate3_feature, target_brand_feature = \
    features['user_10060_sparse_user_id'], features['qp_10050_sparse_query'], features['qp_10050_sparse_cate2'], \
    features['qp_10050_sparse_seq_cate3'], features['qp_10050_sparse_seq_brandsn']
    if mode == "serving":
        target_cate3_feature_first = target_cate3_feature[0: 1]
        target_brand_feature_first = target_brand_feature[0: 1]
        query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])
    else:
        target_cate3_feature_first = target_cate3_feature[:, 0: 1]
        target_brand_feature_first = target_brand_feature[:, 0: 1]
        query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])  # shape=(None, 200), dtype=int64
    # target_cate3_feature_first = target_cate3_feature[:,0: 1]  # shape=(None, 200), dtype=int64;shape=(None, 1), dtype=int64
    # target_brand_feature_first = target_brand_feature[:,0: 1]  # shape=(None, 200), dtype=int64;shape=(None, 1), dtype=int64
    # query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])  # shape=(None, 200), dtype=int64
    # target_user_id_emb=sparse_embedding_lookup(attn_tgt_emb_variable_24,target_user_feature,"att_emb_lookup_target_user",batch_size,mode,True)
    target_query_emb = sparse_embedding_lookup(attn_tgt_emb_variable_24, target_query_feature,
                                               "att_emb_lookup_target_query", batch_size, mode, True)
    target_cate2_emb = sparse_embedding_lookup(attn_tgt_emb_variable_8, target_cate2_feature,
                                               "att_emb_lookup_target_cat2", batch_size, mode, True)
    target_cate3_emb = sparse_embedding_lookup(attn_tgt_emb_variable_8, target_cate3_feature_first,
                                               "att_emb_lookup_target_cat3", batch_size, mode, True)
    target_brand_emb = sparse_embedding_lookup(attn_tgt_emb_variable_8, target_brand_feature_first,
                                               "att_emb_lookup_target_brand", batch_size, mode, True)
    query_seg_lst_emb = sparse_seq_embedding_lookup(params=attn_tgt_emb_variable_8, ids=query_seg_list,
                                                    name="query_seg_list_emb", ts=0, batch_size=batch_size, mode=mode,
                                                    seq_len=task_yaml['sparse_seq_behavior_len'], is_level0=1,
                                                    emb_dim=24, reduce_combiner='none', sample_type='normal',
                                                    is_reduce=False)
    query_seg_list_mlp_emb = tf.compat.v1.layers.dense(inputs=query_seg_lst_emb, units=48, activation=None,use_bias=True, name="query_fuse_mlp1")
    # logging.info("debug>>>target_query_emb shape {}".format(target_query_emb)) #shape=(None, 1, 24)
    # logging.info("debug>>>target_cate2_emb shape {}".format(target_cate2_emb)) #shape=(None, 1, 6)
    # logging.info("debug>>>target_cate3_emb shape {}".format(target_cate3_emb)) #shape=(None, 1, 6)
    # logging.info("debug>>>target_brand_emb shape {}".format(target_brand_emb)) #shape=(None, 1, 6)
    # logging.info("debug>>>query_seg_lst_emb shape {}".format(query_seg_lst_emb))#(None, 200, 6)
    # logging.info("debug>>>query_seg_list_mlp_emb shape {}".format(query_seg_list_mlp_emb))#(None, 200, 48)
    target_query_emb_tile = tf.tile(target_query_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])  # (None, 200, 24)
    target_cate2_tile = tf.tile(target_cate2_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])  # (None, 200, 6)
    target_cate3_tile = tf.tile(target_cate3_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])
    target_brand_tile = tf.tile(target_brand_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])
    # logging.info("before cal_seq_att,all_click_ct2_list shape {}".format(all_click_ct2_list)) #shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_ct3_list shape {}".format(all_click_ct3_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_brand_list shape {}".format(all_click_brand_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_ts_gap_list shape {}".format(all_click_ts_gap_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_od_list shape {}".format(all_click_od_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    # logging.info("before cal_seq_att,all_click_page_id_list shape {}".format(all_click_page_id_list))#shape=(None, 200), dtype=int64,if serving shape=(None,), dtype=int64
    all_click_ct2_att_out = cal_seq_att(all_click_ct2_list, all_click_ct3_list, all_click_brand_list,
                                        all_click_ts_gap_list, all_click_od_list, all_click_page_id_list,
                                        all_click_price_list_ratio, all_click_price_list_quantile,
                                        target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                                        query_seg_list_mlp_emb, attn_seq_emb_variable_24, attn_seq_emb_variable_6,
                                        attn_w_emb_variable_8, batch_size, mode, task_yaml, 'all_click_ct2_att')
    all_add_ct2_att_out = cal_seq_att(all_add_ct2_list, all_add_ct3_list, all_add_brand_list, all_add_ts_gap_list,
                                      all_add_od_list, all_add_page_id_list, all_add_price_list_ratio,
                                      all_add_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                      target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                      attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                      batch_size, mode, task_yaml, 'all_add_ct2_att')
    all_order_ct2_att_out = cal_seq_att(all_order_ct2_list, all_order_ct3_list, all_order_brand_list,
                                        all_order_ts_gap_list, all_order_od_list, all_order_page_id_list,
                                        all_order_price_list_ratio, all_order_price_list_quantile,
                                        target_query_emb_tile, target_cate2_tile, target_cate3_tile, target_brand_tile,
                                        query_seg_list_mlp_emb, attn_seq_emb_variable_24, attn_seq_emb_variable_6,
                                        attn_w_emb_variable_8, batch_size, mode, task_yaml, 'all_order_ct2_att')
    all_like_ct2_att_out = cal_seq_att(all_like_ct2_list, all_like_ct3_list, all_like_brand_list, all_like_ts_gap_list,
                                       all_like_od_list, all_like_page_id_list, all_like_price_list_ratio,
                                       all_like_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                       target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                       attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                       batch_size, mode, task_yaml, 'all_like_ct2_att')
    same_ct2_click_ct2_att_out = cal_seq_att(same_ct2_click_ct2_list, same_ct2_click_ct3_list,
                                             same_ct2_click_brand_list, same_ct2_click_ts_gap_list,
                                             same_ct2_click_od_list, same_ct2_click_page_id_list,
                                             same_ct2_click_price_list_ratio, same_ct2_click_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct2_click_ct2_att')
    same_ct2_add_ct2_att_out = cal_seq_att(same_ct2_add_ct2_list, same_ct2_add_ct3_list, same_ct2_add_brand_list,
                                           same_ct2_add_ts_gap_list, same_ct2_add_od_list, same_ct2_add_page_id_list,
                                           same_ct2_add_price_list_ratio, same_ct2_add_price_list_quantile,
                                           target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                           target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                           attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode, task_yaml,
                                           'same_ct2_add_ct2_att')
    same_ct2_order_ct2_att_out = cal_seq_att(same_ct2_order_ct2_list, same_ct2_order_ct3_list,
                                             same_ct2_order_brand_list, same_ct2_order_ts_gap_list,
                                             same_ct2_order_od_list, same_ct2_order_page_id_list,
                                             same_ct2_order_price_list_ratio, same_ct2_order_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct2_order_ct2_att')
    same_ct2_like_ct2_att_out = cal_seq_att(same_ct2_like_ct2_list, same_ct2_like_ct3_list, same_ct2_like_brand_list,
                                            same_ct2_like_ts_gap_list, same_ct2_like_od_list,
                                            same_ct2_like_page_id_list, same_ct2_like_price_list_ratio,
                                            same_ct2_like_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                            target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                            attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                            batch_size, mode, task_yaml, 'same_ct2_like_ct2_att')
    same_ct3_click_ct2_att_out = cal_seq_att(same_ct3_click_ct2_list, same_ct3_click_ct3_list,
                                             same_ct3_click_brand_list, same_ct3_click_ts_gap_list,
                                             same_ct3_click_od_list, same_ct3_click_page_id_list,
                                             same_ct3_click_price_list_ratio, same_ct3_click_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct3_click_ct2_att')
    same_ct3_add_ct2_att_out = cal_seq_att(same_ct3_add_ct2_list, same_ct3_add_ct3_list, same_ct3_add_brand_list,
                                           same_ct3_add_ts_gap_list, same_ct3_add_od_list, same_ct3_add_page_id_list,
                                           same_ct3_add_price_list_ratio, same_ct3_add_price_list_quantile,
                                           target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                           target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                           attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode, task_yaml,
                                           'same_ct3_add_ct2_att')
    same_ct3_order_ct2_att_out = cal_seq_att(same_ct3_order_ct2_list, same_ct3_order_ct3_list,
                                             same_ct3_order_brand_list, same_ct3_order_ts_gap_list,
                                             same_ct3_order_od_list, same_ct3_order_page_id_list,
                                             same_ct3_order_price_list_ratio, same_ct3_order_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_ct3_order_ct2_att')
    same_ct3_like_ct2_att_out = cal_seq_att(same_ct3_like_ct2_list, same_ct3_like_ct3_list, same_ct3_like_brand_list,
                                            same_ct3_like_ts_gap_list, same_ct3_like_od_list,
                                            same_ct3_like_page_id_list, same_ct3_like_price_list_ratio,
                                            same_ct3_like_price_list_quantile, target_query_emb_tile, target_cate2_tile,
                                            target_cate3_tile, target_brand_tile, query_seg_list_mlp_emb,
                                            attn_seq_emb_variable_24, attn_seq_emb_variable_6, attn_w_emb_variable_8,
                                            batch_size, mode, task_yaml, 'same_ct3_like_ct2_att')
    same_brand_click_ct2_att_out = cal_seq_att(same_brand_click_ct2_list, same_brand_click_ct3_list,
                                               same_brand_click_brand_list, same_brand_click_ts_gap_list,
                                               same_brand_click_od_list, same_brand_click_page_id_list,
                                               same_brand_click_price_list_ratio, same_brand_click_price_list_quantile,
                                               target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                               target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                               attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                               task_yaml, 'same_brand_click_ct2_att')
    same_brand_add_ct2_att_out = cal_seq_att(same_brand_add_ct2_list, same_brand_add_ct3_list,
                                             same_brand_add_brand_list, same_brand_add_ts_gap_list,
                                             same_brand_add_od_list, same_brand_add_page_id_list,
                                             same_brand_add_price_list_ratio, same_brand_add_price_list_quantile,
                                             target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                             target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                             attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                             task_yaml, 'same_brand_add_ct2_att')
    same_brand_order_ct2_att_out = cal_seq_att(same_brand_order_ct2_list, same_brand_order_ct3_list,
                                               same_brand_order_brand_list, same_brand_order_ts_gap_list,
                                               same_brand_order_od_list, same_brand_order_page_id_list,
                                               same_brand_order_price_list_ratio, same_brand_order_price_list_quantile,
                                               target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                               target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                               attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                               task_yaml, 'same_brand_order_ct2_att')
    same_brand_like_ct2_att_out = cal_seq_att(same_brand_like_ct2_list, same_brand_like_ct3_list,
                                              same_brand_like_brand_list, same_brand_like_ts_gap_list,
                                              same_brand_like_od_list, same_brand_like_page_id_list,
                                              same_brand_like_price_list_ratio, same_brand_like_price_list_quantile,
                                              target_query_emb_tile, target_cate2_tile, target_cate3_tile,
                                              target_brand_tile, query_seg_list_mlp_emb, attn_seq_emb_variable_24,
                                              attn_seq_emb_variable_6, attn_w_emb_variable_8, batch_size, mode,
                                              task_yaml, 'same_brand_like_ct2_att')

    din_emb_list = [all_click_ct2_att_out, all_add_ct2_att_out, all_order_ct2_att_out, all_like_ct2_att_out,
                    same_ct2_click_ct2_att_out, same_ct2_add_ct2_att_out, same_ct2_order_ct2_att_out,
                    same_ct2_like_ct2_att_out,
                    same_ct3_click_ct2_att_out, same_ct3_add_ct2_att_out, same_ct3_order_ct2_att_out,
                    same_ct3_like_ct2_att_out,
                    same_brand_click_ct2_att_out, same_brand_add_ct2_att_out, same_brand_order_ct2_att_out,
                    same_brand_like_ct2_att_out
                    ]
    logging.info("debug>>> din_emb_list: {}".format(din_emb_list))
    din_emb_list_2 = [tf.expand_dims(tensor, axis=1) for tensor in
                      din_emb_list]  # all_click_ct2_att_out单一个，shape=(None, 1, 48)
    din_inputs = tf.concat(din_emb_list_2, axis=1)
    # INFO:absl:debug>>> din_emb_list: [<tf.Tensor 'ExpandDims_56:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_57:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_58:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_59:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_60:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_61:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_62:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_63:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_64:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_65:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_66:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_67:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_68:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_69:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_70:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_71:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'ExpandDims_72:0' shape=(None, 1, 24) dtype=float32>]
    # INFO:absl:debug>>> din_emb_list: [<tf.Tensor 'mul_126:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_1:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_3:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_5:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_7:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_9:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_11:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_13:0' shape=(None, 60) dtype=float32>, <tf.Tensor 'Squeeze_15:0' shape=(None, 60) dtype=float32>]
    # INFO:absl:debug>>> din_emb_list: [<tf.Tensor 'ExpandDims_73:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_74:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_75:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_76:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_77:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_78:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_79:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_80:0' shape=(None, 1, 60) dtype=float32>, <tf.Tensor 'ExpandDims_81:0' shape=(None, 1, 60) dtype=float32>]
    logging.info("debug>>> ------ build dense feature -------")
    logging.info("debug>>> ------ build dense seq feature -------")

    logging.info("debug>>> ------ build labels -------")
    if task_yaml['label_version'] == 'unified':
        has_label = True if 'ratio' in features else False
    else:
        logging.info("task_yaml['label_version'] error")
    tower2label = {}
    valid_towers = task_yaml["valid_towers"]
    logging.info("debug>>> is_training: {}, has_label: {}".format(is_train, has_label))
    if has_label:
        raw_label = tf.reshape(features['ratio'], shape=[-1], name="labels_ratio")
        clipped_ratio = tf.clip_by_value(raw_label, 0.1, 3, name="clip_labels_ratio")
        tower2label['ratio'] = clipped_ratio
    logging.info("debug>>> ------ build senet -------")
    dense_feature_fc_input = get_dense_feature(features, params, ['qp_10050_element_cate3_max'])
    if dense_feature_fc_input == 'no_dense_feature':
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [din_inputs]
    else:
        logging.info("model_fn in dense_feature_fc_input is {}".format(dense_feature_fc_input))
        expanded_tensor = tf.expand_dims(dense_feature_fc_input, axis=1)
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [expanded_tensor] + [din_inputs]
    # 精排这个值是2，在task.yaml改
    cross_feats = build_senet_v2(inputs, is_train, batch_size, squeeze_ratio=task_yaml['senet_sqz_ratio'],
                                 senet_op='mean', kernel_initializer=kernel_initializer, scope='senet_sparse')
    cross_inputs = build_cross_net_m(cross_feats, is_train, num_layer=task_yaml['dcn_layer_num'])
    fc_inputs = cross_inputs
    logging.info("debug>>> fc_inputs: {}".format(fc_inputs))  # case_a: shape=(None, 5537), dtype=float32
    logging.info("debug>>> ------ build mmoe -------")
    tower = 'ratio'
    # expert_out = experts_layer_with_mmoe(fc_inputs, is_train, task_yaml["expert_layers"], task_yaml["expert_dim"],task_yaml['l2_reg'],scope=tower + '_expert', use_bn=task_yaml['use_bn'],kernel_initializer=kernel_initializer)
    expert_out = experts_layer_with_dice(fc_inputs, is_train, task_yaml["expert_layers"], task_yaml["expert_dim"],
                                         task_yaml['l2_reg'], scope=tower + '_expert', use_bn=task_yaml['use_bn'],
                                         kernel_initializer=kernel_initializer)
    head_layers = task_yaml[tower + "_head_layers"]
    buckets = 0 # 根据buckets, 构建多个towers，每个tower对应一个bucket，后缀是 0, 1，2，3。。。
    # 定义buckets，buckets = [0.5, 1, 1.5, 2, 2.5]
    if params.args.use_loss_bucket == 'bucket_20_dengfen':
        buckets = task_yaml['bucket_20_dengfen']
    elif params.args.use_loss_bucket == 'bucket_30_dengfen':
        buckets = task_yaml['bucket_30_dengfen']
    elif params.args.use_loss_bucket == 'bucket_20_diejia':
        buckets = task_yaml['bucket_20_diejia']
    elif params.args.use_loss_bucket == 'bucket_30_diejia':
        buckets = task_yaml['bucket_30_diejia']
    else:
        buckets = task_yaml['buckets']
    logging.info("buckets is {}".format(buckets))

    towers = [tower + '_' + str(i) for i in range(len(buckets))]
    for i in range(len(buckets)):
        tower = towers[i]
        bucket = buckets[i]  # 大于bucket的为1，否则为0
        if has_label:
            tower2label[tower] = tf.cast(tf.greater(tower2label['ratio'], bucket), tf.float32)
    tower2y_deep = {}
    for tower in towers:
        tower_head = build_fc_nets(expert_out, head_layers, l2_reg=task_yaml['l2_reg'], is_training=is_train,
                                   activates=[tf.nn.relu] * len(head_layers),
                                   scope=tower + '_head', use_bn=task_yaml['use_bn'],
                                   kernel_initializer=kernel_initializer)
        tower2y_deep[tower] = build_fc_nets(tower_head, [1], l2_reg=task_yaml['l2_reg'],
                                            is_training=is_train, activates=[None], scope=tower + '_output',
                                            use_bn=False, kernel_initializer=kernel_initializer)
    logging.info("debug>>> ------ build ctr or ratio out -------")
    tower2pred = {}
    tower2logit = {}
    for tower in towers:
        y = tf.add_n([x for x in [tower2y_deep[tower]] if x is not None])
        logit = tf.reshape(y, shape=[-1], name="logit")
        tower2logit[tower] = logit
        tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
        tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])
    # tower2pred['ratio'] 是 towers 中每个tower的pred的和buckets相邻差的加权平均
    new_buckets = [0] + buckets
    weights = [new_buckets[i] - new_buckets[i - 1] for i in range(1, len(new_buckets))]
    tower2pred['ratio'] = tf.add_n([tower2pred[tower] * weight for tower, weight in zip(towers, weights)])
    logging.info("debug>>> ------ build predictions -------")
    outputs = {}
    tower = 'ratio'
    p = tower2pred[tower]
    outputs.update({'p_ratio': tf.reshape(p, shape=[-1, 1])})
    outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
    if mode == 'predict' or mode == 'serving':
        logging.info("debug>>> ---- build tf-serving predict ----")
        if 'logid' in features:
            outputs.update({
                'logid': tf.reshape(features["logid"], shape=[-1, 1])
            })
        outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
        outputs['qp_cate3_max'] = tf.reshape(features["qp_10050_element_cate3_max"], shape=[-1, 1])
        outputs['query_quantile_10'] = tf.reshape(features["qprice_10187_dense_query_quantile_10"], shape=[-1, 1])
        outputs['query_quantile_25'] = tf.reshape(features["qprice_10187_dense_query_quantile_25"], shape=[-1, 1])
        outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
        outputs['query_quantile_75'] = tf.reshape(features["qprice_10187_dense_query_quantile_75"], shape=[-1, 1])
        outputs['query_quantile_90'] = tf.reshape(features["qprice_10187_dense_query_quantile_90"], shape=[-1, 1])
        if has_label:
            logging.info("debug>>> ------ build offline label -------")
            tower = 'ratio'
            label = tower2label[tower]
            outputs.update({'labels_' + tower: tf.reshape(label, shape=[-1, 1])})
        return outputs
    logging.info("debug>>> ------ build metric -------")
    tower2loss = {}
    tower2loss['ratio_ce'] = 0
    logging.info(f"debug>>> ------ use_loss: {params.args.use_loss} -------")
    for tower in towers:
        tower2loss[tower] = tf.reduce_mean(
            tf.compat.v1.losses.log_loss(labels=tower2label[tower], predictions=tower2pred[tower]),
            name="loss_" + tower)
        tower2loss['ratio_ce'] += tower2loss[tower]

    tower2loss['ratio_restore'] = tf.reduce_mean(
        tf.compat.v1.losses.huber_loss(labels=tower2label['ratio'], predictions=tower2pred['ratio']),
        name="loss_ratio_restore")
    # 计算ratio_ord, 是 tower2pred 相邻差值的最大值，如果最大值为负数，则取 0
    pred_diffs = [tower2pred[towers[i]] - tower2pred[towers[i - 1]] for i in range(1, len(towers))]
    # pred_diffs.append(0)
    # 如果最大值为负数，则取 0
    max_pred_diff = tf.reduce_max(pred_diffs)
    tower2loss['ratio_ord'] = tf.cond(tf.less(max_pred_diff, 0), lambda: tf.constant(0, dtype=tf.float32),
                                      lambda: max_pred_diff)
    # 三个loss相加，权重分别是 100， 10， 1
    loss_weights = task_yaml['loss_weights']
    tower2loss['ratio'] = loss_weights[0] * tower2loss['ratio_ce'] + loss_weights[1] * tower2loss['ratio_ord'] + \
                          loss_weights[2] * tower2loss['ratio_restore']
    tower2auc = {}
    for tower in towers:
        tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower], predictions=tower2pred[tower],
                                                    name="auc_" + tower)
    loss_weight_names = []
    weight_prefix = task_yaml.get('weight_prefix', 'weight_')
    tower2label_avg = {}
    tower2pred_avg = {}
    sample_tower2pred_avg = {}
    esmm_tower2pred_avg = {}
    tower2bias_avg = {}
    for tower in valid_towers:
        loss_weight_name = weight_prefix + tower
        loss_weight_names.append(loss_weight_name)
        raw_label_name = params.tower2label_name[tower]
        raw_label = tf.identity(features[raw_label_name], name=raw_label_name)
        tf.compat.v1.summary.histogram('label/' + raw_label_name, raw_label)

        label_avg = tf.reduce_mean(tower2label[tower], name="label_avg_" + tower)
        pred_avg = tf.reduce_mean(tower2pred[tower], name="pred_avg_" + tower)
        sample_pred_avg = tf.reduce_mean(tower2pred[tower], name="sample_pred_avg_" + tower)
        tower2label_avg['label_avg_' + tower] = label_avg
        tower2pred_avg['pred_avg_' + tower] = pred_avg
        sample_tower2pred_avg['sample_pred_avg_' + tower] = sample_pred_avg
        tf.compat.v1.summary.scalar('label/label_avg_' + tower, label_avg)
        tf.compat.v1.summary.scalar('pred/pred_avg_' + tower, pred_avg)
        tf.compat.v1.summary.scalar('pred/sample_pred_avg_' + tower, sample_pred_avg)

        esmm_pred_avg = tf.reduce_mean(tower2pred[tower], name="pct_" + tower)
        tf.compat.v1.summary.scalar('pred/pred_avg_pct' + tower, esmm_pred_avg)
        model_pred_avg = esmm_pred_avg
        esmm_tower2pred_avg['pct_' + tower] = esmm_pred_avg

        pred_bias_avg = tf.add(tf.reduce_mean(model_pred_avg), tf.negative(tf.reduce_mean(label_avg)),
                               name="pred_bias_avg_" + tower)
        tower2bias_avg['pred_bias_avg_' + tower] = pred_bias_avg
        tf.compat.v1.summary.scalar('pred/pred_bias_avg_' + tower, pred_bias_avg)
        # tf.compat.v1.summary.scalar('auc/auc_' + tower, tower2auc[tower][1])
        tf.compat.v1.summary.scalar('loss/loss_' + tower, tower2loss[tower])
    logging.info("debug>>> ------ build cal -------")
    tower_losses = [tower2loss[tower]]
    tower_grad_loss = tf.constant(0.0)
    logging.info("debug>>> ----all vars:-----" + str(tf.compat.v1.global_variables()))
    for var in tf.compat.v1.trainable_variables():
        logging.info("debug>>> ----trainable------" + str(var))
    ts_variables = tf.compat.v1.get_collection(
        ts.GraphKeys.SRM_VARIABLES if task_yaml['ts_version'] == '2.6.0' else ts.srm_variable.GraphKeys.SRM_VARIABLES)
    for var in ts_variables:
        logging.info("debug>>> ----ts trainable------" + str(var.name))
    tower_pred_loss = tf.add_n(tower_losses, name='pred_loss')
    total_loss = tf.identity(tf.add_n([tower_grad_loss, tower_pred_loss]), name="total_loss")
    tf.compat.v1.summary.scalar('loss/pred_loss', tower_pred_loss)
    tf.compat.v1.summary.scalar('loss/total_loss', total_loss)
    if mode == 'train':
        global_step = tf.compat.v1.train.get_or_create_global_step()
        logging.info("debug>>> ------ TRAIN -------")
        optimizer = get_optimizer(task_yaml['optimizer'], task_yaml['learning_rate'])
        pred_var_list = ts_variables + [var for var in tf.compat.v1.trainable_variables() if
                                        var.op.name not in loss_weight_names]
        normal_train_op = optimizer.minimize(tower_pred_loss, global_step=global_step, var_list=pred_var_list)
        # fix tf2 batch_normalization bug
        update_ops = tf.compat.v1.get_collection(tf.compat.v1.GraphKeys.UPDATE_OPS)
        train_op = tf.group([normal_train_op, update_ops])

        auc_metric = {}
        for tower in towers:
            auc_metric['auc_' + tower] = tower2auc[tower][1]
        log_info = {
            "loss": total_loss,
            "global_step": global_step,
        }
        log_info.update(auc_metric)
        log_info.update(tower2label_avg)
        log_info.update(tower2pred_avg)
        log_info.update(sample_tower2pred_avg)
        log_info.update(esmm_tower2pred_avg)
        log_info.update(tower2bias_avg)
        step_hook = tf.estimator.StepCounterHook(every_n_steps=500, every_n_secs=None, output_dir=None,
                                                 summary_writer=None)
        hooks = [
            tf.estimator.LoggingTensorHook(
                log_info,
                every_n_iter=task_yaml.get('log_steps', 10000)
            ),
            step_hook,
        ]
        args = params.args
        if task_yaml['is_debug']:
            profiler_hook = ts.estimator.ProfilerHook(save_steps=10000,
                                                      output_dir=os.path.join("hdfs://biphotdata/models/timeline/",
                                                                              os.getenv('DOMAIN_NAME')
                                                                              ),
                                                      show_dataflow=True,
                                                      show_memory=True
                                                      )
            hooks.append(profiler_hook)
        if ts.is_chief():
            args = params.args
            summary_hook = tf.estimator.SummarySaverHook(
                save_steps=task_yaml.get('summary_steps'),
                output_dir=task_yaml.get('tfboard_dir').format(task=args.task_name, dthm=params.save_dthm),
                scaffold=tf.compat.v1.train.Scaffold(summary_op=tf.compat.v1.summary.merge_all())
            )
            hooks.append(summary_hook)
        return {
            "loss": total_loss,
            "update_op": train_op,
            "hooks": hooks
        }

    else:
        logging.info("task_yaml['label_version'] error")
    tower2label = {}
    valid_towers = task_yaml["valid_towers"]
    logging.info("debug>>> is_training: {}, has_label: {}".format(is_train, has_label))
    if has_label:
        raw_label = tf.reshape(features['ratio'], shape=[-1], name="labels_ratio")
        clipped_ratio = tf.clip_by_value(raw_label, 0.1, 3, name="clip_labels_ratio")
        tower2label['ratio'] = clipped_ratio
    logging.info("debug>>> ------ build senet -------")
    dense_feature_fc_input = get_dense_feature(features, params, ['qp_10050_element_cate3_max'])
    if dense_feature_fc_input == 'no_dense_feature':
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [din_inputs]
    else:
        logging.info("model_fn in dense_feature_fc_input is {}".format(dense_feature_fc_input))
        expanded_tensor = tf.expand_dims(dense_feature_fc_input, axis=1)
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [expanded_tensor] + [din_inputs]
    # 精排这个值是2，在task.yaml改
    cross_feats = build_senet_v2(inputs, is_train, batch_size, squeeze_ratio=task_yaml['senet_sqz_ratio'],
                                 senet_op='mean', kernel_initializer=kernel_initializer, scope='senet_sparse')
    cross_inputs = build_cross_net_m(cross_feats, is_train, num_layer=task_yaml['dcn_layer_num'])
    fc_inputs = cross_inputs
    logging.info("debug>>> fc_inputs: {}".format(fc_inputs))  # case_a: shape=(None, 5537), dtype=float32
    logging.info("debug>>> ------ build mmoe -------")
    tower = 'ratio'
    # expert_out = experts_layer_with_mmoe(fc_inputs, is_train, task_yaml["expert_layers"], task_yaml["expert_dim"],task_yaml['l2_reg'],scope=tower + '_expert', use_bn=task_yaml['use_bn'],kernel_initializer=kernel_initializer)
    expert_out = experts_layer_with_dice(fc_inputs, is_train, task_yaml["expert_layers"], task_yaml["expert_dim"],
                                         task_yaml['l2_reg'], scope=tower + '_expert', use_bn=task_yaml['use_bn'],
                                         kernel_initializer=kernel_initializer)
    head_layers = task_yaml[tower + "_head_layers"]
    buckets = 0 # 根据buckets, 构建多个towers，每个tower对应一个bucket，后缀是 0, 1，2，3。。。
    # 定义buckets，buckets = [0.5, 1, 1.5, 2, 2.5]
    if params.args.use_loss_bucket == 'bucket_20_dengfen':
        buckets = task_yaml['bucket_20_dengfen']
    elif params.args.use_loss_bucket == 'bucket_30_dengfen':
        buckets = task_yaml['bucket_30_dengfen']
    elif params.args.use_loss_bucket == 'bucket_20_diejia':
        buckets = task_yaml['bucket_20_diejia']
    elif params.args.use_loss_bucket == 'bucket_30_diejia':
        buckets = task_yaml['bucket_30_diejia']
    else:
        buckets = task_yaml['buckets']
    logging.info("buckets is {}".format(buckets))

    towers = [tower + '_' + str(i) for i in range(len(buckets))]
    for i in range(len(buckets)):
        tower = towers[i]
        bucket = buckets[i]  # 大于bucket的为1，否则为0
        if has_label:
            tower2label[tower] = tf.cast(tf.greater(tower2label['ratio'], bucket), tf.float32)
    tower2y_deep = {}
    for tower in towers:
        tower_head = build_fc_nets(expert_out, head_layers, l2_reg=task_yaml['l2_reg'], is_training=is_train,
                                   activates=[tf.nn.relu] * len(head_layers),
                                   scope=tower + '_head', use_bn=task_yaml['use_bn'],
                                   kernel_initializer=kernel_initializer)
        tower2y_deep[tower] = build_fc_nets(tower_head, [1], l2_reg=task_yaml['l2_reg'],
                                            is_training=is_train, activates=[None], scope=tower + '_output',
                                            use_bn=False, kernel_initializer=kernel_initializer)
    logging.info("debug>>> ------ build ctr or ratio out -------")
    tower2pred = {}
    tower2logit = {}
    for tower in towers:
        y = tf.add_n([x for x in [tower2y_deep[tower]] if x is not None])
        logit = tf.reshape(y, shape=[-1], name="logit")
        tower2logit[tower] = logit
        tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
        tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])
    # tower2pred['ratio'] 是 towers 中每个tower的pred的和buckets相邻差的加权平均
    new_buckets = [0] + buckets
    weights = [new_buckets[i] - new_buckets[i - 1] for i in range(1, len(new_buckets))]
    tower2pred['ratio'] = tf.add_n([tower2pred[tower] * weight for tower, weight in zip(towers, weights)])
    logging.info("debug>>> ------ build predictions -------")
    outputs = {}
    tower = 'ratio'
    p = tower2pred[tower]
    outputs.update({'p_ratio': tf.reshape(p, shape=[-1, 1])})
    outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
    if mode == 'predict' or mode == 'serving':
        logging.info("debug>>> ---- build tf-serving predict ----")
        if 'logid' in features:
            outputs.update({
                'logid': tf.reshape(features["logid"], shape=[-1, 1])
            })
        outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
        outputs['qp_cate3_max'] = tf.reshape(features["qp_10050_element_cate3_max"], shape=[-1, 1])
        outputs['query_quantile_10'] = tf.reshape(features["qprice_10187_dense_query_quantile_10"], shape=[-1, 1])
        outputs['query_quantile_25'] = tf.reshape(features["qprice_10187_dense_query_quantile_25"], shape=[-1, 1])
        outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
        outputs['query_quantile_75'] = tf.reshape(features["qprice_10187_dense_query_quantile_75"], shape=[-1, 1])
        outputs['query_quantile_90'] = tf.reshape(features["qprice_10187_dense_query_quantile_90"], shape=[-1, 1])
        if has_label:
            logging.info("debug>>> ------ build offline label -------")
            tower = 'ratio'
            label = tower2label[tower]
            outputs.update({'labels_' + tower: tf.reshape(label, shape=[-1, 1])})
        return outputs
    logging.info("debug>>> ------ build metric -------")
    tower2loss = {}
    tower2loss['ratio_ce'] = 0
    logging.info(f"debug>>> ------ use_loss: {params.args.use_loss} -------")
    for tower in towers:
        tower2loss[tower] = tf.reduce_mean(
            tf.compat.v1.losses.log_loss(labels=tower2label[tower], predictions=tower2pred[tower]),
            name="loss_" + tower)
        tower2loss['ratio_ce'] += tower2loss[tower]

    tower2loss['ratio_restore'] = tf.reduce_mean(
        tf.compat.v1.losses.huber_loss(labels=tower2label['ratio'], predictions=tower2pred['ratio']),
        name="loss_ratio_restore")
    # 计算ratio_ord, 是 tower2pred 相邻差值的最大值，如果最大值为负数，则取 0
    pred_diffs = [tower2pred[towers[i]] - tower2pred[towers[i - 1]] for i in range(1, len(towers))]
    # pred_diffs.append(0)
    # 如果最大值为负数，则取 0
    max_pred_diff = tf.reduce_max(pred_diffs)
    tower2loss['ratio_ord'] = tf.cond(tf.less(max_pred_diff, 0), lambda: tf.constant(0, dtype=tf.float32),
                                      lambda: max_pred_diff)
    # 三个loss相加，权重分别是 100， 10， 1
    loss_weights = task_yaml['loss_weights']
    tower2loss['ratio'] = loss_weights[0] * tower2loss['ratio_ce'] + loss_weights[1] * tower2loss['ratio_ord'] + \
                          loss_weights[2] * tower2loss['ratio_restore']
    tower2auc = {}
    for tower in towers:
        tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower], predictions=tower2pred[tower],
                                                    name="auc_" + tower)
    loss_weight_names = []
    weight_prefix = task_yaml.get('weight_prefix', 'weight_')
    tower2label_avg = {}
    tower2pred_avg = {}
    sample_tower2pred_avg = {}
    esmm_tower2pred_avg = {}
    tower2bias_avg = {}
    for tower in valid_towers:
        loss_weight_name = weight_prefix + tower
        loss_weight_names.append(loss_weight_name)
        raw_label_name = params.tower2label_name[tower]
        raw_label = tf.identity(features[raw_label_name], name=raw_label_name)
        tf.compat.v1.summary.histogram('label/' + raw_label_name, raw_label)

        label_avg = tf.reduce_mean(tower2label[tower], name="label_avg_" + tower)
        pred_avg = tf.reduce_mean(tower2pred[tower], name="pred_avg_" + tower)
        sample_pred_avg = tf.reduce_mean(tower2pred[tower], name="sample_pred_avg_" + tower)
        tower2label_avg['label_avg_' + tower] = label_avg
        tower2pred_avg['pred_avg_' + tower] = pred_avg
        sample_tower2pred_avg['sample_pred_avg_' + tower] = sample_pred_avg
        tf.compat.v1.summary.scalar('label/label_avg_' + tower, label_avg)
        tf.compat.v1.summary.scalar('pred/pred_avg_' + tower, pred_avg)
        tf.compat.v1.summary.scalar('pred/sample_pred_avg_' + tower, sample_pred_avg)

        esmm_pred_avg = tf.reduce_mean(tower2pred[tower], name="pct_" + tower)
        tf.compat.v1.summary.scalar('pred/pred_avg_pct' + tower, esmm_pred_avg)
        model_pred_avg = esmm_pred_avg
        esmm_tower2pred_avg['pct_' + tower] = esmm_pred_avg

        pred_bias_avg = tf.add(tf.reduce_mean(model_pred_avg), tf.negative(tf.reduce_mean(label_avg)),
                               name="pred_bias_avg_" + tower)
        tower2bias_avg['pred_bias_avg_' + tower] = pred_bias_avg
        tf.compat.v1.summary.scalar('pred/pred_bias_avg_' + tower, pred_bias_avg)
        # tf.compat.v1.summary.scalar('auc/auc_' + tower, tower2auc[tower][1])
        tf.compat.v1.summary.scalar('loss/loss_' + tower, tower2loss[tower])
    logging.info("debug>>> ------ build cal -------")
    tower_losses = [tower2loss[tower]]
    tower_grad_loss = tf.constant(0.0)
    logging.info("debug>>> ----all vars:-----" + str(tf.compat.v1.global_variables()))
    for var in tf.compat.v1.trainable_variables():
        logging.info("debug>>> ----trainable------" + str(var))
    ts_variables = tf.compat.v1.get_collection(
        ts.GraphKeys.SRM_VARIABLES if task_yaml['ts_version'] == '2.6.0' else ts.srm_variable.GraphKeys.SRM_VARIABLES)
    for var in ts_variables:
        logging.info("debug>>> ----ts trainable------" + str(var.name))
    tower_pred_loss = tf.add_n(tower_losses, name='pred_loss')
    total_loss = tf.identity(tf.add_n([tower_grad_loss, tower_pred_loss]), name="total_loss")
    tf.compat.v1.summary.scalar('loss/pred_loss', tower_pred_loss)
    tf.compat.v1.summary.scalar('loss/total_loss', total_loss)
    if mode == 'train':
        global_step = tf.compat.v1.train.get_or_create_global_step()
        logging.info("debug>>> ------ TRAIN -------")
        optimizer = get_optimizer(task_yaml['optimizer'], task_yaml['learning_rate'])
        pred_var_list = ts_variables + [var for var in tf.compat.v1.trainable_variables() if
                                        var.op.name not in loss_weight_names]
        normal_train_op = optimizer.minimize(tower_pred_loss, global_step=global_step, var_list=pred_var_list)
        # fix tf2 batch_normalization bug
        update_ops = tf.compat.v1.get_collection(tf.compat.v1.GraphKeys.UPDATE_OPS)
        train_op = tf.group([normal_train_op, update_ops])

        auc_metric = {}
        for tower in towers:
            auc_metric['auc_' + tower] = tower2auc[tower][1]
        log_info = {
            "loss": total_loss,
            "global_step": global_step,
        }
        log_info.update(auc_metric)
        log_info.update(tower2label_avg)
        log_info.update(tower2pred_avg)
        log_info.update(sample_tower2pred_avg)
        log_info.update(esmm_tower2pred_avg)
        log_info.update(tower2bias_avg)
        step_hook = tf.estimator.StepCounterHook(every_n_steps=500, every_n_secs=None, output_dir=None,
                                                 summary_writer=None)
        hooks = [
            tf.estimator.LoggingTensorHook(
                log_info,
                every_n_iter=task_yaml.get('log_steps', 10000)
            ),
            step_hook,
        ]
        args = params.args
        if task_yaml['is_debug']:
            profiler_hook = ts.estimator.ProfilerHook(save_steps=10000,
                                                      output_dir=os.path.join("hdfs://biphotdata/models/timeline/",
                                                                              os.getenv('DOMAIN_NAME')
                                                                              ),
                                                      show_dataflow=True,
                                                      show_memory=True
                                                      )
            hooks.append(profiler_hook)
        if ts.is_chief():
            args = params.args
            summary_hook = tf.estimator.SummarySaverHook(
                save_steps=task_yaml.get('summary_steps'),
                output_dir=task_yaml.get('tfboard_dir').format(task=args.task_name, dthm=params.save_dthm),
                scaffold=tf.compat.v1.train.Scaffold(summary_op=tf.compat.v1.summary.merge_all())
            )
            hooks.append(summary_hook)
        return {
            "loss": total_loss,
            "update_op": train_op,
            "hooks": hooks
        }
