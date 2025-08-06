#!/usr/bin/env python
# coding=utf-8
import os
import tensorflow as tf
import tensorps_tf as ts
from absl import logging
from datetime import timedelta, datetime
from frameworks.inputs import get_sparse_embedded, get_sparse_seq_embedded_v3, get_dense_feature_input,get_dense_seq_feature_input, label_handler, get_dense_feature, get_sparse_seq_embedded_cyf
from layers.dcn import build_cross_net_v2
from layers.layer_utils import fully_connected_with_bn_ahead, experts_layer_with_dice, build_fc_nets
from layers.senet import build_senet
from utils.constants import Constants
from utils.model_utils import get_optimizer, get_sample_logits_v2, RestoreVariableHookFromVariable_v2,SaveVariableHook_v2
from tensorps_tf.python.training import distributed_utils

def model_fn(features, mode, params):
    datetime_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    logging.info("features : {}".format(features))
    task_yaml = params.task_yaml
    feature_conf = params.feature_conf

    is_train = (mode == "train")
    if task_yaml['kernel_initializer'] != '':
        kernel_initializer = tf.compat.v1.keras.initializers.get(task_yaml['kernel_initializer'])
    else:
        kernel_initializer = None

    sparse_feat_num = sum([len(sparse_feat) for sparse_feat in list(feature_conf.sparse_feat.values())])
    sparse_seq_num = len(feature_conf.sparse_seq_feat)
    dense_feat_num = len(feature_conf.dense_feat)
    dense_seq_feat_num = len(feature_conf.dense_seq_feat)

    logging.info("debug>>> feature_overview sparse_feat_num: {}, sparse_seq_num: {}, dense_num: {}, dense_seq_num: {}".format(sparse_feat_num, sparse_seq_num, dense_feat_num, dense_seq_feat_num))
    logging.info("debug>>> ------ build embeddings -------")

    emb_variables = {}
    # 创建embdding_table
    for embedding_size in task_yaml['afm_emb_size']:
        emb_variable = ts.srm_variable.get_variable(name="emb_variable_" + str(embedding_size),value_dim=embedding_size,initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
                                                    freq_filter_threshold=3,ts_expire_threshold=3600 * 24 * 180,ts_now=params.train_ts,is_train=is_train,key_dtype=tf.int64)
        emb_variables[embedding_size] = emb_variable
    embedding_size = 64    # 新增64维度embdding_table
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_dense_seq_lm64_emb",value_dim=embedding_size,initializer=tf.constant_initializer(0.0),freq_filter_threshold=3,
        ts_expire_threshold=3600 * 24 * 180,ts_now=params.train_ts,is_train=is_train,key_dtype=tf.int64)
    emb_variables[embedding_size] = emb_variable
    # 新增1维度embdding_table
    embedding_size = 1
    emb_variable = ts.srm_variable.get_variable(name="emb_variable_sim_dim{}_emb".format(embedding_size),value_dim=embedding_size,initializer=tf.compat.v1.truncated_normal_initializer(0.0, 1e-2),
        freq_filter_threshold=3,ts_expire_threshold=3600 * 24 * 180,ts_now=params.train_ts,is_train=is_train,key_dtype=tf.int64)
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
        if idx == 0:
            logging.info("{} idx==0 debug >>>> senet_emb is {}".format(datetime_now, senet_emb))
            logging.info(
                "{} before: the dcn_emb is {}, the len is {}".format(datetime_now, dcn_feat_map, len(dcn_feat_map)))
            dcn_emb = tf.gather(senet_emb, list(dcn_feat_map.values()), axis=1)
            logging.info("{} after: the dcn_emb is {}".format(datetime_now, dcn_emb))
        if idx == 1:
            logging.info("idx=1 tensor is {}".format(sparse_fc_input))
        if idx == 2:
            logging.info("{} idx==2 debug >>>> senet_emb is {}".format(datetime_now, senet_emb))
            logging.info("{} before: the dcn_seq_emb is {}, the len is {}".format(datetime_now, dcn_seq_feat_map,len(dcn_seq_feat_map)))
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
        fc_inputs = fully_connected_with_bn_ahead(inputs=fc_inputs,num_outputs=units,l2_reg=task_yaml['l2_reg'],scope="out_mlp_{}".format(idx),activation_fn=tf.nn.relu,train_phase=is_train,use_bn=task_yaml['use_bn'],kernel_initializer=kernel_initializer)
    logging.info("debug>>> ------ build dcn -------")
    if task_yaml['enable_dcn']:
        dcn_index_list = task_yaml['dcn_index'] if task_yaml['dcn_index'] else []
        cross_input = tf.concat([dcn_feats[idx] for idx in dcn_index_list], axis=1)
        cross_inputs = build_cross_net_v2(cross_input, is_train, num_layer=task_yaml['dcn_layer_num'])
    logging.info("debug>>> ------ feature done-------")
    logging.info("debug>>> ------ build labels -------")
    if task_yaml['label_version'] == 'unified':
        has_label = True if 'ratio_order' in features else False
    else:
        logging.info("task_yaml['label_version'] error")
    tower2label = {}
    logging.info("debug>>> is_training: {}, has_label: {}".format(is_train, has_label))
    if has_label:
        raw_label_order = tf.reshape(features['ratio_order'], shape=[-1], name="labels_ratio_order")
        raw_label_add = tf.reshape(features['ratio_add'], shape=[-1], name="labels_ratio_add")
        raw_label_click = tf.reshape(features['ratio_click'], shape=[-1], name="labels_ratio_click")

        clipped_ratio_order = tf.clip_by_value(raw_label_order, 0.1, 3, name="clip_labels_ratio_order")
        clipped_ratio_add = tf.clip_by_value(raw_label_add, 0.1, 3, name="clip_labels_ratio_add")
        clipped_ratio_click = tf.clip_by_value(raw_label_click, 0.1, 3, name="clip_labels_ratio_click")
        tower2label['ratio_order'] = clipped_ratio_order  # tower2label_ratio:Tensor("SelectV2:0", shape=(None,), dtype=float32
        tower2label['ratio_add'] = clipped_ratio_add # tower2label_ratio:Tensor("SelectV2:0", shape=(None,), dtype=float32
        tower2label['ratio_click'] = clipped_ratio_click  # tower2label_ratio:Tensor("SelectV2:0", shape=(None,), dtype=float32
    # start head
    dbmtl_input = {}
    buckets = task_yaml['buckets']
    tower2y_deep = {}
    new_buckets = [0] + buckets
    weights = [new_buckets[i] - new_buckets[i - 1] for i in range(1, len(new_buckets))]
    tower2logit = {}
    tower2pred = {}
    outputs = {}
    tower2loss = {}
    tower2loss['ratio_click_ce'] = 0
    tower2loss['ratio_add_ce'] = 0
    tower2loss['ratio_order_ce'] = 0
    tower2auc = {}
    auc_metric = {}
    loss_weight_names = []
    weight_prefix = task_yaml.get('weight_prefix', 'weight_')
    tower2label_avg = {}
    tower2pred_avg = {}
    sample_tower2pred_avg = {}
    esmm_tower2pred_avg = {}
    tower2bias_avg = {}
    tower_losses = []
    tower_grad_loss = tf.constant(0.0)
    for label_tower in ['ratio_click', 'ratio_add', 'ratio_order']:
        expert_out = experts_layer_with_dice(fc_inputs, is_train, task_yaml["expert_layers"], task_yaml["expert_dim"],task_yaml['l2_reg'], scope=tower + '_expert', use_bn=task_yaml['use_bn'],kernel_initializer=kernel_initializer)
        logging.info("debug>>> ------ build ctr cvr cart out -------")
        head_layers = task_yaml["ratio_head_layers"]
        if task_yaml['enable_dcn']:
            expert_out = tf.concat([expert_out, cross_inputs], axis=1)
        if label_tower == 'ratio_add':
            expert_out = tf.concat([expert_out, dbmtl_input['ratio_click']], axis=-1)
            every_label_towers = [label_tower + '_' + str(i) for i in range(len(buckets))]
            for i in range(len(buckets)):
                tower = every_label_towers[i]
                bucket = buckets[i]
                tower2label[tower] = tf.cast(tf.greater(tower2label[label_tower], bucket), tf.float32)
            for tower in every_label_towers:
                tower_head = build_fc_nets(expert_out, head_layers, l2_reg=task_yaml['l2_reg'], is_training=is_train,activates=[tf.nn.relu] * len(head_layers), scope=tower + '_head',use_bn=task_yaml['use_bn'], kernel_initializer=kernel_initializer)
                dbmtl_input[tower] = tf.stop_gradient(tower_head)
                tower2y_deep[tower] = build_fc_nets(tower_head, [1], l2_reg=task_yaml['l2_reg'], is_training=is_train,activates=[None], scope=tower + '_output', use_bn=False,kernel_initializer=kernel_initializer)
                #
                y = tf.add_n([x for x in [tower2y_deep[tower]] if x is not None])
                logit = tf.reshape(y, shape=[-1], name="logit")
                tower2logit[tower] = logit
                tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
                tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])
                #
                tower2loss[tower] = tf.reduce_mean(tf.compat.v1.losses.log_loss(labels=tower2label[tower], predictions=tower2pred[tower]),name="loss_" + tower)
                tower2loss['ratio_add_ce'] += tower2loss[tower]
                #
                tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower], predictions=tower2pred[tower],name="auc_" + tower)
                auc_metric['auc_' + tower] = tower2auc[tower][1]
                #
                loss_weight_name = weight_prefix + tower
                loss_weight_names.append(loss_weight_name)
                label_avg = tf.reduce_mean(tower2label[tower], name="label_avg_" + tower)
                pred_avg = tf.reduce_mean(tower2pred[tower], name="pred_avg_" + tower)
                tower2label_avg['label_avg_' + tower] = label_avg
                tower2pred_avg['pred_avg_' + tower] = pred_avg
                tf.compat.v1.summary.scalar('label/label_avg_' + tower, label_avg)
                tf.compat.v1.summary.scalar('pred/pred_avg_' + tower, pred_avg)
                tf.compat.v1.summary.scalar('loss/loss_' + tower, tower2loss[tower])
            tower2pred['ratio_add'] = tf.add_n([tower2pred[tower] * weight for tower, weight in zip(every_label_towers, weights)])
            outputs.update({'p_ratio_add': tf.reshape(tower2pred['ratio_tower'], shape=[-1, 1])})
            #
            tower2loss['ratio_add_restore'] = tf.reduce_mean(tf.compat.v1.losses.huber_loss(labels=tower2label['ratio_add'],predictions=tower2pred['ratio_add']), name="loss_ratio_add_restore")
            pred_diffs = [tower2pred[every_label_towers[i]] - tower2pred[every_label_towers[i - 1]] for i in range(1, len(every_label_towers))]
            max_pred_diff = tf.reduce_max(pred_diffs)
            tower2loss['ratio_add_ord'] = tf.cond(tf.less(max_pred_diff, 0), lambda: tf.constant(0, dtype=tf.float32),lambda: max_pred_diff)
            loss_weights = task_yaml['loss_weights']
            tower2loss['ratio_add'] = loss_weights[0] * tower2loss['ratio_add_ce'] + loss_weights[1] * tower2loss['ratio_add_ord'] + loss_weights[2] * tower2loss['ratio_add_restore']
            #
            loss_weight_name = weight_prefix + label_tower
            tower_weight = task_yaml.get(loss_weight_name, 1.0)
            weight_loss = tf.identity(tower_weight * tower2loss[label_tower], name="weight_loss_" + label_tower)
            tower_losses.append(weight_loss)
        elif label_tower == 'ratio_order':
            expert_out = tf.concat([expert_out, dbmtl_input['ratio_click'], dbmtl_input['ratio_add']], axis=-1)
            every_label_towers = [label_tower + '_' + str(i) for i in range(len(buckets))]
            for i in range(len(buckets)):
                tower = every_label_towers[i]
                bucket = buckets[i]
                tower2label[tower] = tf.cast(tf.greater(tower2label[label_tower], bucket), tf.float32)
            for tower in every_label_towers:
                tower_head = build_fc_nets(expert_out, head_layers, l2_reg=task_yaml['l2_reg'], is_training=is_train,activates=[tf.nn.relu] * len(head_layers), scope=tower + '_head',use_bn=task_yaml['use_bn'], kernel_initializer=kernel_initializer)
                dbmtl_input[tower] = tf.stop_gradient(tower_head)
                tower2y_deep[tower] = build_fc_nets(tower_head, [1], l2_reg=task_yaml['l2_reg'], is_training=is_train,activates=[None], scope=tower + '_output', use_bn=False,kernel_initializer=kernel_initializer)
                #
                y = tf.add_n([x for x in [tower2y_deep[tower]] if x is not None])
                logit = tf.reshape(y, shape=[-1], name="logit")
                tower2logit[tower] = logit
                tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
                tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])
                #
                tower2loss[tower] = tf.reduce_mean(tf.compat.v1.losses.log_loss(labels=tower2label[tower], predictions=tower2pred[tower]),name="loss_" + tower)
                tower2loss['ratio_order_ce'] += tower2loss[tower]
                #
                tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower], predictions=tower2pred[tower],name="auc_" + tower)
                auc_metric['auc_' + tower] = tower2auc[tower][1]
                #
                loss_weight_name = weight_prefix + tower
                loss_weight_names.append(loss_weight_name)
                label_avg = tf.reduce_mean(tower2label[tower], name="label_avg_" + tower)
                pred_avg = tf.reduce_mean(tower2pred[tower], name="pred_avg_" + tower)
                tower2label_avg['label_avg_' + tower] = label_avg
                tower2pred_avg['pred_avg_' + tower] = pred_avg
                tf.compat.v1.summary.scalar('label/label_avg_' + tower, label_avg)
                tf.compat.v1.summary.scalar('pred/pred_avg_' + tower, pred_avg)
                tf.compat.v1.summary.scalar('loss/loss_' + tower, tower2loss[tower])
            tower2pred['ratio_order'] = tf.add_n([tower2pred[tower] * weight for tower, weight in zip(every_label_towers, weights)])
            outputs.update({'p_ratio_order': tf.reshape(tower2pred['ratio_order'], shape=[-1, 1])})
            #
            tower2loss['ratio_order_restore'] = tf.reduce_mean(tf.compat.v1.losses.huber_loss(labels=tower2label['ratio_order'],predictions=tower2pred['ratio_order']), name="loss_ratio_order_restore")
            pred_diffs = [tower2pred[every_label_towers[i]] - tower2pred[every_label_towers[i - 1]] for i in range(1, len(every_label_towers))]
            max_pred_diff = tf.reduce_max(pred_diffs)
            tower2loss['ratio_order_ord'] = tf.cond(tf.less(max_pred_diff, 0), lambda: tf.constant(0, dtype=tf.float32),lambda: max_pred_diff)
            loss_weights = task_yaml['loss_weights']
            tower2loss['ratio_order'] = loss_weights[0] * tower2loss['ratio_order_ce'] + loss_weights[1] * tower2loss['ratio_order_ord'] + loss_weights[2] * tower2loss['ratio_order_restore']
            #
            loss_weight_name = weight_prefix + label_tower
            tower_weight = task_yaml.get(loss_weight_name, 1.0)
            weight_loss = tf.identity(tower_weight * tower2loss[label_tower], name="weight_loss_" + label_tower)
            tower_losses.append(weight_loss)
        elif label_tower == 'ratio_click':
            every_label_towers = [label_tower + '_' + str(i) for i in range(len(buckets))]
            for i in range(len(buckets)):
                tower = every_label_towers[i]
                bucket = buckets[i]
                tower2label[tower] = tf.cast(tf.greater(tower2label[label_tower], bucket), tf.float32)
            for tower in every_label_towers:
                tower_head = build_fc_nets(expert_out, head_layers, l2_reg=task_yaml['l2_reg'], is_training=is_train,activates=[tf.nn.relu] * len(head_layers), scope=tower + '_head',use_bn=task_yaml['use_bn'], kernel_initializer=kernel_initializer)
                dbmtl_input[tower] = tf.stop_gradient(tower_head)
                tower2y_deep[tower] = build_fc_nets(tower_head, [1], l2_reg=task_yaml['l2_reg'], is_training=is_train,activates=[None], scope=tower + '_output', use_bn=False,kernel_initializer=kernel_initializer)
                #
                y = tf.add_n([x for x in [tower2y_deep[tower]] if x is not None])
                logit = tf.reshape(y, shape=[-1], name="logit")
                tower2logit[tower] = logit
                tower2pred[tower] = tf.nn.sigmoid(logit, name="pred_" + tower)
                tf.compat.v1.summary.histogram('pred/deep_{}'.format(tower), tower2y_deep[tower])
                #
                tower2loss[tower] = tf.reduce_mean(tf.compat.v1.losses.log_loss(labels=tower2label[tower], predictions=tower2pred[tower]),name="loss_" + tower)
                tower2loss['ratio_click_ce'] += tower2loss[tower]
                #
                tower2auc[tower] = tf.compat.v1.metrics.auc(labels=tower2label[tower], predictions=tower2pred[tower],name="auc_" + tower)
                auc_metric['auc_' + tower] = tower2auc[tower][1]
                #
                loss_weight_name = weight_prefix + tower
                loss_weight_names.append(loss_weight_name)
                label_avg = tf.reduce_mean(tower2label[tower], name="label_avg_" + tower)
                pred_avg = tf.reduce_mean(tower2pred[tower], name="pred_avg_" + tower)
                tower2label_avg['label_avg_' + tower] = label_avg
                tower2pred_avg['pred_avg_' + tower] = pred_avg
                tf.compat.v1.summary.scalar('label/label_avg_' + tower, label_avg)
                tf.compat.v1.summary.scalar('pred/pred_avg_' + tower, pred_avg)
                tf.compat.v1.summary.scalar('loss/loss_' + tower, tower2loss[tower])
            tower2pred['ratio_click'] = tf.add_n([tower2pred[tower] * weight for tower, weight in zip(every_label_towers, weights)])
            outputs.update({'p_ratio_click': tf.reshape(tower2pred['ratio_click'], shape=[-1, 1])})
            #
            tower2loss['ratio_click_restore'] = tf.reduce_mean(tf.compat.v1.losses.huber_loss(labels=tower2label['ratio_click'], predictions=tower2pred['ratio_click']), name="loss_ratio_click_restore")
            pred_diffs = [tower2pred[every_label_towers[i]] - tower2pred[every_label_towers[i - 1]] for i in range(1, len(every_label_towers))]
            max_pred_diff = tf.reduce_max(pred_diffs)
            tower2loss['ratio_click_ord'] = tf.cond(tf.less(max_pred_diff, 0), lambda: tf.constant(0, dtype=tf.float32),lambda: max_pred_diff)
            loss_weights = task_yaml['loss_weights']
            tower2loss['ratio_click'] = loss_weights[0] * tower2loss['ratio_click_ce'] + loss_weights[1] * tower2loss['ratio_click_ord'] + loss_weights[2] * tower2loss['ratio_click_restore']
            #
            loss_weight_name = weight_prefix + label_tower
            tower_weight = task_yaml.get(loss_weight_name, 1.0)
            weight_loss = tf.identity(tower_weight * tower2loss[label_tower], name="weight_loss_" + label_tower)
            tower_losses.append(weight_loss)
    # total loss
    tower_pred_loss = tf.add_n(tower_losses, name='pred_loss')
    total_loss = tf.identity(tf.add_n([tower_grad_loss, tower_pred_loss]), name="total_loss")
    tf.compat.v1.summary.scalar('loss/pred_loss', tower_pred_loss)
    tf.compat.v1.summary.scalar('loss/total_loss', total_loss)
    #
    logging.info("debug>>> ----all vars:-----" + str(tf.compat.v1.global_variables()))
    for var in tf.compat.v1.trainable_variables():
        logging.info("debug>>> ----trainable------" + str(var))
    ts_variables = tf.compat.v1.get_collection(ts.GraphKeys.SRM_VARIABLES if task_yaml['ts_version'] == '2.6.0' else ts.srm_variable.GraphKeys.SRM_VARIABLES)
    for var in ts_variables:
        logging.info("debug>>> ----ts trainable------" + str(var.name))
    if mode == 'train':
        global_step = tf.compat.v1.train.get_or_create_global_step()
        logging.info("debug>>> ------ TRAIN -------")
        optimizer = get_optimizer(task_yaml['optimizer'], task_yaml['learning_rate'])
        pred_var_list = ts_variables + [var for var in tf.compat.v1.trainable_variables() if var.op.name not in loss_weight_names]
        normal_train_op = optimizer.minimize(tower_pred_loss, global_step=global_step, var_list=pred_var_list)
        update_ops = tf.compat.v1.get_collection(tf.compat.v1.GraphKeys.UPDATE_OPS)
        train_op = tf.group([normal_train_op, update_ops])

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
            profiler_hook = ts.estimator.ProfilerHook(save_steps=10000,output_dir=os.path.join(
                                                          "hdfs://biphotdata/models/timeline/",
                                                          os.getenv('DOMAIN_NAME')
                                                      ),show_dataflow=True,show_memory=True)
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
    if mode == 'predict' or mode == 'serving':
        logging.info("debug>>> ---- build tf-serving predict ----")
        if 'logid' in features:
            outputs.update({'logid': tf.reshape(features["logid"], shape=[-1, 1])})
        outputs['query_avg_price_30'] = tf.reshape(features["qprice_10187_dense_query_medium_price_14"], shape=[-1, 1])
        outputs['qp_cate3_max'] = tf.reshape(features["qp_10050_element_cate3_max"], shape=[-1, 1])
        if has_label:
            logging.info("debug>>> ------ build offline label -------")
            outputs.update({'labels_ratio_order': tf.reshape(tower2label['ratio_order'], shape=[-1, 1])})
            outputs.update({'labels_ratio_add': tf.reshape(tower2label['ratio_add'], shape=[-1, 1])})
            outputs.update({'labels_ratio_click': tf.reshape(tower2label['ratio_click'], shape=[-1, 1])})
        return outputs
