#!/usr/bin/env python
# coding=utf-8

"""
Name:        multi-task
Author:      jerry01.he
Created:     2020/1/13 12:00
"""

import os
import tensorflow as tf
import tensorps_tf as ts
from absl import logging
from datetime import timedelta, datetime
from frameworks.inputs_prue import get_sparse_embedded, get_sparse_seq_embedded, get_dense_feature_input, \
    get_dense_seq_feature_input,label_handler
from layers.dcn import build_cross_net_m
from layers.layer_utils import experts_layer_with_mmoe, build_fc_nets
from layers.senet import build_senet_v2
from layers.embedding_look_up import sparse_embedding_lookup,sparse_seq_embedding_lookup
from utils.constants import Constants
from utils.model_utils import get_optimizer, get_sample_logits_v2,extract_fea,remove_attn_feas
from tensorps_tf.python.training import distributed_utils
from tensorps_tf.python.ops.csr import csr_padding


def upsert_fn(features):

    logging.info(f"[DEBUG] current mode is upsert")

    features = {
        k: tf.bitcast(v, tf.uint64) if v.dtype == tf.int64 else v
        for k, v in features.items()
    }

    item_id_feat_name = 'hashid'
    item_vec_feat_name = 'dense_seq_lm64_emb'

    a_lonely_variable = tf.compat.v1.get_variable("a", tf.TensorShape([1]), dtype=tf.float32)

    emb_dict = dict()

    emb_dict[item_vec_feat_name] = ts.srm_variable.get_variable(
            name="emb_variable_{}".format(item_vec_feat_name),
            value_dim=int(64),
            initializer=tf.compat.v1.zeros_initializer(),
            is_train=False,
        )

    v_key = tf.reshape(features[item_id_feat_name], [-1])
    upsert_op_list = []

    v_upsert = emb_dict[item_vec_feat_name].upsert(v_key, features[item_vec_feat_name])
    upsert_op_list.append(v_upsert)

    return upsert_op_list


def cal_seq_att_detail(rtclk_attention_v_emb,rtclk_attention_qk_emb,units,scope):
      net=rtclk_attention_qk_emb
      for idx, unit in enumerate(units):
        net = tf.compat.v1.layers.dense(inputs=net,
                                           units=unit,
                                           activation=tf.nn.relu,
                                           use_bias=True,
                                           name="att_mlp_{}_{}".format(idx,scope))
      att_w=tf.compat.v1.layers.dense(inputs=net,
                                           units=1,
                                           activation=tf.math.sigmoid,                                           
                                           use_bias=True,
                                           name="att_mlp_out_{}".format(scope))
      att_wo=tf.squeeze(att_w,axis=2)
      att_w2=tf.expand_dims(att_wo,axis=1)
      att_emb = tf.squeeze(tf.matmul(att_w2, rtclk_attention_v_emb),axis=1)
      #att_emb=tf.compat.v1.Print(att_emb,[att_w,rtclk_attention_v_emb,att_emb,
      #                        rtclk_attention_qk_emb],message='cal_seq_att_detail_'+scope,summarize=100)
      return att_emb,att_wo

def tran_att_w_to_emb(rclk_att_w0,rtclk_goods,attn_w_emb_variable,batch_size):
    rclk_att_w=tf.stop_gradient(rclk_att_w0*tf.cast(tf.not_equal(rtclk_goods,0),tf.float32))
    
    #rclk_att_w_bk=tf.cast(tf.math.ceil(rclk_att_w*20.0),tf.int32)
    #c=tf.tile(tf.constant([[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]]),[batch_size,1])
    #rclk_att_w_bk=tf.concat([rclk_att_w_bk,c],axis=-1)
    #hist_w=tf.reshape(tf.cast( tf.math.bincount(rclk_att_w_bk,axis=-1),tf.float32)-1,[batch_size,21])*0.01
    
    rclk_att_w1=tf.cast(tf.math.ceil(50*tf.math.reduce_sum(rclk_att_w,axis=1)),tf.int64)+100
    rclk_att_w2=tf.cast(tf.math.ceil(50*tf.math.reduce_max(rclk_att_w,axis=1)),tf.int64)

    emb1 = ts.embedding_lookup_ops.embedding_lookup(
        params=attn_w_emb_variable,
        ids=rclk_att_w1,
        name="attn_w_embedding_lookup" )
    emb2 = ts.embedding_lookup_ops.embedding_lookup(
        params=attn_w_emb_variable,
        ids=rclk_att_w2,
        name="attn_w_embedding_lookup" )
    #emb=tf.compat.v1.Print(emb,[emb,hist_w,rclk_att_w0,
    #                          rtclk_goods],message='tran_att_w',summarize=100)
    return tf.concat([emb1,emb2],axis=-1)

