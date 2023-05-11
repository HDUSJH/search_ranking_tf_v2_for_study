import tensorflow as tf
import tensorps_tf as ts
from absl import logging


def get_sparse_embedded(features, emb_variables, conf_parser, mode):
    task_yaml = conf_parser.task_yaml
    feature_conf = conf_parser.feature_conf
    level0_feats = conf_parser.feature_conf.feature_yaml.get('level0_feats')
    sparse_fc_inputs = []
    for embedding_size in task_yaml['afm_emb_size']:
        if embedding_size not in emb_variables or embedding_size not in feature_conf.sparse_feat:
            continue
        emb_variable = emb_variables[embedding_size]
        feat_list = feature_conf.sparse_feat[embedding_size]
        logging.info("debug>>> feat_list: {}".format(feat_list))
        feat2emb = {}
        for feat in feat_list:
            fea_ids = features[feat]
            if mode == "serving":
                fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variable,
                ids=fea_ids,
                name="sparse_embedding_lookup_%s" % feat)
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                embedding = tf.tile(embedding, [task_yaml['batch_size'], 1, 1])
            feat2emb[feat] = embedding
        sparse_fc_input = tf.concat(list(feat2emb.values()), axis=1,
                                    name='sparse_dim{}_fc_inputs'.format(embedding_size))
        sparse_fc_inputs.append(sparse_fc_input)
    return sparse_fc_inputs


def get_sparse_seq_embedded(features, emb_variables, conf_parser, mode):
    # Sparse 序列特征
    task_yaml = conf_parser.task_yaml
    feature_yaml = conf_parser.feature_conf.feature_yaml
    seq_feat2emb = {}
    max_emb_size = max(task_yaml['afm_emb_size'])

    level0_feats = feature_yaml.get('level0_feats')
    for feat in conf_parser.feature_conf.sparse_seq_feat:
        fea_ids = features[feat]
        if mode == "serving":
            fea_ids = tf.reshape(fea_ids, shape=[-1, task_yaml['sparse_seq_len']])
        # [batch_size, seq len, dim]
        embedding = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variables[max_emb_size],
            ids=fea_ids,
            reduce_axis=1,
            reduce_combiner='sum',
            reduce_keep_dims=True,
            name="sparse_seq_embedding_lookup_%s" % feat)
        # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
        if mode == "serving" and (feat in level0_feats):
            embedding = tf.tile(embedding, [task_yaml['batch_size'], 1, 1])
        seq_feat2emb[feat] = embedding
    sparse_seq_fc_input = tf.concat(list(seq_feat2emb.values()),
                                    axis=1,
                                    name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))
    return sparse_seq_fc_input


def get_dense_feature_input(features, conf_parser):
    dense_feat_fc_input = None
    dense_feat = conf_parser.feature_conf.dense_feat
    dense_feat_num = len(dense_feat)
    if dense_feat_num > 0:
        # den_id_list = sorted(dense_feat) # 这个代码可能会带来问题，比如原有特征是 dense_100, 新增了特征dense_10，那么排序后特征就对不齐了
        dense_feat_fc_input = tf.concat([tf.reshape(features[str(i)], [-1, 1]) for i in dense_feat], axis=1)
    return dense_feat_fc_input


def get_dense_seq_feature_input(features, conf_parser):
    dense_seq_feat_fc_input = None
    dense_seq_feat = conf_parser.feature_conf.dense_seq_feat
    dense_seq_feat_num = len(dense_seq_feat)
    if dense_seq_feat_num > 0:
        # den_seq_id_list = sorted(dense_seq_feat_list)
        dense_seq_feat_fc_input = tf.concat([tf.reshape(features[str(i[0])], [-1, i[1]]) for i in dense_seq_feat],
                                            axis=1)
    return dense_seq_feat_fc_input


def label_handler(valid_towers, features, tower2label_name):
    tower_ins_idx = {}
    tower2label = {}
    bad_valid_towers = []

    for tower in valid_towers:
        if tower not in tower2label_name:
            logging.error("unknown tower type: {}, it must be in {}".format(tower, list(tower2label_name.keys())))
            continue
        label_name = tower2label_name.get(tower)
        tower2label[tower] = tf.reshape(features[label_name], shape=[-1], name="labels_" + str(tower))
    final_valid_towers = [x for x in valid_towers if x not in bad_valid_towers]
    return final_valid_towers, tower_ins_idx, tower2label
