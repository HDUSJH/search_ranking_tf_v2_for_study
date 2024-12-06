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


# 20241107 修改，加入预测值校准
def piecewise_function(x, boundaries, weights):
    """
    分段函数，根据边界和权重对输入张量 x 应用不同的权重。
    参数:
    x -- 输入张量。
    boundaries -- 区间的结束点列表，例如 [0.2, 0.4, 0.6, 0.8]。
    weights -- 对应区间的权重列表，例如 [0.2, 0.4, 0.6, 0.8, 1.0]。

    返回:
    应用了分段权重的张量。
    """
    result = x
    # 遍历边界和权重，构建分段函数
    for i in range(1, len(boundaries)):
        # 定义当前区间的条件
        condition = tf.logical_and(tf.greater_equal(x, boundaries[i - 1]), tf.less(x, boundaries[i]))
        # 计算当前区间的权重乘积，并与之前的结果合并
        result = tf.where(condition, x * weights[i - 1], result)

    # 添加最后一个区间的条件，即大于等于最后一个边界
    last_condition = tf.greater_equal(x, boundaries[-1])
    result = tf.where(last_condition, x * weights[-1], result)

    return result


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
        feat_index = task_index + params.args.eval_index * 50  # + task_number * t_index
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
    if params.args.feature_importance_dense:
        feature_conf_dense_feat = []
        logging.info("aa:{}".format(feature_conf.sparse_feat))
        logging.info("bb:{}".format(feature_conf.sparse_seq_feat))
        logging.info("cc:{}".format(feature_conf.dense_feat))
        logging.info("dd:{}".format(feature_conf.dense_seq_feat))
        logging.info("okkkkk")
        for i in list(feature_conf.dense_feat.values()):
            feature_conf_dense_feat += i
        total_fea = feature_conf_dense_feat + feature_conf.dense_seq_feat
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
        feat_index = task_index + params.args.eval_index * 50  # + task_number * t_index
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
    #[<tf.Tensor 'sparse_dim24_fc_inputs:0' shape=(None, 39, 24) dtype=float32>, <tf.Tensor 'sparse_dim12_fc_inputs:0' shape=(None, 201, 12) dtype=float32>]

    logging.info("debug>>> ------ build sparse seq feature -------")
    #哪些特征不想进行lookup 加在这里
    # sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map = get_sparse_seq_embedded_cyf(features,emb_variables, params,mode, [])
    sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map = get_sparse_seq_embedded_cyf(features,emb_variables, params,mode, [])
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
        raw_label= tf.reshape(features['ratio'], shape=[-1], name="labels_ratio")
        tower2label['ratio'] = tf.clip_by_value(raw_label, 0.1, 3, name="clip_labels_ratio")

    logging.info("debug>>> ------ build senet -------")
    senet_sparse_fc_inputs = []
    dcn_senet_sparse_fc_inputs = []

    # lm改动1 进senet
    # inputs = sparse_fc_inputs + [sparse_seq_fc_input]
    # inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [lm_fc_inputs]
    # inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [lm_fc_inputs] + [lm_seq_p2_fc_inputs] + [lm_seq_p3_fc_inputs]
    dense_feature_fc_input = get_dense_feature(features,params)
    if dense_feature_fc_input == 'no_dense_feature':
        inputs = sparse_fc_inputs + [sparse_seq_fc_input]
    else:
        #Tensor("dense_feature_concat_fc_inputs:0", shape=(None, 288), dtype=float32)
        logging.info("model_fn in dense_feature_fc_input is {}".format(dense_feature_fc_input))
        expanded_tensor = tf.expand_dims(dense_feature_fc_input, axis=1)
        inputs = sparse_fc_inputs + [sparse_seq_fc_input] + [expanded_tensor]

    for idx, sparse_fc_input in enumerate(inputs):
        # idx 0 ------> 24dim sparse特征
        # idx 1 ------> 12dim sparse特征
        # idx 2 ------> 24dim sparse seq特征
        # idx 3 ------> 64dim lm特征
        # idx 4 ------> 64dim lm seq part2特征
        # idx 5 ------> 64dim lm seq part3特征
        senet_emb = build_senet(sparse_fc_input,is_train,squeeze_ratio=task_yaml['senet_sqz_ratio'],senet_op='mean',kernel_initializer=kernel_initializer,scope='senet_sparse_' + str(idx))
        # 逻辑：如果是24维sparse特征，也和sparse_seq一样，根据配置筛选进入dcn的特征
        if idx == 0:
            logging.info("{} idx==0 debug >>>> senet_emb is {}".format(datetime_now, senet_emb))
            logging.info("{} before: the dcn_emb is {}, the len is {}".format(datetime_now, dcn_feat_map, len(dcn_feat_map)))
            dcn_emb = tf.gather(senet_emb, list(dcn_feat_map.values()), axis=1)
            logging.info("{} after: the dcn_emb is {}".format(datetime_now, dcn_emb))
        if idx == 1:
            # Tensor("sparse_dim12_fc_inputs:0", shape=(None, 201, 12), dtype=float32)
            logging.info("idx=1 tensor is {}".format(sparse_fc_input))
        # 逻辑：旧的seq特征，或者是白名单的seq特征，就把它append到list里面，进入dcn
        if idx == 2:
            logging.info("{} idx==2 debug >>>> senet_emb is {}".format(datetime_now, senet_emb))
            logging.info("{} before: the dcn_seq_emb is {}, the len is {}".format(datetime_now, dcn_seq_feat_map, len(dcn_seq_feat_map)))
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
    tower2y_deep = {}

    main_tower_expert_out_dict = {}

    logging.info("debug>>> ------ build dcn -------")
    if task_yaml['enable_dcn']:
        dcn_index_list = task_yaml['dcn_index'] if task_yaml['dcn_index'] else []
        cross_input = tf.concat([dcn_feats[idx] for idx in dcn_index_list], axis=1)
        cross_inputs = build_cross_net_v2(cross_input, is_train, num_layer=task_yaml['dcn_layer_num'])
    logging.info("debug>>> ------ build mmoe -------")
    dbmtl_input = {}
    for tower in valid_towers:
        expert_out = experts_layer_with_dice(fc_inputs, is_train,
                                             task_yaml["expert_layers"],
                                             task_yaml["expert_dim"],
                                             task_yaml['l2_reg'],
                                             scope=tower + '_expert',
                                             use_bn=task_yaml['use_bn'],
                                             kernel_initializer=kernel_initializer)

        logging.info("debug>>> ------ build ctr cvr cart out -------")
        head_layers = task_yaml[tower + "_head_layers"]
        if task_yaml['enable_dcn']:
            expert_out = tf.concat([expert_out, cross_inputs], axis=1)
            # logging.info('debug>>> final fc_inputs: %s' % expert_out)

        if tower == 'car':
            expert_out = tf.concat([expert_out, dbmtl_input['ctr']], axis=-1)
        elif tower == 'cvr':
            expert_out = tf.concat([expert_out, dbmtl_input['ctr'], dbmtl_input['car']], axis=-1)
        main_tower_expert_out_dict[tower] = expert_out
        tower_head = build_fc_nets(expert_out,
                                   head_layers,
                                   l2_reg=task_yaml['l2_reg'],
                                   is_training=is_train,
                                   activates=[tf.nn.relu] * len(head_layers),
                                   scope=tower + '_head',
                                   use_bn=task_yaml['use_bn'],
                                   kernel_initializer=kernel_initializer)
        dbmtl_input[tower] = tf.stop_gradient(tower_head)
        tower2y_deep[tower] = build_fc_nets(tower_head,
                                            [1],
                                            l2_reg=task_yaml['l2_reg'],
                                            is_training=is_train,
                                            activates=[None],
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
        # tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
        tower2pred[tower] = tf.reshape(y, shape=[-1], name="pred_" + tower)
        # 修正ctr的采样
        if tower == Constants.ALL_TOWERS[0] or 'ctr' in tower:
            sample_logit = get_sample_logits_v2(logit, sample_rate)
        else:
            sample_logit = logit
        tower2sample_logit[tower] = sample_logit
        # tower2sample_pred[tower] = tf.nn.sigmoid(sample_logit, name="sample_pred_" + tower)
        tower2sample_pred[tower] = tf.reshape(y, shape=[-1], name="sample_pred_" + tower)
        tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])

    logging.info("debug>>> ------ build predictions -------")
    outputs = {}
    for tower in Constants.ALL_TOWERS:
        # ALL_TOWERS = ['ratio']
        p = tower2pred[tower] if tower in valid_towers else tf.ones_like(features[goods_id_sparse_id], dtype=tf.float32)
        outputs.update({'p_' + tower: tf.reshape(p, shape=[-1, 1])})
        if tower == 'ctr':
            outputs.update({'p_ctr_calib': tf.reshape(p, shape=[-1, 1])})
        outputs['query_avg_price_30'] = tf.reshape(features["qprice_10187_dense_query_medium_price_14"], shape=[-1, 1])
        # outputs.update({'sample_p_' + tower: tf.reshape(tower2sample_pred[tower], shape=[-1, 1])})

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
                sample_pred = tf.multiply(sample_pred, tower2sample_pred[t])
            tower2sample_pred_esmm[tower] = sample_pred
            logging.info(f"{tower} task use esmm")

    if mode == 'predict' or mode == 'serving':
        logging.info("debug>>> ---- build tf-serving predict ----")
        if 'logid' in features:
            outputs.update({
                'logid': tf.reshape(features["logid"], shape=[-1, 1])
            })
        outputs['query_avg_price_30'] = tf.reshape(features["qprice_10187_dense_query_medium_price_14"], shape=[-1, 1])
        if has_label:
            logging.info("debug>>> ------ build offline label -------")
            for tower in Constants.ALL_TOWERS:
                label = tower2label[tower] if tower in tower2label else tf.ones_like(features[goods_id_sparse_id],dtype=tf.float32)
                outputs.update({'labels_' + tower: tf.reshape(label, shape=[-1, 1])})

        # 1107版本
        # boundaries_p_price = [0,50,60,70,80,90,100,110,120,130,140,150,160,170,180,190,200,
        #                       220,240,260,280,300,350,400,450,500,600,700,1000,99999999]
        # weights_p_price = [1.203222482,0.965006161,0.966845471,0.965876281,0.968988231
        #                     ,0.969213463,0.971566749,0.966014646,0.965884141,0.959951772
        #                     ,0.9644713,0.965902887,0.959805547,0.966352513,0.969562277
        #                     ,0.974566358,0.986560556,0.992098425,1.007845377,1.003301639
        #                     ,0.99934394,1.004444541,1.023088989,1.003537809,0.993068373
        #                     ,0.9871945,0.957487522,0.937632758,0.513339304]
        # 1108 版本
        boundaries_p_price = [0,10,20,30,40,50,
                                60,70,80,90,100,
                                110,120,130,140,150,
                                160,170,180,190,200,
                                220,240,260,280,300,
                                350,400,450,500,600,
                                700,1000,99999999]
        weights_p_price = [12.82079394,3.629141068,1.445767413,1.071204189,0.980030285
                                     ,0.965006161,0.966845471,0.965876281,0.968988231
                            ,0.969213463,0.971566749,0.966014646,0.965884141,0.959951772
                            ,0.9644713,0.965902887,0.959805547,0.966352513,0.969562277
                            ,0.974566358,0.986560556,0.992098425,1.007845377,1.003301639
                            ,0.99934394,1.004444541,1.023088989,1.003537809,0.993068373
                            ,0.9871945,0.957487522,0.937632758,0.513339304]
        p_price = tf.multiply(outputs['query_avg_price_30'],outputs['p_ratio'])
        p_price_adjust = piecewise_function(p_price,boundaries_p_price,weights_p_price)
        outputs['p_price']=p_price
        outputs['p_price_adjust']=p_price_adjust

        return outputs

    logging.info("debug>>> ------ build metric -------")
    tower2loss = {}
    # tower2auc = {}
    for tower in valid_towers:
        # tower2loss[tower] = tf.reduce_mean(tf.compat.v1.losses.log_loss(labels=tower2label[tower], predictions=tower2sample_pred_esmm[tower]),name="loss_" + tower)
        if params.args.use_loss == 'huber':
            tower2loss[tower] = tf.reduce_mean(tf.compat.v1.losses.huber_loss(labels=tower2label[tower], predictions=tower2sample_pred_esmm[tower]),name="loss_" + tower)
        elif params.args.use_loss == 'MAE':
            tower2loss[tower] = tf.reduce_mean(tf.keras.losses.MAE(tower2label[tower],tower2sample_pred_esmm[tower]),name="loss_" + tower)
        elif params.args.use_loss == 'MAPE':
            tower2loss[tower] = tf.reduce_mean(tf.keras.losses.MAPE(tower2label[tower],tower2sample_pred_esmm[tower]),name="loss_" + tower)
        elif params.args.use_loss == 'MSLE':
            tower2loss[tower] = tf.reduce_mean(tf.keras.losses.MSLE(tower2label[tower],tower2sample_pred_esmm[tower]),name="loss_" + tower)
        elif params.args.use_loss == 'cosh':
            tower2loss[tower] = tf.reduce_mean(tf.keras.losses.log_cosh(tower2label[tower],tower2sample_pred_esmm[tower]),name="loss_" + tower)
        else:
            tower2loss[tower] = tf.reduce_mean(tf.compat.v1.losses.mean_squared_error(labels=tower2label[tower], predictions=tower2sample_pred_esmm[tower]),name="loss_" + tower)
        # tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower],predictions=tower2sample_pred_esmm[tower], name="auc_" + tower)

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
        # tf.compat.v1.summary.scalar('auc/auc_' + tower, tower2auc[tower][1])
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

        # auc_metric = {}
        # for tower in valid_towers:
        #     auc_metric['auc_' + tower] = tower2auc[tower][1]
        log_info = {
            "loss": total_loss,
            "global_step": global_step,
        }
        # log_info.update(auc_metric)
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

        step_hook = tf.estimator.StepCounterHook(every_n_steps=500, every_n_secs=None, output_dir=None,summary_writer=None)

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