def cal_seq_att(rtclk_goods,rtclk_spu,rtclk_ct3,rtclk_brand,rtclk_tm,rtclk_od,tagt_goods,tagt_spu,tagt_goods_emb,tagt_spu_emb,tagt_ct3_emb,
                tagt_brand_emb,query_emb,attn_seq_emb_variable_24, attn_seq_emb_variable_8,
                attn_w_emb_variable_8,batch_size, mode,features,task_yaml,scope):
    #severing或者csr的样本 需要用csr格式的padding
    if mode=='serving':
        rtclk_spu_padding = csr_padding(rtclk_spu,padding_cols=task_yaml['sparse_seq_len'])
        rtclk_goods_padding =  csr_padding(rtclk_goods,padding_cols=task_yaml['sparse_seq_len'])

        rtclk_goods_padding= tf.tile(tf.reshape(rtclk_goods_padding,[-1,task_yaml['sparse_seq_len']]), [batch_size, 1 ])
        rtclk_spu_padding= tf.tile(tf.reshape(rtclk_spu_padding,[-1,task_yaml['sparse_seq_len']]), [batch_size, 1 ])
    #不severing的时候 不需要复制一遍
    elif task_yaml['sample_type'] == 'csr':
        logging.info("debug>>> ------csr_sample -------")
        rtclk_spu_padding = csr_padding(rtclk_spu,padding_cols=task_yaml['sparse_seq_len'])
        rtclk_goods_padding =  csr_padding(rtclk_goods,padding_cols=task_yaml['sparse_seq_len'])

        rtclk_goods_padding= tf.reshape(rtclk_goods_padding,[-1,task_yaml['sparse_seq_len']])
        rtclk_spu_padding= tf.reshape(rtclk_spu_padding,[-1,task_yaml['sparse_seq_len']])
    else:
        rtclk_spu_padding=rtclk_spu
        rtclk_goods_padding=rtclk_goods

        rtclk_goods_padding=  tf.reshape(rtclk_goods_padding,[-1,task_yaml['sparse_seq_len']]) 
        rtclk_spu_padding=  tf.reshape(rtclk_spu_padding,[-1,task_yaml['sparse_seq_len']]) 


    rtclk_same=tf.stop_gradient(tf.expand_dims(
            tf.cast(tf.equal(rtclk_goods_padding,tagt_goods),tf.float32),-1))
    rtclk_samespu=tf.stop_gradient(tf.expand_dims(
            tf.cast(tf.equal(rtclk_spu_padding,tagt_spu),tf.float32),-1))

    #新版本attn_emb_look_up
    rtclk_goods_emb=sparse_seq_embedding_lookup(attn_seq_emb_variable_24,rtclk_goods,'attn_seq_emb_lookup_rtclk_goods_emb',features['dense_ts'][0], batch_size, mode,task_yaml['sparse_seq_len'],1,24,None,task_yaml['sample_type'],False)
    rtclk_spu_emb=sparse_seq_embedding_lookup(attn_seq_emb_variable_24,rtclk_spu,'attn_seq_emb_lookup_rtclk_spu_emb',features['dense_ts'][0], batch_size, mode,task_yaml['sparse_seq_len'],1,24,None,task_yaml['sample_type'],False)
    rtclk_ct3_emb=sparse_seq_embedding_lookup(attn_seq_emb_variable_8,rtclk_ct3,'attn_seq_emb_lookup_rtclk_ct3_emb',features['dense_ts'][0], batch_size, mode,task_yaml['sparse_seq_len'],1,8,None,task_yaml['sample_type'],False)
    rtclk_brand_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_8,rtclk_brand,'attn_seq_emb_lookup_rtclk_brand_emb',features['dense_ts'][0], batch_size, mode,task_yaml['sparse_seq_len'],1,8,None,task_yaml['sample_type'],False)
    rtclk_tm_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_8,rtclk_tm,'attn_seq_emb_lookup_rtclk_tm_emb',features['dense_ts'][0], batch_size, mode,task_yaml['sparse_seq_len'],1,8,None,task_yaml['sample_type'],False)
    rtclk_od_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_8,rtclk_od,'attn_seq_emb_lookup_rtclk_od_emb',features['dense_ts'][0], batch_size, mode,task_yaml['sparse_seq_len'],1,8,None,task_yaml['sample_type'],False)

    #last_rtclk_goods_emb=rtclk_goods_emb[:,0,:]
    #last_rtclk_spu_emb=rtclk_spu_emb[:,0,:]
    #last_rtclk_ct3_emb=rtclk_ct3_emb[:,0,:]
    #last_rtclk_brand_emb=rtclk_brand_emb[:,0,:]
    #last_rtclk_tm_emb=rtclk_tm_emb[:,0,:]
    #last_rtclk_tm_emb=tf.compat.v1.Print(last_rtclk_tm_emb,[rtclk_same,rtclk_goods_emb,rtclk_ct3_emb,
    #                                                        rtclk_brand_emb,rtclk_tm_emb,rtclk_od_emb],
                                                             #message='cal_seq_att_'+scope,summarize=100)
    #rtclk_attention_qk_lst=[tagt_goods_emb,tagt_ct3_emb,tagt_brand_emb,
    #                        rtclk_goods_emb,rtclk_ct3_emb,rtclk_brand_emb,rtclk_same,
    #                        rtclk_tm_emb,rtclk_od_emb,query_emb,
    #                        tagt_goods_emb*rtclk_goods_emb,tagt_ct3_emb*rtclk_ct3_emb,
    #                        tagt_brand_emb*rtclk_brand_emb,
    #                        query_emb*tf.concat([rtclk_goods_emb,rtclk_ct3_emb,rtclk_brand_emb],axis=-1)]
    rtclk_attention_qk_lst=[tagt_goods_emb,tagt_spu_emb,tagt_ct3_emb,tagt_brand_emb,
                            rtclk_goods_emb,rtclk_spu_emb,rtclk_ct3_emb,rtclk_brand_emb,rtclk_same,
                            rtclk_tm_emb,rtclk_od_emb,rtclk_samespu,
                            tagt_goods_emb*rtclk_goods_emb,tagt_spu_emb*rtclk_spu_emb,tagt_ct3_emb*rtclk_ct3_emb,
                             tagt_brand_emb*rtclk_brand_emb,query_emb,query_emb*tf.concat([tagt_goods_emb,tagt_spu_emb,tagt_ct3_emb,tagt_brand_emb],axis=-1),query_emb*tf.concat([rtclk_goods_emb,rtclk_spu_emb,rtclk_ct3_emb,rtclk_brand_emb],axis=-1),query_emb*tf.concat([rtclk_goods_emb,rtclk_spu_emb,rtclk_ct3_emb,rtclk_brand_emb],axis=-1)*tf.concat([rtclk_goods_emb,rtclk_spu_emb,rtclk_ct3_emb,rtclk_brand_emb],axis=-1)]
    rtclk_attention_qk_emb=tf.concat(rtclk_attention_qk_lst,axis=-1)
    rtclk_attention_v_emb=tf.concat([rtclk_goods_emb,rtclk_spu_emb,rtclk_ct3_emb,rtclk_brand_emb],axis=-1)

    rtclk_att_out,rclk_att_w=cal_seq_att_detail(rtclk_attention_v_emb,rtclk_attention_qk_emb,units=[16],scope=scope)
    rclk_att_w=tf.stop_gradient(rclk_att_w)

    #rclk_att_w_emb=tran_att_w_to_emb(rclk_att_w, rtclk_goods_padding ,attn_w_emb_variable_8,batch_size)
    #return rtclk_att_out
    return  rtclk_att_out 

