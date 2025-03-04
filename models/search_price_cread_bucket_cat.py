#!/usr/bin/env python
# coding=utf-8

import os
import tensorflow as tf
import tensorps_tf as ts
from absl import logging
from datetime import timedelta, datetime
from frameworks.inputs import get_sparse_embedded, get_sparse_seq_embedded_v3, get_dense_feature_input, \
    get_dense_seq_feature_input, label_handler, get_dense_feature, get_sparse_seq_embedded_cyf
from layers.dcn import build_cross_net_v2
from layers.layer_utils import fully_connected_with_bn_ahead, experts_layer_with_dice, build_fc_nets
from layers.senet import build_senet
from utils.constants import Constants
from utils.model_utils import get_optimizer, get_sample_logits_v2, RestoreVariableHookFromVariable_v2, \
    SaveVariableHook_v2
from tensorps_tf.python.training import distributed_utils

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


def model_fn(features, mode, params):
    if params.args.task_steps == "upsert":
        upsert_op = upsert_fn(features)
        logging.info("debug>>> ------ upsert lm embeddings -------")
        return {"upsert_op": upsert_op}

    datetime_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    logging.info("features : {}".format(features))
    task_yaml = params.task_yaml
    feature_conf = params.feature_conf
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]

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
                dense_num: {}, dense_seq_num: {}".format(
        sparse_feat_num, sparse_seq_num, dense_feat_num, dense_seq_feat_num)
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
        feat_index = task_index + params.args.eval_index * 200  # + task_number * t_index
        if feat_index >= len(total_fea):
            mask_col = total_fea[0]
        else:
            mask_col = total_fea[feat_index]
        single_auc_feat = mask_col
        logging.info(
            "task_number:{} type:{},index:{},epoch: {},mask fea:{}, feat_index:{}".format(task_number,tf_config.task_type,task_index,epoch, single_auc_feat,feat_index))
        features[single_auc_feat] = tf.random.shuffle(features[single_auc_feat])
        # for auc shuffle - end

    emb_variables = {}
    # 创建embdding_table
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

    # 新增64维度embdding_table
    # 0初始化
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

    # 新增1维度embdding_table
    # 随机初始化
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

    logging.info("debug>>> ------ build sparse feature -------")
    sparse_fc_inputs, sparse_max_emb_size_map, sparse_min_emb_size_map, dcn_feat_map = get_sparse_embedded(features,emb_variables,params, mode)
    logging.info("debug>>>sparse_fc_inputs shape {}".format(sparse_fc_inputs))
    logging.info("debug>>> ------ build sparse seq feature -------")
    # 哪些特征不想进行lookup 加在这里
    sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map = get_sparse_seq_embedded_cyf(features, emb_variables, params,mode, [])
    logging.info("debug>>>sparse_seq_fc_input shape {}".format(sparse_seq_fc_input))
    logging.info("really use sparse_24 is {}".format(sparse_max_emb_size_map.keys()))
    logging.info("really use sparse_12 is {}".format(sparse_min_emb_size_map.keys()))
    logging.info("really use sparse_seq is {}".format(sparse_seq_map.keys()))

    ############################################################################
    logging.info("Debug >>>>>>>>>>>> the feature map is ")
    logging.info("Debug >>>>>>>>>>>> sparse_max_emb_size_map begin")
    num = 0
    for feat_name, feat_split in sparse_max_emb_size_map.items():
        num += 1
        if num > len(sparse_max_emb_size_map) * 0.9:
            logging.info("{} : {}".format(feat_name, feat_split))
    logging.info("Debug >>>>>>>>>>>> sparse_max_emb_size_map end")
    logging.info("Debug >>>>>>>>>>>> sparse_min_emb_size_map begin")
    num = 0
    for feat_name, feat_split in sparse_min_emb_size_map.items():
        num += 1
        if num > len(sparse_min_emb_size_map) * 0.9:
            logging.info("{} : {}".format(feat_name, feat_split))
    logging.info("Debug >>>>>>>>>>>> sparse_min_emb_size_map end")
    logging.info("Debug >>>>>>>>>>>> sparse_seq_map begin")
    num = 0
    for feat_name, feat_split in sparse_seq_map.items():
        num += 1
        if num > len(sparse_seq_map) * 0.9:
            logging.info("{} : {}".format(feat_name, feat_split))
    logging.info("Debug >>>>>>>>>>>> sparse_seq_map end")
    ############################################################################

    # 将所有map结构存进一个dict 将这个字典送进save和warmup的hook
    logging.info("debug>>> ------ build labels -------")
    if task_yaml['label_version'] == 'unified':
        has_label = True if 'ratio' in features else False
    else:
        logging.info("task_yaml['label_version'] error")
    tower2label = {}
    valid_towers = task_yaml["valid_towers"]
    logging.info("debug>>> is_training: {}, has_label: {}".format(is_train, has_label))
    if has_label:
        # valid_towers, tower_ins_idx, tower2label = label_handler(valid_towers, features,params.tower2label_name)
        # 做归一化
        raw_label = tf.reshape(features['ratio'], shape=[-1], name="labels_ratio")
        clipped_ratio = tf.clip_by_value(raw_label, 0.1, 3, name="clip_labels_ratio")
        tower2label['ratio'] = clipped_ratio

    logging.info("debug>>> ------ build senet -------")
    senet_sparse_fc_inputs = []
    dcn_senet_sparse_fc_inputs = []
    dense_feature_fc_input = get_dense_feature(features, params, ['qp_10050_element_cate3_max'])
    if dense_feature_fc_input == 'no_dense_feature':
        inputs = sparse_fc_inputs + [sparse_seq_fc_input]
    else:
        logging.info("model_fn in dense_feature_fc_input is {}".format(dense_feature_fc_input))
        expanded_tensor = tf.expand_dims(dense_feature_fc_input, axis=1)
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [expanded_tensor]

    for idx, sparse_fc_input in enumerate(inputs):
        senet_emb = build_senet(sparse_fc_input, is_train, squeeze_ratio=task_yaml['senet_sqz_ratio'], senet_op='mean',kernel_initializer=kernel_initializer, scope='senet_sparse_' + str(idx))
        # 逻辑：如果是24维sparse特征，也和sparse_seq一样，根据配置筛选进入dcn的特征
        if idx == 0:
            logging.info("{} idx==0 debug >>>> senet_emb is {}".format(datetime_now, senet_emb))
            logging.info(
                "{} before: the dcn_emb is {}, the len is {}".format(datetime_now, dcn_feat_map, len(dcn_feat_map)))
            dcn_emb = tf.gather(senet_emb, list(dcn_feat_map.values()), axis=1)
            logging.info("{} after: the dcn_emb is {}".format(datetime_now, dcn_emb))
        if idx == 1:
            # Tensor("sparse_dim12_fc_inputs:0", shape=(None, 201, 12), dtype=float32)
            logging.info("idx=1 tensor is {}".format(sparse_fc_input))
        # 逻辑：旧的seq特征，或者是白名单的seq特征，就把它append到list里面，进入dcn
        if idx == 2:
            logging.info("{} idx==2 debug >>>> senet_emb is {}".format(datetime_now, senet_emb))
            logging.info("{} before: the dcn_seq_emb is {}, the len is {}".format(datetime_now, dcn_seq_feat_map,
                                                                                  len(dcn_seq_feat_map)))
            dcn_seq_emb = tf.gather(senet_emb, list(dcn_seq_feat_map.values()), axis=1)
            logging.info("{} after: the dcn_seq_emb is {}".format(datetime_now, dcn_seq_emb))
        if idx == 3:
            logging.info("{} idx==3 debug >>>> senet_emb is {}".format(datetime_now, senet_emb))

        senet_sparse_fc_inputs.append(senet_emb)
        dcn_senet_sparse_fc_inputs.append(senet_emb)

    dcn_senet_sparse_fc_inputs[0] = dcn_emb
    dcn_senet_sparse_fc_inputs[2] = dcn_seq_emb
    logging.info("{} dcn_senet_sparse_fc_inputs is {}".format(datetime_now, dcn_senet_sparse_fc_inputs))
    logging.info("debug>>> ------ build first fc -------")
    deep_feats = [tf.compat.v1.layers.flatten(sparse_fc_input) for sparse_fc_input in senet_sparse_fc_inputs]
    logging.info("idx=1 tensor is {}".format(deep_feats))
    dcn_feats = [tf.compat.v1.layers.flatten(sparse_fc_input) for sparse_fc_input in dcn_senet_sparse_fc_inputs]
    logging.info("idx=1 tensor is {}".format(dcn_feats))
    fc_inputs = tf.concat([x for x in deep_feats if x is not None], axis=1)
    for idx, units in enumerate(task_yaml['hidden_units']):
        fc_inputs = fully_connected_with_bn_ahead(inputs=fc_inputs,
                                                  num_outputs=units,
                                                  l2_reg=task_yaml['l2_reg'],
                                                  scope="out_mlp_{}".format(idx),
                                                  activation_fn=tf.nn.relu,
                                                  train_phase=is_train,
                                                  use_bn=task_yaml['use_bn'],
                                                  kernel_initializer=kernel_initializer)
    logging.info("debug>>> ------ build dcn -------")
    if task_yaml['enable_dcn']:
        dcn_index_list = task_yaml['dcn_index'] if task_yaml['dcn_index'] else []
        cross_input = tf.concat([dcn_feats[idx] for idx in dcn_index_list], axis=1)
        cross_inputs = build_cross_net_v2(cross_input, is_train, num_layer=task_yaml['dcn_layer_num'])
    logging.info("debug>>> ------ build mmoe -------")

    tower = 'ratio'
    expert_out = experts_layer_with_dice(fc_inputs, is_train,task_yaml["expert_layers"],task_yaml["expert_dim"],task_yaml['l2_reg'],scope=tower + '_expert',use_bn=task_yaml['use_bn'],kernel_initializer=kernel_initializer)
    head_layers = task_yaml[tower + "_head_layers"]
    if task_yaml['enable_dcn']:
        expert_out = tf.concat([expert_out, cross_inputs], axis=1)
    # 定义buckets
    # 0303
    buckets = task_yaml['buckets']
    # sparse_processed_query = tf.reshape(features['qprice_10187_sparse_processed_query'], shape=[-1,1], name="fearute_sparse_processed_query")
    # query_type_flag = tf.reshape(features['qprice_10187_sparse_processed_query'], shape=[-1], name="fearute_sparse_processed_query")
    query_type_flag = tf.reshape(features['qp_10050_element_query_ppb_flag'], shape=[-1,1], name="fearute_query_type_flag") # in hive typeof(qp_10050_element_query_ppb_flag)=bigint
    query_cate1_flag = tf.reshape(features['qp_10050_cate1'], shape=[-1,1], name="fearute_query_cate1") # in hive typeof(qp_10050_cate1)=bigint
    query_cate2_flag = tf.reshape(features['qp_10050_cate2'], shape=[-1,1], name="fearute_query_cate2") # in hive typeof(qp_10050_cate2)=bigint
    query_cate3_flag = tf.reshape(features['qp_10050_element_cate3_max'], shape=[-1,1], name="fearute_query_cate3") # typeof(qp_10050_element_cate3_max)=float
    use_query_type_list = [int(x) for x in params.args.use_query_type.split('|')] if params.args.use_query_type else []
    use_query_type_list_cnt = len(use_query_type_list)
    final_bucket = 0
    if use_query_type_list_cnt >= 1:
        logging.info("debug>>> use_query_type_list_cnt is 1")
        if params.args.use_cate_level == 1:
            logging.info("debug>>> use_cate_level is 1")
            cat1_bucket_key = task_yaml['cat1_bucket_key']
            cat1_bucket_value = task_yaml['cat1_bucket_value']
            tf_1 = tf.equal(query_cate1_flag, cat1_bucket_key)  # (None, 2)
            tf_2 = tf.cast(tf_1, tf.float32)
            cat1_bucket_value_tf = tf.constant(cat1_bucket_value, dtype=tf.float32)  # shape=(2, 18)
            cat1_bucket = tf.linalg.matmul(tf_2, cat1_bucket_value_tf)  # shape=(None, 18)
            # 如果query_type_flag 这个特征，不在use_query_type_list中，就让cat1_bucket这个变量变成全0
            tf_3 = tf.cast(tf.equal(query_type_flag, use_query_type_list),tf.float32)  # (None, 1) or (None, 2)
            tf_3_is_zero = tf.reduce_all(tf.equal(tf_3, 0), axis=1)
            cat1_bucket_updated = tf.where(tf.expand_dims(tf_3_is_zero, axis=1), tf.zeros_like(cat1_bucket), cat1_bucket)
            final_bucket = tf.where(cat1_bucket_updated > 0, cat1_bucket_updated, buckets)
        elif params.args.use_cate_level == 2:
            logging.info("debug>>> use_cate_level is 2")
            cat2_bucket_key = task_yaml['cat2_bucket_key']
            cat2_bucket_value = task_yaml['cat2_bucket_value']
            tf_1 = tf.equal(query_cate2_flag, cat2_bucket_key)  # (None, 2)
            tf_2 = tf.cast(tf_1, tf.float32)
            cat2_bucket_value_tf = tf.constant(cat2_bucket_value, dtype=tf.float32)  # shape=(2, 18)
            cat2_bucket = tf.linalg.matmul(tf_2, cat2_bucket_value_tf)  # shape=(None, 18)
            # 如果query_type_flag 这个特征，不在use_query_type_list中，就让cat1_bucket这个变量变成全0
            tf_3 = tf.cast(tf.equal(query_type_flag, use_query_type_list), tf.float32)  # (None, 1) or (None, 2)
            tf_3_is_zero = tf.reduce_all(tf.equal(tf_3, 0), axis=1)
            cat2_bucket_updated = tf.where(tf.expand_dims(tf_3_is_zero, axis=1), tf.zeros_like(cat2_bucket),cat2_bucket)
            final_bucket = tf.where(cat2_bucket_updated > 0, cat2_bucket_updated, buckets)
        elif params.args.use_cate_level == 3:
            logging.info("debug>>> use_cate_level is 3")
            cat3_bucket_key = task_yaml['cat3_bucket_key']
            cat3_bucket_value = task_yaml['cat3_bucket_value']
            tf_1 = tf.equal(query_cate3_flag, cat3_bucket_key)  # (None, 2)
            tf_2 = tf.cast(tf_1, tf.float32)
            cat3_bucket_value_tf = tf.constant(cat3_bucket_value, dtype=tf.float32)  # shape=(2, 18)
            cat3_bucket = tf.linalg.matmul(tf_2, cat3_bucket_value_tf)  # shape=(None, 18)
            # 如果query_type_flag 这个特征，不在use_query_type_list中，就让cat1_bucket这个变量变成全0
            tf_3 = tf.cast(tf.equal(query_type_flag, use_query_type_list), tf.float32)  # (None, 1) or (None, 2)
            tf_3_is_zero = tf.reduce_all(tf.equal(tf_3, 0), axis=1)
            cat3_bucket_updated = tf.where(tf.expand_dims(tf_3_is_zero, axis=1), tf.zeros_like(cat3_bucket),cat3_bucket)
            final_bucket = tf.where(cat3_bucket_updated > 0, cat3_bucket_updated, buckets)
        else:
            logging.info("debug>>> use_cate_level is 0")
            final_bucket = buckets
    else:
        logging.info("debug>>> use_query_type_list_cnt is 0")
        final_bucket = buckets

    # 根据buckets, 构建多个towers，每个tower对应一个bucket，后缀是 0, 1，2，3。。。
    towers = [tower + '_' + str(i) for i in range(len(buckets))]
    logging.info("debug>>> towers is {}".format(towers))
    logging.info("debug>>> tower2label_ratio is {}".format(tower2label['ratio']))
    for i in range(len(buckets)):
        tower = towers[i]
        # bucket = final_bucket[i]
        # 大于bucket的为1，否则为0
        bucket = tf.gather(final_bucket, indices=i, axis=1)
        if has_label:
            tower2label[tower] = tf.cast(tf.greater(tower2label['ratio'], bucket), tf.float32)
    tower2y_deep = {}
    for tower in towers:
        tower_head = build_fc_nets(expert_out,
                                   head_layers,
                                   l2_reg=task_yaml['l2_reg'],
                                   is_training=is_train,
                                   activates=[tf.nn.relu] * len(head_layers),
                                   scope=tower + '_head',
                                   use_bn=task_yaml['use_bn'],
                                   kernel_initializer=kernel_initializer)
        tower2y_deep[tower] = build_fc_nets(tower_head,
                                            [1],
                                            l2_reg=task_yaml['l2_reg'],
                                            is_training=is_train,
                                            activates=[None],
                                            scope=tower + '_output',
                                            use_bn=False,
                                            kernel_initializer=kernel_initializer)

    tower2logit = {}
    tower2pred = {}
    for tower in towers:
        y = tf.add_n([x for x in [tower2y_deep[tower]] if x is not None])
        logit = tf.reshape(y, shape=[-1], name="logit")
        tower2logit[tower] = logit
        tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
        tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])
    # tower2pred['ratio'] 是 towers 中每个tower的pred的和buckets相邻差的加权平均
    # has bug
    # new_buckets = [0] + buckets
    # weights = [new_buckets[i] - new_buckets[i - 1] for i in range(1, len(new_buckets))]
    # tower2pred['ratio'] = tf.add_n([tower2pred[tower] * weight for tower, weight in zip(towers, weights)])

    zeros = tf.zeros((tf.shape(final_bucket)[0],1), dtype=final_bucket.dtype)
    # logging.info("debug>>>zeros shape {}".format(zeros))
    new_buckets = tf.concat([zeros, final_bucket], axis=1)
    # logging.info("debug>>>new_buckets shape {}".format(new_buckets))
    weights = new_buckets[:, 1:] - new_buckets[:, :-1]
    # logging.info("debug>>>tower2pred shape {}".format(tower2pred[towers[0]]))
    # logging.info("debug>>>weights shape {}".format(weights[:, 0]))
    tower2pred['ratio'] = tf.add_n([tower2pred[towers[i]] * weights[:, i] for i in range(0,len(towers))])

    outputs = {}

    tower = 'ratio'
    p = tower2pred[tower]
    outputs.update({'p_ratio': tf.reshape(p, shape=[-1, 1])})
    outputs['query_avg_price_30'] = tf.reshape(features["qprice_10187_dense_query_medium_price_14"], shape=[-1, 1])

    if mode == 'predict' or mode == 'serving':
        logging.info("debug>>> ---- build tf-serving predict ----")
        if 'logid' in features:
            outputs.update({
                'logid': tf.reshape(features["logid"], shape=[-1, 1])
            })
        outputs['query_avg_price_30'] = tf.reshape(features["qprice_10187_dense_query_medium_price_14"], shape=[-1, 1])
        outputs['qp_cate3_max'] = tf.reshape(features["qp_10050_element_cate3_max"], shape=[-1, 1])
        if has_label:
            logging.info("debug>>> ------ build offline label -------")
            tower = 'ratio'
            label = tower2label[tower]
            outputs.update({'labels_' + tower: tf.reshape(label, shape=[-1, 1])})

        p_price = tf.multiply(outputs['query_avg_price_30'], outputs['p_ratio'])
        outputs['p_price'] = p_price
        # for tower in towers:
        #     outputs['p_' + tower] = tf.reshape(tower2pred[tower], shape=[-1, 1])

        return outputs

    tower2loss = {}
    tower2loss['ratio_ce'] = 0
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

    logging.info("debug>>> ------ build predictions -------")

    logging.info("debug>>> ------ build metric -------")
    logging.info(f"debug>>> ------ use_loss: {params.args.use_loss} -------")

    tower2auc = {}
    for tower in towers:
        tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower],
                                                    predictions=tower2pred[tower], name="auc_" + tower)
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
            "loss_ratio_ce":tower2loss['ratio_ce'],
            "loss_ratio_ord":tower2loss['ratio_ord'],
            "loss_ratio_restore":tower2loss['ratio_restore'],
        }
        log_info.update(auc_metric)
        log_info.update(tower2label_avg)
        log_info.update(tower2pred_avg)
        log_info.update(sample_tower2pred_avg)
        log_info.update(esmm_tower2pred_avg)
        log_info.update(tower2bias_avg)

        all_fe_map = {}
        all_fe_map.update(sparse_max_emb_size_map)
        all_fe_map.update(sparse_min_emb_size_map)
        all_fe_map.update(sparse_seq_map)
        var_split_map = {
            "mlp_out_mlp_0/kernel": all_fe_map
        }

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
