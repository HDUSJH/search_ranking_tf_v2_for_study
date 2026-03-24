#!/usr/bin/env python
# coding=utf-8
import os
import numpy as np
import tensorflow as tf
import tensorps_tf as ts
from absl import logging
from datetime import timedelta, datetime
from frameworks.input_loki import get_sparse_embedded_0627, get_sparse_seq_embedded, get_dense_feature_input, get_dense_seq_feature_input, label_handler, get_sparse_seq_embedded_0627, get_dense_feature
from layers.dcn import build_cross_net_m
from layers.layer_utils import experts_layer_with_mmoe, build_fc_nets, experts_layer_with_dice
from layers.senet import build_senet_v2
from layers.embedding_look_up import sparse_embedding_lookup, sparse_seq_embedding_lookup
from utils.model_utils import get_optimizer, extract_fea, remove_laji_feas
from tensorps_tf.python.training import distributed_utils

# ======================== EGMN 模块定义 ========================
class EGMN(tf.keras.layers.Layer):
    """Exponential-Gaussian Mixture Network (TensorFlow 1.x 兼容版)"""
    def __init__(self, hidden_units, num_components=10, name='egmn', **kwargs):
        super(EGMN, self).__init__(name=name, **kwargs)
        self.hidden_units = hidden_units
        self.num_components = num_components
        self.share_mlp = None
        self.lambda_layer = None
        self.mixture_logits = None
        self.gauss_mu = None
        self.gauss_sigma = None

    def build(self, input_shape):
        # 共享 MLP
        layers = []
        for i, units in enumerate(self.hidden_units):
            layers.append(tf.keras.layers.Dense(units, activation=tf.nn.relu, name='share_dense_{}'.format(i)))
        self.share_mlp = tf.keras.Sequential(layers, name='share_mlp')

        # 指数分布参数 λ (rate)
        self.lambda_layer = tf.keras.layers.Dense(1, activation=tf.nn.softplus, name='lambda_layer')

        # 混合权重 (logits)
        self.mixture_logits = tf.keras.layers.Dense(self.num_components + 1, name='mixture_logits')

        # 高斯分量的 μ 和 σ
        self.gauss_mu = tf.keras.layers.Dense(self.num_components, activation=tf.nn.softplus, name='gauss_mu')
        self.gauss_sigma = tf.keras.layers.Dense(self.num_components, activation=tf.nn.softplus, name='gauss_sigma')
        super(EGMN, self).build(input_shape)

    def call(self, inputs):
        """
        inputs: [batch, feature_dim]
        returns: pi_logits, lambda_, mu, sigma
        """
        hidden = self.share_mlp(inputs)
        lambda_ = self.lambda_layer(hidden) + 1e-6  # [batch, 1]
        pi_logits = self.mixture_logits(hidden)      # [batch, comp+1]
        mu = self.gauss_mu(hidden) + 1.0 / lambda_   # [batch, comp]
        sigma = self.gauss_sigma(hidden) + 1e-6      # [batch, comp]
        return pi_logits, lambda_, mu, sigma

    def _exp_log_prob(self, rate, x):
        """指数分布的对数概率 (x >= 0)"""
        # rate: [batch,1], x: [batch,1]
        return tf.math.log(rate + 1e-8) - rate * x

    def _normal_log_prob(self, mu, sigma, x):
        """正态分布的对数概率"""
        return -0.5 * ((x - mu) / sigma) ** 2 - tf.math.log(sigma + 1e-8) - 0.5 * np.log(2.0 * np.pi)

    def _truncated_normal_log_prob(self, mu, sigma, x, lower_bound=0.0):
        """截断正态分布的对数概率 (截断到 lower_bound 以上)"""
        log_prob = self._normal_log_prob(mu, sigma, x)
        # 计算截断因子: P(x >= lower_bound)
        z = (lower_bound - mu) / sigma
        # 标准正态 CDF: Φ(z) = 0.5 * (1 + erf(z / sqrt(2)))
        cdf_lower = 0.5 * (1.0 + tf.math.erf(z / tf.sqrt(2.0)))
        prob_ge = 1.0 - cdf_lower
        return log_prob - tf.math.log(prob_ge + 1e-8)

    def loss(self, y_true, pi_logits, lambda_, mu, sigma):
        """
        计算 EGMN 损失
        y_true: [batch] 真实标签
        pi_logits, lambda_, mu, sigma: 模型输出
        """
        batch_size = tf.shape(y_true)[0]
        y_true = tf.reshape(y_true, [-1, 1])  # [batch,1]

        # 指数分布对数概率 (快滑峰)
        log_prob_short = self._exp_log_prob(lambda_, y_true)  # [batch,1]

        # 高斯分量对数概率
        log_prob_gauss_list = []
        for comp_idx in range(self.num_components):
            mu_c = mu[:, comp_idx:comp_idx+1]
            sigma_c = sigma[:, comp_idx:comp_idx+1]
            log_prob = self._truncated_normal_log_prob(mu_c, sigma_c, y_true, lower_bound=0.0)
            log_prob_gauss_list.append(log_prob)
        log_prob_all = tf.concat([log_prob_short] + log_prob_gauss_list, axis=1)  # [batch, comp+1]

        # 负对数似然
        log_mix_probs = tf.nn.log_softmax(pi_logits, axis=1)
        total_log_prob = tf.reduce_logsumexp(log_mix_probs + log_prob_all, axis=1, keepdims=True)
        nll_loss = -tf.reduce_mean(total_log_prob)

        # 回归损失 (L1)
        mix_probs = tf.nn.softmax(pi_logits, axis=1)
        pred = tf.reduce_sum(mix_probs * tf.concat([1.0 / lambda_, mu], axis=1), axis=1, keepdims=True)
        reg_loss = tf.reduce_mean(tf.abs(pred - y_true))

        # 混合熵损失 (可选)
        entropy_loss = tf.reduce_mean(tf.reduce_sum(mix_probs * tf.math.log(mix_probs + 1e-8), axis=1))

        return nll_loss, reg_loss, entropy_loss

    def predict(self, inputs):
        """返回预测期望值"""
        pi_logits, lambda_, mu, sigma = self.call(inputs)
        mix_probs = tf.nn.softmax(pi_logits, axis=1)
        pred = tf.reduce_sum(mix_probs * tf.concat([1.0 / lambda_, mu], axis=1), axis=1, keepdims=True)
        return tf.squeeze(pred, axis=1)  # [batch]