def model_fn(features, mode, params):
    logging.info("[DEBUG] params.args.task_steps:{}".format(params.args.task_steps))

    if params.args.task_steps == "upsert" or params.args.task_steps == "upsert_v4" or params.args.task_steps == 'upsert_and_daily_train':
        upsert_op = upsert_fn(features)
        logging.info("debug>>> ------ upsert lm embeddings -------")
        return {"upsert_op": upsert_op}

    datetime_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    logging.info("features : {}".format(features))
    task_yaml = params.task_yaml
    feature_conf = params.feature_conf
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    
    #重新修改ts的类型
    dense_ts = tf.cast(features['dense_ts'], tf.uint32)
    features['dense_ts'] = dense_ts

    attn_feature_list=['sparse_seq_all_clkrt_g',
                 'sparse_seq_all_clkrt_s','sparse_seq_all_clkrt_c','sparse_seq_all_clkrt_b',
                 'sparse_seq_all_clkrt_tm','sparse_seq_all_clkrt_od','sparse_seq_ct3_clkrt_g','sparse_seq_ct3_clkrt_s',
                 'sparse_seq_ct3_clkrt_c','sparse_seq_ct3_clkrt_b','sparse_seq_ct3_clkrt_tm',
                 'sparse_seq_ct3_clkrt_od','sparse_seq_all_colrt_g','sparse_seq_all_colrt_c','sparse_seq_all_colrt_s',
                 'sparse_seq_all_colrt_b','sparse_seq_all_colrt_tm','sparse_seq_all_colrt_od',
                 'sparse_seq_ct3_colrt_g','sparse_seq_ct3_colrt_c','sparse_seq_ct3_colrt_b','sparse_seq_ct3_colrt_s',
                 'sparse_seq_ct3_colrt_tm','sparse_seq_ct3_colrt_od','sparse_seq_all_cartrt_g','sparse_seq_all_cartrt_s',
                 'sparse_seq_all_cartrt_c','sparse_seq_all_cartrt_b','sparse_seq_all_cartrt_tm',
                 'sparse_seq_all_cartrt_od','sparse_seq_ct3_cartrt_g','sparse_seq_ct3_cartrt_c','sparse_seq_ct3_cartrt_s',
                 'sparse_seq_ct3_cartrt_b','sparse_seq_ct3_cartrt_tm','sparse_seq_ct3_cartrt_od',
                 'sparse_seq_all_odrt_g','sparse_seq_all_odrt_c','sparse_seq_all_odrt_b','sparse_seq_all_odrt_s',
                 'sparse_seq_all_odrt_tm','sparse_seq_all_odrt_od','sparse_seq_ct3_odrt_g',
                 'sparse_seq_ct3_odrt_c','sparse_seq_ct3_odrt_b','sparse_seq_ct3_odrt_tm','sparse_seq_ct3_odrt_s',
                 'sparse_seq_ct3_odrt_od']
    redund_feature_list=[]

    # 选择一个 level 1的非csr特征，获取 batch_size
    batch_size = tf.shape(features['sparse_610'])[0]

    is_train = (mode == "train")
    if task_yaml['kernel_initializer'] != '':
        kernel_initializer = tf.compat.v1.keras.initializers.get(task_yaml['kernel_initializer'])
    else:
        kernel_initializer = None

    sparse_feat_num = sum([len(sparse_feat) for sparse_feat in list(feature_conf.sparse_feat.values())])
    sparse_seq_num = len(feature_conf.sparse_seq_feat)
    dense_feat_num = len(feature_conf.dense_feat)
    dense_seq_feat_num = len(feature_conf.dense_seq_feat)

    logging.info("debug>>> feature_overview sparse_feat_num: {}, sparse_seq_num: {}, \
                dense_num: {}, dense_seq_num: {}, show batch_size: {}".format(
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
        feat_index = task_index + params.args.eval_index * task_yaml["fea_importance_worker_number"]   # + task_number * t_index
        if feat_index >= len(total_fea):
            mask_col = total_fea[0]
        else:
            mask_col = total_fea[feat_index]
        single_auc_feat = mask_col
        logging.info(
            "task_number:{} type:{},index:{},epoch: {},mask fea:{}, feat_index:{}".format(task_number,
                                                                                          tf_config.task_type,
                                                                                          task_index,
                                                                                          epoch, single_auc_feat,
                                                                                          feat_index))
        features[single_auc_feat] = tf.random.shuffle(features[single_auc_feat])
        # for auc shuffle - end

    emb_variables = {}
    #创建embdding_table
    for embedding_size in task_yaml['afm_emb_size']:
        emb_variable = ts.srm_variable.get_variable(
            name="emb_variable_" + str(embedding_size),
            value_dim=embedding_size,
            initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
            freq_filter_threshold=3,
            ts_expire_threshold=3600 * 24 * 180,  # 单位秒，删除超过 180 天没有出现的特征
            ts_now=params.train_ts,  # unix 时间戳，单位秒，默认当前时间
            is_train=is_train,
            key_dtype=tf.int64)
        emb_variables[embedding_size] = emb_variable

    #新增64维度embdding_table
    #0初始化
    embedding_size = 64
    emb_variable = ts.srm_variable.get_variable(
            name="emb_variable_dense_seq_lm64_emb",
            value_dim=embedding_size,
            initializer=tf.constant_initializer(0.0),
            freq_filter_threshold=3,
            ts_expire_threshold=3600 * 24 * 180,  # 单位秒，删除超过 180 天没有出现的特征
            ts_now=params.train_ts,  # unix 时间戳，单位秒，默认当前时间
            is_train=is_train,
            key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable


    emb_variables_cos24=ts.srm_variable.get_variable(
            name="emb_variable_sim_dim24_emb",
            value_dim=24,
            initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
            freq_filter_threshold=3,
            ts_expire_threshold=3600 * 24 * 180,  # 单位秒，删除超过 180 天没有出现的特征
            ts_now=params.train_ts,  # unix 时间戳，单位秒，默认当前时间
            is_train=is_train,
            key_dtype=tf.int64)

    #新增1维度embdding_table 
    #随机初始化
    embedding_size = 1
    emb_variable = ts.srm_variable.get_variable(
            name="emb_variable_sim_dim{}_emb".format(embedding_size),
            value_dim=embedding_size,
            initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
            freq_filter_threshold=3,
            ts_expire_threshold=3600 * 24 * 180,  # 单位秒，删除超过 180 天没有出现的特征
            ts_now=params.train_ts,  # unix 时间戳，单位秒，默认当前时间
            is_train=is_train,
            key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable
    features,attn_feas=remove_attn_feas(features,attn_feature_list,redund_feature_list,mode)

    logging.info("debug>>> ------ build sparse feature -------")
    sparse_fc_inputs = get_sparse_embedded(features,emb_variables,params, mode,attn_feature_list)
    logging.info("debug>>>sparse_fc_inputs shape {}".format(sparse_fc_inputs))

    logging.info("debug>>> ------ build sparse seq feature -------")
    sparse_seq_fc_input,lm_fc_inputs = get_sparse_seq_embedded(features, emb_variables, emb_variables_cos24,params, mode,attn_feature_list,'padding_mean')
    logging.info("debug>>>sparse_seq_fc_input shape {}".format(sparse_seq_fc_input))

    logging.info("debug>>> ------ build attn feature -------")
    
    attn_seq_emb_variable_24 = emb_variables[24]
    attn_tgt_emb_variable_24 = attn_seq_emb_variable_24
    attn_seq_emb_variable_8 = ts.srm_variable.get_variable(
            name="emb_variable_seqattn8",
            value_dim=6,
            initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
            freq_filter_threshold=3,
            ts_expire_threshold=3600 * 24 * 180,  # 单位秒，删除超过 180 天没有出现的特征
            ts_now=params.train_ts,  # unix 时间戳，单位秒，默认当前时间
            is_train=is_train, 
            key_dtype=tf.int64)
    attn_tgt_emb_variable_8 = attn_seq_emb_variable_8
    
    attn_w_emb_variable_8 = ts.srm_variable.get_variable(
            name="emb_variable_attnw8",
            value_dim=8,
            initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
            freq_filter_threshold=3,
            ts_expire_threshold=3600 * 24 * 180,  # 单位秒，删除超过 180 天没有出现的特征
            ts_now=params.train_ts,  # unix 时间戳，单位秒，默认当前时间
            is_train=is_train, 
            key_dtype=tf.int64)
    
    rtclk_goods=extract_fea(attn_feas,'sparse_seq_all_clkrt_g',mode)
    rtclk_spu=extract_fea(attn_feas,'sparse_seq_all_clkrt_s',mode)
    rtclk_ct3=extract_fea(attn_feas,'sparse_seq_all_clkrt_c',mode)
    rtclk_brand=extract_fea(attn_feas,'sparse_seq_all_clkrt_b',mode)
    rtclk_tm=extract_fea(attn_feas,'sparse_seq_all_clkrt_tm',mode)
    rtclk_od=extract_fea(attn_feas,'sparse_seq_all_clkrt_od',mode)

    rtcart_goods=extract_fea(attn_feas,'sparse_seq_all_cartrt_g',mode)
    rtcart_spu=extract_fea(attn_feas,'sparse_seq_all_cartrt_s',mode)
    rtcart_ct3=extract_fea(attn_feas,'sparse_seq_all_cartrt_c',mode)
    rtcart_brand=extract_fea(attn_feas,'sparse_seq_all_cartrt_b',mode)
    rtcart_tm=extract_fea(attn_feas,'sparse_seq_all_cartrt_tm',mode)
    rtcart_od=extract_fea(attn_feas,'sparse_seq_all_cartrt_od',mode)

    rtod_goods=extract_fea(attn_feas,'sparse_seq_all_odrt_g',mode)
    rtod_spu=extract_fea(attn_feas,'sparse_seq_all_odrt_s',mode)
    rtod_ct3=extract_fea(attn_feas,'sparse_seq_all_odrt_c',mode)
    rtod_brand=extract_fea(attn_feas,'sparse_seq_all_odrt_b',mode)
    rtod_tm=extract_fea(attn_feas,'sparse_seq_all_odrt_tm',mode)
    rtod_od=extract_fea(attn_feas,'sparse_seq_all_odrt_od',mode)

    rtcol_goods=extract_fea(attn_feas,'sparse_seq_all_colrt_g',mode)
    rtcol_spu=extract_fea(attn_feas,'sparse_seq_all_colrt_s',mode)
    rtcol_ct3=extract_fea(attn_feas,'sparse_seq_all_colrt_c',mode)
    rtcol_brand=extract_fea(attn_feas,'sparse_seq_all_colrt_b',mode)
    rtcol_tm=extract_fea(attn_feas,'sparse_seq_all_colrt_tm',mode)
    rtcol_od=extract_fea(attn_feas,'sparse_seq_all_colrt_od',mode)
 
 
    ct3clk_goods=extract_fea(attn_feas,'sparse_seq_ct3_clkrt_g',mode)
    ct3clk_spu=extract_fea(attn_feas,'sparse_seq_ct3_clkrt_s',mode)
    ct3clk_ct3=extract_fea(attn_feas,'sparse_seq_ct3_clkrt_c',mode)
    ct3clk_brand=extract_fea(attn_feas,'sparse_seq_ct3_clkrt_b',mode)
    ct3clk_tm=extract_fea(attn_feas,'sparse_seq_ct3_clkrt_tm',mode)
    ct3clk_od=extract_fea(attn_feas,'sparse_seq_ct3_clkrt_od',mode)

    ct3cart_goods=extract_fea(attn_feas,'sparse_seq_ct3_cartrt_g',mode)
    ct3cart_spu=extract_fea(attn_feas,'sparse_seq_ct3_cartrt_s',mode)
    ct3cart_ct3=extract_fea(attn_feas,'sparse_seq_ct3_cartrt_c',mode)
    ct3cart_brand=extract_fea(attn_feas,'sparse_seq_ct3_cartrt_b',mode)
    ct3cart_tm=extract_fea(attn_feas,'sparse_seq_ct3_cartrt_tm',mode)
    ct3cart_od=extract_fea(attn_feas,'sparse_seq_ct3_cartrt_od',mode)

    ct3od_goods=extract_fea(attn_feas,'sparse_seq_ct3_odrt_g',mode)
    ct3od_spu=extract_fea(attn_feas,'sparse_seq_ct3_odrt_s',mode)
    ct3od_ct3=extract_fea(attn_feas,'sparse_seq_ct3_odrt_c',mode)
    ct3od_brand=extract_fea(attn_feas,'sparse_seq_ct3_odrt_b',mode)
    ct3od_tm=extract_fea(attn_feas,'sparse_seq_ct3_odrt_tm',mode)
    ct3od_od=extract_fea(attn_feas,'sparse_seq_ct3_odrt_od',mode)

    ct3col_goods=extract_fea(attn_feas,'sparse_seq_ct3_colrt_g',mode)
    ct3col_spu=extract_fea(attn_feas,'sparse_seq_ct3_colrt_s',mode)
    ct3col_ct3=extract_fea(attn_feas,'sparse_seq_ct3_colrt_c',mode)
    ct3col_brand=extract_fea(attn_feas,'sparse_seq_ct3_colrt_b',mode)
    ct3col_tm=extract_fea(attn_feas,'sparse_seq_ct3_colrt_tm',mode)
    ct3col_od=extract_fea(attn_feas,'sparse_seq_ct3_colrt_od',mode)
		
		

        
    tagt_goods0,tagt_spu0,tagt_ct30,tagt_brand0=features['sparse_601'],features['sparse_602'],features['sparse_609'],features['sparse_611']
    query_seg_lst0=extract_fea(features,'sparse_seq_query_seg_lst',mode)
    
    #新版本
    tagt_goods_emb=sparse_embedding_lookup(attn_tgt_emb_variable_24,tagt_goods0,"att_emb_lookup_tagt_goods",features['dense_ts'][0],batch_size,mode,False)
    tagt_spu_emb=sparse_embedding_lookup(attn_tgt_emb_variable_24,tagt_spu0,"att_emb_lookup_tagt_spu",features['dense_ts'][0],batch_size, mode, False)
    tagt_ct3_emb=sparse_embedding_lookup(attn_tgt_emb_variable_8,tagt_ct30,"att_emb_lookup_tagt_ct3",features['dense_ts'][0],batch_size, mode, False)
    tagt_brand_emb=sparse_embedding_lookup(attn_tgt_emb_variable_8,tagt_brand0,"att_emb_lookup_tagt_brand",features['dense_ts'][0], batch_size, mode, False)
    #processed_query_emb=attn_emb_lookup(processed_query0,attn_tgt_emb_variable_24, batch_size, mode, 1)
    #query_prod_emb=attn_seq_emb_lookup(query_prod0,attn_tgt_emb_variable_24, batch_size,
    #  mode,task_yaml['sparse_seq_len'], 1,True)
    # query_seg_lst_emb=attn_seq_emb_lookup(query_seg_lst0,attn_tgt_emb_variable_24, batch_size,
    #   mode,task_yaml['sparse_seq_len'], 1,24,features['dense_ts'][0],task_yaml['sample_type'],True)
    # 更新为embedding_lookup版本的代码
    query_seg_lst_emb = sparse_seq_embedding_lookup(
                            params=attn_tgt_emb_variable_24,
                            ids = query_seg_lst0,
                            name = "query_seg_lst_emb",
                            ts = features['dense_ts'][0],
                            batch_size = batch_size,
                            mode = mode,
                            seq_len = task_yaml['sparse_seq_len'],
                            is_level0 = 1,
                            emb_dim = 24,
                            reduce_combiner = 'padding_mean',
                            sample_type = task_yaml['sample_type'],
                            is_reduce = True)
    logging.info("debug>>>query_seg_lst_emb shape {}".format(query_seg_lst_emb))
    query_emb=tf.compat.v1.layers.dense(inputs=query_seg_lst_emb,
                                           units=60,
                                           activation=None,
                                           use_bias=True,
                                           name="query_fuse_mlp1") 
    logging.info("debug>>>tagt_brand_emb shape {}".format(tagt_brand_emb))
    logging.info("debug>>>query_emb shape {}".format(query_emb))
    tagt_goodsid=tf.tile( tf.reshape(tagt_goods0,[-1,1]),[1, task_yaml['sparse_seq_len']])
    tagt_spuid=tf.tile( tf.reshape(tagt_spu0,[-1,1]) ,[1, task_yaml['sparse_seq_len']])

    tagt_goods=tf.tile( tagt_goods_emb ,[1, task_yaml['sparse_seq_len'],1])
    tagt_spu=tf.tile( tagt_spu_emb ,[1, task_yaml['sparse_seq_len'],1])
    tagt_ct3=tf.tile( tagt_ct3_emb,  [1, task_yaml['sparse_seq_len'],1])
    tagt_brand=tf.tile( tagt_brand_emb,  [1,task_yaml['sparse_seq_len'],1])
    query_emb2=tf.tile( query_emb,[1, task_yaml['sparse_seq_len'],1])
    rtclk_att_out=cal_seq_att(rtclk_goods,rtclk_spu,rtclk_ct3,rtclk_brand,rtclk_tm,rtclk_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='rtclk_att')
    rtcart_att_out=cal_seq_att(rtcart_goods,rtcart_spu,rtcart_ct3,rtcart_brand,rtcart_tm,rtcart_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='rtcart_att')

    rtod_att_out=cal_seq_att(rtod_goods,rtod_spu,rtod_ct3,rtod_brand,rtod_tm,rtod_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='rtod_att')
    rtcol_att_out=cal_seq_att(rtcol_goods,rtcol_spu,rtcol_ct3,rtcol_brand,rtcol_tm,rtcol_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='rtcol_att')
    
    ct3clk_att_out=cal_seq_att(ct3clk_goods,ct3clk_spu,ct3clk_ct3,ct3clk_brand,ct3clk_tm,ct3clk_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='ct3clk_att')
    ct3cart_att_out=cal_seq_att(ct3cart_goods,ct3cart_spu,ct3cart_ct3,ct3cart_brand,ct3cart_tm,ct3cart_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='ct3cart_att')

    ct3od_att_out=cal_seq_att(ct3od_goods,ct3od_spu,ct3od_ct3,ct3od_brand,ct3od_tm,ct3od_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='ct3od_att')
    ct3col_att_out=cal_seq_att(ct3col_goods,ct3col_spu,ct3col_ct3,ct3col_brand,ct3col_tm,ct3col_od,tagt_goodsid,tagt_spuid,tagt_goods,tagt_spu,tagt_ct3,
                tagt_brand,query_emb2,attn_seq_emb_variable_24,
                attn_seq_emb_variable_8,attn_w_emb_variable_8,
                batch_size, mode,features,task_yaml,scope='ct3col_att')
    tagt_goods_emb=tf.squeeze(tagt_goods_emb,1)
    tagt_spu_emb=tf.squeeze(tagt_spu_emb,1)
    tagt_ct3_emb=tf.squeeze(tagt_ct3_emb,1)
    tagt_brand_emb=tf.squeeze(tagt_brand_emb,1)
    query_seg_lst_emb=tf.squeeze(query_seg_lst_emb,1)
    query_emb=tf.squeeze(query_emb,1)
    cross_query_emb=query_emb*tf.concat([tagt_goods_emb,tagt_spu_emb,tagt_ct3_emb,tagt_brand_emb],axis=-1)

    din_emb_list = [cross_query_emb,rtclk_att_out,rtcart_att_out,rtod_att_out,
        rtcol_att_out ,ct3clk_att_out,ct3cart_att_out, ct3od_att_out,ct3col_att_out]
    logging.info("debug>>> din_emb_list: {}".format(din_emb_list))
    din_emb_list_2 = [tf.expand_dims(tensor, axis=1) for tensor in din_emb_list]
    logging.info("debug>>> din_emb_list: {}".format(din_emb_list_2))
    din_inputs=tf.concat(din_emb_list_2, axis=1)
    logging.info("debug>>> ------ build dense feature -------")
  #  dense_fc_inputs = get_dense_feature_input(features, params)
    logging.info("debug>>> ------ build dense seq feature -------")
   # dense_seq_fc_inputs = get_dense_seq_feature_input(features, params)


    logging.info("debug>>> ------ build labels -------")
    if task_yaml['label_version'] == 'unified':
        has_label = True if 'is_click' in features else False
    else:
        has_label = True if 'is_clk' in features else False

    tower2label = {}
    valid_towers = task_yaml["valid_towers"]

    logging.info("debug>>> is_training: {}, has_label: {}".format(is_train, has_label))
    if has_label:
        valid_towers, tower_ins_idx, tower2label = label_handler(valid_towers, features,
                                                                 params.tower2label_name)

    logging.info("debug>>> ------ build senet -------")
    inputs = sparse_fc_inputs + [sparse_seq_fc_input,lm_fc_inputs,din_inputs]
        
    
    cross_feats=build_senet_v2(inputs,
                                is_train,batch_size,
                                squeeze_ratio=task_yaml['senet_sqz_ratio'],
                                senet_op='mean',
                                kernel_initializer=kernel_initializer,
                                scope='senet_sparse')
    cross_inputs =build_cross_net_m(cross_feats, is_train, num_layer=task_yaml['dcn_layer_num'])

    fc_inputs= cross_inputs
    logging.info("debug>>> fc_inputs: {}".format(fc_inputs))

    tower2y_deep = {}

    main_tower_expert_out_dict = {}
    logging.info("debug>>> ------ build mmoe -------")
    dbmtl_input={}
    for tower in valid_towers:
        expert_in = fc_inputs
        expert_out = experts_layer_with_mmoe(expert_in, is_train,
                                             task_yaml["expert_layers"],
                                             task_yaml["expert_dim"],
                                             task_yaml['l2_reg'],
                                             scope=tower + '_expert',
                                             use_bn=task_yaml['use_bn'],
                                             kernel_initializer=kernel_initializer)

        logging.info("debug>>> ------ build ctr cvr cart out -------")
        head_layers = task_yaml[tower + "_head_layers"]
        if tower=='car':                                                                                     
            expert_out=tf.concat([expert_out,dbmtl_input['ctr']],axis=-1)                                     
        elif tower=='cvr':                                                                                 
            expert_out=tf.concat([expert_out,dbmtl_input['ctr'],dbmtl_input['car']],axis=-1)  
        main_tower_expert_out_dict[tower] = expert_out
        tower_head = build_fc_nets(expert_out,
                                            head_layers,
                                            l2_reg=task_yaml['l2_reg'],
                                            is_training=is_train,
                                            activates=[tf.nn.relu] * len(head_layers),
                                            scope=tower + '_head',
                                            use_bn=task_yaml['use_bn'],
                                            kernel_initializer=kernel_initializer)
        dbmtl_input[tower]=tf.stop_gradient(tower_head)
        tower2y_deep[tower] = build_fc_nets(tower_head,
                                            [1],
                                            l2_reg=task_yaml['l2_reg'],
                                            is_training=is_train,
                                            activates= [None],
                                            scope=tower + '_output',
                                            use_bn=False,
                                            kernel_initializer=kernel_initializer)
        

    logging.info("debug>>> ------ build ctr out -------")
    tower2pred = {}
    tower2logit = {}
    tower2sample_pred = {}
    tower2sample_logit = {}
    sample_rate = task_yaml["pred_sample_rate"] if 'pred_sample_rate' in task_yaml else task_yaml["sample_rate"]
    for tower in valid_towers:
        y = tf.add_n([x for x in [tower2y_deep[tower]] if x is not None])

        logit = tf.reshape(y, shape=[-1], name="logit")
        tower2logit[tower] = logit
        tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
        # 修正ctr的采样
        if tower == Constants.ALL_TOWERS[0] or 'ctr' in tower:
            sample_logit = get_sample_logits_v2(logit, sample_rate)
        else:
            sample_logit = logit
        tower2sample_logit[tower] = sample_logit
        tower2sample_pred[tower] = tf.nn.sigmoid(sample_logit, name="sample_pred_" + tower)
        tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])

    logging.info("debug>>> ------ build predictions -------")
    outputs = {}
    for tower in Constants.ALL_TOWERS:
        p = tower2pred[tower] if tower in valid_towers else tf.ones_like(features[goods_id_sparse_id], dtype=tf.float32)
        outputs.update({'p_' + tower: tf.reshape(p, shape=[-1, 1])})
        if tower == 'ctr':
            outputs.update({'p_ctr_calib': tf.reshape(p, shape=[-1, 1])})
        outputs.update({'sample_p_' + tower: tf.reshape(tower2sample_pred[tower], shape=[-1, 1])})

    tower2sample_pred_esmm = {}
    for tower in valid_towers:
        if "ctr" in tower:
            tower2sample_pred_esmm[tower] = tower2sample_pred[tower]
            logging.info(f"{tower} task may be not use esmm")
        else:
            sample_pred = 1.0
            task_name_index = valid_towers.index(tower)
            preceding_towers = valid_towers[:task_name_index + 1]
            for t in preceding_towers:
                if t!= tower:
                    sample_pred = tf.multiply(sample_pred, tf.stop_gradient(tower2sample_pred[t]))
                else:
                    sample_pred = tf.multiply(sample_pred, tower2sample_pred[t])
            tower2sample_pred_esmm[tower] = sample_pred
            logging.info(f"{tower} task use esmm")

    if mode == 'predict' or mode == 'serving':
        logging.info("debug>>> ---- build tf-serving predict ----")
        if 'logid' in features:
            outputs.update({
                'logid': tf.reshape(features["logid"], shape=[-1, 1])
            })
        outputs['price'] = tf.reshape(features["dense_637"], shape=[-1, 1])
        if has_label:
            logging.info("debug>>> ------ build offline label -------")
            for tower in Constants.ALL_TOWERS:
                label = tower2label[tower] if tower in tower2label else tf.ones_like(features[goods_id_sparse_id],
                                                                                     dtype=tf.float32)
                outputs.update({'labels_' + tower: tf.reshape(label, shape=[-1, 1])})
        return outputs

    logging.info("debug>>> ------ build metric -------")
    tower2loss = {}
    tower2auc = {}
    for tower in valid_towers:
        tower2loss[tower] = tf.reduce_mean(
            tf.compat.v1.losses.log_loss(labels=tower2label[tower], predictions=tower2sample_pred_esmm[tower]),
            name="loss_" + tower
        )
        tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower],
                                                    predictions=tower2sample_pred_esmm[tower], name="auc_" + tower)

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
        sample_pred_avg = tf.reduce_mean(tower2sample_pred[tower], name="sample_pred_avg_" + tower)
        tower2label_avg['label_avg_' + tower] = label_avg
        tower2pred_avg['pred_avg_' + tower] = pred_avg
        sample_tower2pred_avg['sample_pred_avg_' + tower] = sample_pred_avg
        tf.compat.v1.summary.scalar('label/label_avg_' + tower, label_avg)
        tf.compat.v1.summary.scalar('pred/pred_avg_' + tower, pred_avg)
        tf.compat.v1.summary.scalar('pred/sample_pred_avg_' + tower, sample_pred_avg)

        esmm_pred_avg = tf.reduce_mean(tower2sample_pred_esmm[tower], name="pct" + tower)
        tf.compat.v1.summary.scalar('pred/pred_avg_pct' + tower, esmm_pred_avg)
        model_pred_avg = esmm_pred_avg
        esmm_tower2pred_avg['pct' + tower] = esmm_pred_avg

        pred_bias_avg = tf.add(tf.reduce_mean(model_pred_avg), tf.negative(tf.reduce_mean(label_avg)),
                               name="pred_bias_avg_" + tower)
        tower2bias_avg['pred_bias_avg_' + tower] = pred_bias_avg
        tf.compat.v1.summary.scalar('pred/pred_bias_avg_' + tower, pred_bias_avg)
        tf.compat.v1.summary.scalar('auc/auc_' + tower, tower2auc[tower][1])
        tf.compat.v1.summary.scalar('loss/loss_' + tower, tower2loss[tower])

    tower_losses = []
    tower_grad_loss = tf.constant(0.0)
    for tower in valid_towers:
        loss_weight_name = weight_prefix + tower
        tower_weight = task_yaml.get(loss_weight_name, 1.0)
        weight_loss = tf.identity(tower_weight * tower2loss[tower], name="weight_loss_" + tower)
        tower_losses.append(weight_loss)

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
        for tower in valid_towers:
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
                                                      output_dir=os.path.join(
                                                          "hdfs://biphotdata/models/timeline/",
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
                output_dir=task_yaml.get('tfboard_dir').format(task=args.task_name,
                                                               dthm=params.save_dthm),
                scaffold=tf.compat.v1.train.Scaffold(summary_op=tf.compat.v1.summary.merge_all())
            )
            hooks.append(summary_hook)
        return {
            "loss": total_loss,
            "update_op": train_op,
            "hooks": hooks
        }