# ======================== 原有辅助函数 ========================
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
    need_remove_feature_list = []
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
    logging.info("debug>>> feature_overview sparse_feat_num:{},sparse_seq_num:{},dense_num:{},dense_seq_num:{},show user_id batch_size: {}".format(
            sparse_feat_num, sparse_seq_num, dense_feat_num, dense_seq_feat_num, batch_size))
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
        logging.info("task_number:{} type:{},index:{},epoch: {},mask fea:{}, feat_index:{}".format(task_number,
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
    embedding_size = 64
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_dense_seq_lm64_emb", value_dim=embedding_size,
                                                initializer=tf.constant_initializer(0.0),
                                                freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable
    embedding_size = 1
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_sim_dim{}_emb".format(embedding_size),
                                                value_dim=embedding_size,
                                                initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable

    # 要attention的特征和不要的区分开
    features, attn_feas = remove_laji_feas(features, attn_feature_list, need_remove_feature_list, mode)

    logging.info("debug>>> ------ build sparse feature -------")
    sparse_fc_inputs = get_sparse_embedded_0627(features, emb_variables, params, mode, attn_feature_list)
    logging.info("debug>>>sparse_fc_inputs shape {}".format(sparse_fc_inputs))
    logging.info("debug>>> ------ build sparse seq feature -------")
    sparse_seq_fc_input = get_sparse_seq_embedded_0627(features, emb_variables, params, mode, attn_feature_list)
    logging.info("debug>>>sparse_seq_fc_input shape {}".format(sparse_seq_fc_input))
    logging.info("debug>>> ------ build attn feature -------")

    attn_seq_emb_variable_24 = emb_variables[24]
    attn_tgt_emb_variable_24 = attn_seq_emb_variable_24
    attn_seq_emb_variable_6 = ts.srm_variable.get_variable(name="emb_variable_seqattn8", value_dim=6,
                                                           initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                           freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                           ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)
    attn_tgt_emb_variable_8 = attn_seq_emb_variable_6
    attn_w_emb_variable_8 = ts.srm_variable.get_variable(name="emb_variable_attnw8", value_dim=8,
                                                         initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                         freq_filter_threshold=3, ts_expire_threshold=3600 * 24 * 180,
                                                         ts_now=params.train_ts, is_train=is_train, key_dtype=tf.int64)

    # 全部序列
    all_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ct2_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ct3_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_brand_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_ts_gap_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_od_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_click_page_id_list', mode,task_yaml['sparse_seq_behavior_len'])
    all_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_click_price_list_ratio',task_yaml['sparse_seq_behavior_len'])
    all_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_click_price_list_quantile', mode,
                                                task_yaml['sparse_seq_behavior_len'])
    all_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ct2_list', mode,
                                   task_yaml['sparse_seq_behavior_len'])
    all_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ct3_list', mode,
                                   task_yaml['sparse_seq_behavior_len'])
    all_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_brand_list', mode,
                                     task_yaml['sparse_seq_behavior_len'])
    all_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_ts_gap_list', mode,
                                      task_yaml['sparse_seq_behavior_len'])
    all_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_od_list', mode,
                                  task_yaml['sparse_seq_behavior_len'])
    all_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_add_page_id_list', mode,
                                       task_yaml['sparse_seq_behavior_len'])
    all_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_add_price_list_ratio', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    all_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_add_price_list_quantile', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    all_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ct2_list', mode,
                                     task_yaml['sparse_seq_behavior_len'])
    all_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ct3_list', mode,
                                     task_yaml['sparse_seq_behavior_len'])
    all_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_brand_list', mode,
                                       task_yaml['sparse_seq_behavior_len'])
    all_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_ts_gap_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    all_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_od_list', mode,
                                    task_yaml['sparse_seq_behavior_len'])
    all_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_order_page_id_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    all_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_order_price_list_ratio', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    all_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_order_price_list_quantile', mode,
                                                task_yaml['sparse_seq_behavior_len'])
    all_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ct2_list', mode,
                                    task_yaml['sparse_seq_behavior_len'])
    all_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ct3_list', mode,
                                    task_yaml['sparse_seq_behavior_len'])
    all_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_brand_list', mode,
                                      task_yaml['sparse_seq_behavior_len'])
    all_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_ts_gap_list', mode,
                                       task_yaml['sparse_seq_behavior_len'])
    all_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_od_list', mode,
                                   task_yaml['sparse_seq_behavior_len'])
    all_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_like_page_id_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    all_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_like_price_list_ratio', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    all_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_like_price_list_quantile', mode,
                                               task_yaml['sparse_seq_behavior_len'])

    # hardsearch子序列
    same_ct2_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ct2_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ct3_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_brand_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_ts_gap_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_od_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_page_id_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_price_list_ratio', mode,
                                                  task_yaml['sparse_seq_behavior_len'])
    same_ct2_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_click_price_list_quantile',
                                                     mode, task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ct2_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ct3_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_brand_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_ts_gap_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_od_list', mode,
                                       task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_page_id_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_price_list_ratio', mode,
                                                task_yaml['sparse_seq_behavior_len'])
    same_ct2_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_add_price_list_quantile',
                                                   mode, task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ct2_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ct3_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_brand_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_ts_gap_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_od_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_page_id_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_price_list_ratio', mode,
                                                  task_yaml['sparse_seq_behavior_len'])
    same_ct2_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_order_price_list_quantile',
                                                     mode, task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ct2_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ct3_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_brand_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_ts_gap_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_od_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_page_id_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_price_list_ratio', mode,
                                                 task_yaml['sparse_seq_behavior_len'])
    same_ct2_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct2_like_price_list_quantile',
                                                    mode, task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ct2_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ct3_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_brand_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_ts_gap_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_od_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_page_id_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_price_list_ratio', mode,
                                                  task_yaml['sparse_seq_behavior_len'])
    same_ct3_click_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_click_price_list_quantile',
                                                     mode, task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ct2_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ct3_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_brand_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_ts_gap_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_od_list', mode,
                                       task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_page_id_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_price_list_ratio', mode,
                                                task_yaml['sparse_seq_behavior_len'])
    same_ct3_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_add_price_list_quantile',
                                                   mode, task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ct2_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ct3_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_brand_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_ts_gap_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_od_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_page_id_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_price_list_ratio', mode,
                                                  task_yaml['sparse_seq_behavior_len'])
    same_ct3_order_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_order_price_list_quantile',
                                                     mode, task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ct2_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ct3_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_brand_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_ts_gap_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_od_list', mode,
                                        task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_page_id_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_price_list_ratio', mode,
                                                 task_yaml['sparse_seq_behavior_len'])
    same_ct3_like_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_ct3_like_price_list_quantile',
                                                    mode, task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ct2_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ct3_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_brand_click_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_brand_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_brand_click_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_ts_gap_list', mode,
                                               task_yaml['sparse_seq_behavior_len'])
    same_brand_click_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_od_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_brand_click_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_page_id_list', mode,
                                                task_yaml['sparse_seq_behavior_len'])
    same_brand_click_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_click_price_list_ratio',
                                                    mode, task_yaml['sparse_seq_behavior_len'])
    same_brand_click_price_list_quantile = extract_fea(attn_feas,
                                                       'up0617_sparse_seq_same_brand_click_price_list_quantile', mode,
                                                       task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ct2_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ct3_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_brand_add_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_brand_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_brand_add_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_ts_gap_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_brand_add_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_od_list', mode,
                                         task_yaml['sparse_seq_behavior_len'])
    same_brand_add_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_page_id_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_brand_add_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_price_list_ratio', mode,
                                                  task_yaml['sparse_seq_behavior_len'])
    same_brand_add_price_list_quantile = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_add_price_list_quantile',
                                                     mode, task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ct2_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ct3_list', mode,
                                            task_yaml['sparse_seq_behavior_len'])
    same_brand_order_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_brand_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_brand_order_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_ts_gap_list', mode,
                                               task_yaml['sparse_seq_behavior_len'])
    same_brand_order_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_od_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_brand_order_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_page_id_list', mode,
                                                task_yaml['sparse_seq_behavior_len'])
    same_brand_order_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_order_price_list_ratio',
                                                    mode, task_yaml['sparse_seq_behavior_len'])
    same_brand_order_price_list_quantile = extract_fea(attn_feas,
                                                       'up0617_sparse_seq_same_brand_order_price_list_quantile', mode,
                                                       task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ct2_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ct2_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ct3_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ct3_list', mode,
                                           task_yaml['sparse_seq_behavior_len'])
    same_brand_like_brand_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_brand_list', mode,
                                             task_yaml['sparse_seq_behavior_len'])
    same_brand_like_ts_gap_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_ts_gap_list', mode,
                                              task_yaml['sparse_seq_behavior_len'])
    same_brand_like_od_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_od_list', mode,
                                          task_yaml['sparse_seq_behavior_len'])
    same_brand_like_page_id_list = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_page_id_list', mode,
                                               task_yaml['sparse_seq_behavior_len'])
    same_brand_like_price_list_ratio = extract_fea(attn_feas, 'up0617_sparse_seq_same_brand_like_price_list_ratio',
                                                   mode, task_yaml['sparse_seq_behavior_len'])
    same_brand_like_price_list_quantile = extract_fea(attn_feas,
                                                      'up0617_sparse_seq_same_brand_like_price_list_quantile', mode,
                                                      task_yaml['sparse_seq_behavior_len'])
    query_seg_list_fea = extract_fea(features, 'qp_10050_sparse_seq_query_seg_lst', mode,
                                     task_yaml['sparse_seq_len'])  # Tensor("Placeholder:0", shape=(None,), dtype=int64)

    # 准备attention (以下为关键部分，保留)
    target_user_feature, target_query_feature, target_cate2_feature, target_cate3_feature, target_brand_feature = \
        features['user_10060_sparse_user_id'], features['qp_10050_sparse_query'], features['qp_10050_sparse_cate2'], \
        features['qp_10050_sparse_seq_cate3'], features['qp_10050_sparse_seq_brandsn']
    if mode == "serving":
        target_cate3_feature_first = target_cate3_feature[0: 1]
        target_brand_feature_first = target_brand_feature[0: 1]
        # query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])
        # 使用 tf.concat 替换，20260306因为export出问题
        batch_size = tf.shape(query_seg_list_fea)[0]
        zeros = tf.zeros([batch_size, 150], dtype=query_seg_list_fea.dtype)
        query_seg_list = tf.concat([query_seg_list_fea, zeros], axis=1)
    else:
        target_cate3_feature_first = target_cate3_feature[:, 0: 1]
        target_brand_feature_first = target_brand_feature[:, 0: 1]
        # query_seg_list = tf.pad(query_seg_list_fea, [[0, 0], [0, 150]])  # shape=(None, 200), dtype=int64
        # 使用 tf.concat 替换，20260306因为export出问题
        batch_size = tf.shape(query_seg_list_fea)[0]
        zeros = tf.zeros([batch_size, 150], dtype=query_seg_list_fea.dtype)
        query_seg_list = tf.concat([query_seg_list_fea, zeros], axis=1)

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
    query_seg_list_mlp_emb = tf.compat.v1.layers.dense(inputs=query_seg_lst_emb, units=48, activation=None, use_bias=True, name="query_fuse_mlp1")

    target_query_emb_tile = tf.tile(target_query_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])
    target_cate2_tile = tf.tile(target_cate2_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])
    target_cate3_tile = tf.tile(target_cate3_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])
    target_brand_tile = tf.tile(target_brand_emb, [1, task_yaml['sparse_seq_behavior_len'], 1])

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
    din_emb_list_2 = [tf.expand_dims(tensor, axis=1) for tensor in din_emb_list]
    din_inputs = tf.concat(din_emb_list_2, axis=1)
    logging.info("debug>>> ------ build dense feature -------")
    logging.info("debug>>> ------ build dense seq feature -------")

    logging.info("debug>>> ------ build labels -------")
    if task_yaml['label_version'] == 'unified':
        # has_label = True if 'ratio' in features else False
        has_label = True if 'ratio_add' in features else False
    else:
        logging.info("task_yaml['label_version'] error")


    tower2label = {}
    valid_towers = task_yaml["valid_towers"]#valid_towers: [ "ratio" ]
    logging.info("debug>>> is_training: {}, has_label: {}".format(is_train, has_label))
    if has_label:
        raw_label = tf.reshape(features['ratio'], shape=[-1], name="labels_ratio")
        clipped_ratio = tf.clip_by_value(raw_label, 0.1, 3, name="clip_labels_ratio")
        tower2label['ratio'] = clipped_ratio
    # if 'qp_10050_dense_video_duration' in features:
    #     duration_raw = features['qp_10050_dense_video_duration']
    # elif 'duration' in features:
    #     duration_raw = features['duration']
    # else:
    #     # 如果找不到，报错或设0
    #     raise KeyError("duration feature not found in features")
    # duration = tf.reshape(duration_raw, [-1, 1])  # [batch,1]

    logging.info("debug>>> ------ build senet -------")
    dense_feature_fc_input = get_dense_feature(features, params, ['qp_10050_element_cate3_max'])
    if dense_feature_fc_input == 'no_dense_feature':
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [din_inputs]
    else:
        logging.info("model_fn in dense_feature_fc_input is {}".format(dense_feature_fc_input))#Tensor("dense_concat_fc_inputs:0", shape=(None, 5), dtype=float32)
        expanded_tensor = tf.expand_dims(dense_feature_fc_input, axis=1)
        logging.info("dense_feature_fc_input,expanded_tensor: {}".format(expanded_tensor))#Tensor("ExpandDims_32:0", shape=(None, 1, 5), dtype=float32)
        logging.info("sparse_fc_inputs: {}".format(sparse_fc_inputs))# is list：[<tf.Tensor 'sparse_dim24_fc_inputs/sparse_dim24_fc_inputs:0' shape=(None, 1, 24) dtype=float32>, <tf.Tensor 'sparse_dim12_fc_inputs:0' shape=(None, 240, 12) dtype=float32>]
        logging.info("sparse_seq_fc_input: {}".format(sparse_seq_fc_input))#Tensor("sparse_seq_dim24_fc_inputs:0", shape=(None, 8, 24), dtype=float32)
        logging.info("din_inputs: {}".format(din_inputs))#Tensor("concat_96:0", shape=(None, 16, 48), dtype=float32)
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [expanded_tensor] + [din_inputs]
    # 精排这个值是2，在task.yaml改
    cross_feats = build_senet_v2(inputs, is_train, batch_size, squeeze_ratio=task_yaml['senet_sqz_ratio'],senet_op='mean', kernel_initializer=kernel_initializer, scope='senet_sparse')
    cross_inputs = build_cross_net_m(cross_feats, is_train, num_layer=task_yaml['dcn_layer_num'])
    fc_inputs = cross_inputs
    logging.info("debug>>> fc_inputs: {}".format(fc_inputs))  # case_a: shape=(None, 5537), dtype=float32
    logging.info("debug>>> ------ build egmn layer -------")
    tower = 'ratio'
    # ========== EGMN 模型 ==========
    # 从 task_yaml 读取超参数
    egmn_hidden_units = task_yaml.get('egmn_hidden_units', [256, 128, 64])
    egmn_num_components = task_yaml.get('egmn_num_components', 10)
    egmn_alpha = task_yaml.get('egmn_alpha', 0.1)   # 熵损失权重
    egmn_beta = task_yaml.get('egmn_beta', 1.0)     # 回归损失权重
    egmn_layer = EGMN(hidden_units=egmn_hidden_units, num_components=egmn_num_components, name='EGMN')
    pi_logits, lambda_, mu, sigma = egmn_layer(fc_inputs)
    # 计算损失 (仅在训练时)
    if has_label:
        nll_loss, reg_loss, entropy_loss = egmn_layer.loss(y_true=tower2label['ratio'],pi_logits=pi_logits,lambda_=lambda_,mu=mu,sigma=sigma)
        total_loss = nll_loss + egmn_alpha * entropy_loss + egmn_beta * reg_loss
    else:
        total_loss = tf.constant(0.0)# 无标签时，损失设为0（预测模式）
    # 预测值
    pred_ratio = egmn_layer.predict(fc_inputs)   # [batch]
    # ========== 构建输出 ==========
    outputs = {}
    outputs.update({'p_ratio': tf.reshape(pred_ratio, shape=[-1, 1])})
    outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
    if mode == 'predict' or mode == 'serving':
        logging.info("debug>>> ---- build tf-serving predict or serving----")
        if 'logid' in features:
            outputs.update({'logid': tf.reshape(features["logid"], shape=[-1, 1])})
        outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
        outputs['qp_cate3_max'] = tf.reshape(features["qp_10050_element_cate3_max"], shape=[-1, 1])
        outputs['query_quantile_10'] = tf.reshape(features["qprice_10187_dense_query_quantile_10"], shape=[-1, 1])
        outputs['query_quantile_25'] = tf.reshape(features["qprice_10187_dense_query_quantile_25"], shape=[-1, 1])
        outputs['query_quantile_50'] = tf.reshape(features["qprice_10187_dense_query_quantile_50"], shape=[-1, 1])
        outputs['query_quantile_75'] = tf.reshape(features["qprice_10187_dense_query_quantile_75"], shape=[-1, 1])
        outputs['query_quantile_90'] = tf.reshape(features["qprice_10187_dense_query_quantile_90"], shape=[-1, 1])
        if has_label:
            outputs.update({'labels_ratio': tf.reshape(tower2label['ratio'], shape=[-1, 1])})
        return outputs

    # ========== 训练模式 ==========
    logging.info("debug>>> ------ build metric -------")
    # 计算 MAE 和 AUC (可选)
    mae = tf.compat.v1.metrics.mean_absolute_error(labels=tower2label['ratio'], predictions=pred_ratio)
    # 将标签二值化用于 AUC (此处用 0.5 作为阈值，可根据实际调整)
    auc_label = tf.cast(tower2label['ratio'] > 0.5, tf.float32)
    auc = tf.compat.v1.metrics.auc(labels=auc_label, predictions=pred_ratio)

    # 记录标量
    tf.compat.v1.summary.scalar('loss/total_loss', total_loss)
    tf.compat.v1.summary.scalar('loss/nll_loss', nll_loss)
    tf.compat.v1.summary.scalar('loss/reg_loss', reg_loss)
    tf.compat.v1.summary.scalar('loss/entropy_loss', entropy_loss)
    tf.compat.v1.summary.scalar('metric/mae', mae[1])
    tf.compat.v1.summary.scalar('metric/auc', auc[1])

    if mode == 'train':
        global_step = tf.compat.v1.train.get_or_create_global_step()
        logging.info("debug>>> ------ TRAIN -------")
        optimizer = get_optimizer(task_yaml['optimizer'], task_yaml['learning_rate'])
        # 训练所有可训练变量
        trainable_vars = tf.compat.v1.trainable_variables()
        normal_train_op = optimizer.minimize(total_loss, global_step=global_step, var_list=trainable_vars)
        # 处理 BatchNormalization 的更新操作
        update_ops = tf.compat.v1.get_collection(tf.compat.v1.GraphKeys.UPDATE_OPS)
        train_op = tf.group([normal_train_op, update_ops])
        # 日志信息
        log_info = {"loss": total_loss,"nll": nll_loss,"reg": reg_loss,"entropy": entropy_loss,"mae": mae[1],"auc": auc[1],"global_step": global_step,}
        # 添加原有 hooks (保留)
        step_hook = tf.estimator.StepCounterHook(every_n_steps=500, every_n_secs=None, output_dir=None,summary_writer=None)
        hooks = [tf.estimator.LoggingTensorHook(log_info,every_n_iter=task_yaml.get('log_steps', 10000)),step_hook,]
        if task_yaml['is_debug']:
            profiler_hook = ts.estimator.ProfilerHook(save_steps=10000,output_dir=os.path.join("hdfs://biphotdata/models/timeline/",os.getenv('DOMAIN_NAME')),show_dataflow=True,show_memory=True)
            hooks.append(profiler_hook)
        if ts.is_chief():
            summary_hook = tf.estimator.SummarySaverHook(save_steps=task_yaml.get('summary_steps'),output_dir=task_yaml.get('tfboard_dir').format(task=params.args.task_name, dthm=params.save_dthm),scaffold=tf.compat.v1.train.Scaffold(summary_op=tf.compat.v1.summary.merge_all()))
            hooks.append(summary_hook)
        return {
            "loss": total_loss,
            "update_op": train_op,
            "hooks": hooks
        }