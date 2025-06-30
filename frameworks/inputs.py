import tensorflow as tf
import tensorps_tf as ts
from absl import logging
import collections
import numpy as np
from ai_platform.idls.thor import service_pb2, tensor_pb2
from tensorps_tf.python.types.csr import SimpleCSRFeature
CSR_INDEX_POSTFIX = "_index"
CSR_OFFSET_POSTFIX = "_offset"
def get_sparse_seq_embedded_0627(features, emb_variables, conf_parser, mode, back_list=[]):
    task_yaml = conf_parser.task_yaml
    sparse_seq_map = collections.OrderedDict()
    dcn_seq_feat_map = collections.OrderedDict()

    feature_conf = conf_parser.feature_conf
    max_emb_size = max(task_yaml['afm_emb_size'])  # afm的24dim
    min_emb_size = min(task_yaml['afm_emb_size'])  # afm的12dim
    sparse_max_size_len = len(
        [x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list])  # afm的24dim对应的feats
    sparse_min_size_len = len(
        [x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list])  # afm的12dim对应的feats
    sparse_seq_size_len = len([x for x in feature_conf.sparse_seq_feat if x not in back_list])  # sparse seq 特征对应的feats
    # 20241011
    ## 获取线上的batch size
    # goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]；this in feature_conf.py; self.feature_type_dict['goods_id'] = ['sparse_601']
    # batch_size = tf.shape(features[goods_id_sparse_id])[0]
    # batch_size = conf_parser.task_yaml['batch_size'] this is wrong
    user_id_sparse_id = ['user_10060_sparse_user_id'][0]
    batch_size = tf.shape(features[user_id_sparse_id])[0]

    logging.info('in get_sparse_seq_embedded_cyf,the max size len is {}'.format(sparse_max_size_len))
    logging.info('in get_sparse_seq_embedded_cyf,the min size len is {}'.format(sparse_min_size_len))
    logging.info('in get_sparse_seq_embedded_cyf,the sparse seq size len is {}'.format(sparse_seq_size_len))

    # Sparse 序列特征
    task_yaml = conf_parser.task_yaml
    seq_feat2emb = []

    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']

    seq_list = conf_parser.feature_conf.sparse_seq_feat
    seq_list = [x for x in seq_list if x not in back_list]
    logging.info('in get_sparse_seq_embedded_cyf,seq_list {}'.format(seq_list))

    lm_seq_feat_list = task_yaml['LM_SEQ']
    # 加载seq特征 如果有特征在lm_seq里面，那么会使用attw替代原有特征
    for i, feat in enumerate(sorted(seq_list)):

        # 逻辑:若特征在大模型attw命中的序列特征集合中，则使用attw对序列进行加权
        if feat in lm_seq_feat_list:
            # step1:逻辑:look up序列特征的大模型emb 去计算cos值
            if mode == "serving":
                # 逻辑:推理时将ids转化成csr格式的fea_ids
                fea_ids = SimpleCSRFeature(
                    features[f"{feat}{CSR_INDEX_POSTFIX}"],
                    features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                # 真实emb
                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_behavior_len'],
                    name="sparse_seq_embedding_lookup_%s" % feat)
                if feat in level0_feats:
                    embedding_real = tf.tile(embedding_real, [batch_size, 1, 1])
            else:
                # 逻辑:非推理时将ids回退成普通格式的fea_ids
                fea_ids = features[feat]

                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_behavior_len'],
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
        else:
            # 逻辑:推理时将ids转化成csr格式的fea_ids 区别于运用大模型结构的severing 这里直接使用ps内置的sum提速
            if mode == "serving":
                # logging.info("in input.py,mode=serving")
                # 0911
                # fea_ids = SimpleCSRFeature(features[f"{feat}{CSR_INDEX_POSTFIX}"],
                #                            features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                # embedding = ts.embedding_lookup(params=emb_variables[max_emb_size],
                #                                 ids=fea_ids,
                #                                 reduce_combiner="sum")
                # # 因为之前 reduce_keep_dims 是 True，所以这里还需要 reshape
                # embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
                fea_ids = features[feat]
                # 20241011
                fea_ids = tf.reshape(fea_ids, shape=[-1, task_yaml['sparse_seq_behavior_len']])
                # logging.info("in input.py mode is serving,fea_ids after reshape,fea_ids is {}".format(fea_ids))
                embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    reduce_axis=1,
                    reduce_combiner='sum',
                    reduce_keep_dims=True,
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
                embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
            else:
                # logging.info("in input.py,mode is not serving,this feature is {}".format(feat));this feature is qf_cross_user_parse_seq_qf_same_cat3_cart_g
                fea_ids = features[feat]
                # logging.info("in input.py mode is not serving,fea_ids is {}".format(fea_ids));fea_ids is Tensor("IteratorGetNext:30", shape=(None, 50), dtype=int64)
                embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    reduce_axis=1,
                    reduce_combiner='sum',
                    reduce_keep_dims=True,
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
                # logging.info("in input.py,after lookup,embedding is {}".format(embedding)); after lookup,embedding is Tensor("Sum_3:0", shape=(None, 1, 24), dtype=float32)
                embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
                # logging.info("in input.py,after reshape,embedding is {}".format(embedding));after reshape,embedding is Tensor("Reshape_7:0", shape=(None, 1, 24), dtype=float32)
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                logging.info("in get_sparse_seq_embedded_cyf,mode is serving,before tile,embedding is {}".format(embedding))
                embedding = tf.tile(embedding, [batch_size, 1, 1])
                logging.info("in in get_sparse_seq_embedded_cyf,mode is serving,after tile,embedding is {}".format(embedding))
        seq_feat2emb.append(embedding)
        sparse_seq_map[feat] = (
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + i * max_emb_size,
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + (i + 1) * max_emb_size)


    logging.info("seq_feat2emb: {}".format(seq_feat2emb))
    sparse_seq_fc_input = tf.concat(seq_feat2emb, axis=1, name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))
    logging.info("in get_sparse_seq_embedded_cyf,the sparse_seq feat nums: {}".format(len(seq_feat2emb)))
    logging.info("in get_sparse_seq_embedded_cyf,the sparse_seq feat is: {}".format(conf_parser.feature_conf.sparse_seq_feat))
    return sparse_seq_fc_input, sparse_seq_map

def get_sparse_seq_embedded_cyf(features, emb_variables, conf_parser, mode, back_list=[]):
    task_yaml = conf_parser.task_yaml
    sparse_seq_map = collections.OrderedDict()
    dcn_seq_feat_map = collections.OrderedDict()

    feature_conf = conf_parser.feature_conf
    max_emb_size = max(task_yaml['afm_emb_size'])  # afm的24dim
    min_emb_size = min(task_yaml['afm_emb_size'])  # afm的12dim
    sparse_max_size_len = len(
        [x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list])  # afm的24dim对应的feats
    sparse_min_size_len = len(
        [x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list])  # afm的12dim对应的feats
    sparse_seq_size_len = len([x for x in feature_conf.sparse_seq_feat if x not in back_list])  # sparse seq 特征对应的feats
    # 20241011
    ## 获取线上的batch size
    # goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]；this in feature_conf.py; self.feature_type_dict['goods_id'] = ['sparse_601']
    # batch_size = tf.shape(features[goods_id_sparse_id])[0]
    # batch_size = conf_parser.task_yaml['batch_size'] this is wrong
    user_id_sparse_id = ['user_10060_sparse_user_id'][0]
    batch_size = tf.shape(features[user_id_sparse_id])[0]

    logging.info('in get_sparse_seq_embedded_cyf,the max size len is {}'.format(sparse_max_size_len))
    logging.info('in get_sparse_seq_embedded_cyf,the min size len is {}'.format(sparse_min_size_len))
    logging.info('in get_sparse_seq_embedded_cyf,the sparse seq size len is {}'.format(sparse_seq_size_len))

    # Sparse 序列特征
    task_yaml = conf_parser.task_yaml
    seq_feat2emb = []

    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']

    seq_list = conf_parser.feature_conf.sparse_seq_feat
    seq_list = [x for x in seq_list if x not in back_list]
    logging.info('in get_sparse_seq_embedded_cyf,seq_list {}'.format(seq_list))

    lm_seq_feat_list = task_yaml['LM_SEQ']
    # 加载seq特征 如果有特征在lm_seq里面，那么会使用attw替代原有特征
    for i, feat in enumerate(sorted(seq_list)):

        # 逻辑:若特征在大模型attw命中的序列特征集合中，则使用attw对序列进行加权
        if feat in lm_seq_feat_list:
            # step1:逻辑:look up序列特征的大模型emb 去计算cos值
            if mode == "serving":
                # 逻辑:推理时将ids转化成csr格式的fea_ids
                fea_ids = SimpleCSRFeature(
                    features[f"{feat}{CSR_INDEX_POSTFIX}"],
                    features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                # 真实emb
                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_len'],
                    name="sparse_seq_embedding_lookup_%s" % feat)
                if feat in level0_feats:
                    embedding_real = tf.tile(embedding_real, [batch_size, 1, 1])
            else:
                # 逻辑:非推理时将ids回退成普通格式的fea_ids
                fea_ids = features[feat]

                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_len'],
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
        else:
            # 逻辑:推理时将ids转化成csr格式的fea_ids 区别于运用大模型结构的severing 这里直接使用ps内置的sum提速
            if mode == "serving":
                # logging.info("in input.py,mode=serving")
                # 0911
                # fea_ids = SimpleCSRFeature(features[f"{feat}{CSR_INDEX_POSTFIX}"],
                #                            features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                # embedding = ts.embedding_lookup(params=emb_variables[max_emb_size],
                #                                 ids=fea_ids,
                #                                 reduce_combiner="sum")
                # # 因为之前 reduce_keep_dims 是 True，所以这里还需要 reshape
                # embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
                fea_ids = features[feat]
                # 20241011
                fea_ids = tf.reshape(fea_ids, shape=[-1, task_yaml['sparse_seq_len']])
                # logging.info("in input.py mode is serving,fea_ids after reshape,fea_ids is {}".format(fea_ids))
                embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    reduce_axis=1,
                    reduce_combiner='sum',
                    reduce_keep_dims=True,
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
                embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
            else:
                # logging.info("in input.py,mode is not serving,this feature is {}".format(feat));this feature is qf_cross_user_parse_seq_qf_same_cat3_cart_g
                fea_ids = features[feat]
                # logging.info("in input.py mode is not serving,fea_ids is {}".format(fea_ids));fea_ids is Tensor("IteratorGetNext:30", shape=(None, 50), dtype=int64)
                embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    reduce_axis=1,
                    reduce_combiner='sum',
                    reduce_keep_dims=True,
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
                # logging.info("in input.py,after lookup,embedding is {}".format(embedding)); after lookup,embedding is Tensor("Sum_3:0", shape=(None, 1, 24), dtype=float32)
                embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
                # logging.info("in input.py,after reshape,embedding is {}".format(embedding));after reshape,embedding is Tensor("Reshape_7:0", shape=(None, 1, 24), dtype=float32)
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                logging.info("in get_sparse_seq_embedded_cyf,mode is serving,before tile,embedding is {}".format(embedding))
                embedding = tf.tile(embedding, [batch_size, 1, 1])
                logging.info("in in get_sparse_seq_embedded_cyf,mode is serving,after tile,embedding is {}".format(embedding))
        seq_feat2emb.append(embedding)
        sparse_seq_map[feat] = (
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + i * max_emb_size,
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + (i + 1) * max_emb_size)
        if feat in task_yaml['DCN_SEQ']:
            dcn_seq_feat_map[feat] = i

    logging.info("seq_feat2emb: {}".format(seq_feat2emb))
    sparse_seq_fc_input = tf.concat(seq_feat2emb, axis=1, name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))
    logging.info("in get_sparse_seq_embedded_cyf,the sparse_seq feat nums: {}".format(len(seq_feat2emb)))
    logging.info("in get_sparse_seq_embedded_cyf,the sparse_seq feat is: {}".format(conf_parser.feature_conf.sparse_seq_feat))

    return sparse_seq_fc_input,sparse_seq_map,dcn_seq_feat_map

def get_dense_feature(features,conf_parser,back_list=[]):
    dense_feature_list = conf_parser.feature_conf.dense_feat # tf.io.FixedLenFeature(shape=[1], dtype=tf.float32, default_value=[0])
    dense_seq_feature_list = conf_parser.feature_conf.dense_seq_feat # tf.io.FixedLenFeature(shape=[dense_seq_len], dtype=tf.float32,default_value=[0] * dense_seq_len)
    dense_feature_list_ = [x for x in dense_feature_list if x not in back_list]

    tmp_list = []
    for i in dense_feature_list_:
        # a = features[str(i)]
        a = tf.reshape(features[str(i)], [-1, 1])
        tmp_list.append(a)
    logging.info("after dense_feature_list tmp_list len is {}".format(len(tmp_list)))
    for i in dense_seq_feature_list:
        # a = features[str(i)]
        a = tf.reshape(features[str(i)], [-1, 50])
        tmp_list.append(a)
    logging.info("after dense_seq_feature_list tmp_list len is {}".format(len(tmp_list)))
    logging.info("tmp_list first is {}".format(tmp_list[0]))
    logging.info("tmp_list bottom is {}".format(tmp_list[-1]))
    if len(tmp_list)>0:
        dense_all_feat_concat = tf.concat(tmp_list,axis=1,name='dense_concat_fc_inputs')
        logging.info("dense_all_feat_concat is {}".format(dense_all_feat_concat))
        return dense_all_feat_concat
    else:
        return 'no_dense_feature'

def get_sparse_embedded(features, emb_variables, conf_parser, mode, back_list=[]):
    max_fe_map = collections.OrderedDict()
    min_fe_map = collections.OrderedDict()
    dcn_feat_map = collections.OrderedDict()
    feat_list_len = []
    task_yaml = conf_parser.task_yaml
    feature_conf = conf_parser.feature_conf
    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']
    sparse_fc_inputs = []
    ## 获取线上的batch size
    # goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    # batch_size = tf.shape(features[goods_id_sparse_id])[0]
    # 20241011
    user_id_sparse_id = ['user_10060_sparse_user_id'][0]
    batch_size = tf.shape(features[user_id_sparse_id])[0]
    # batch_size = conf_parser.task_yaml['batch_size']
    max_emb_size = max(task_yaml['afm_emb_size'])

    # afm_emb_size: [ 24, 12 ]
    for idx, embedding_size in enumerate(task_yaml['afm_emb_size']):
        if embedding_size not in emb_variables or embedding_size not in feature_conf.sparse_feat:
            continue
        emb_variable = emb_variables[embedding_size]
        feat_list = feature_conf.sparse_feat[embedding_size]
        feat_list = [x for x in feat_list if x not in back_list]
        feat_list = sorted(feat_list)
        feat_list_len.append(len(feat_list))
        logging.info("debug>>> afm_emb_size is {},feat_list: {}".format(idx,feat_list))
        feat2emb = []
        for i, feat in enumerate(feat_list):
            fea_ids = features[feat]
            if mode == "serving":
                fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
            # embedding = ts.embedding_lookup_ops.embedding_lookup(
            #     params=emb_variable,
            #     ids=fea_ids,
            #     name="sparse_embedding_lookup_%s" % feat,
            #     ts=features['dense_ts'][0])
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variable,
                ids=fea_ids,
                name="sparse_embedding_lookup_%s" % feat)
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                embedding = tf.tile(embedding, [batch_size, 1, 1])
            feat2emb.append(embedding)
            if idx == 0:
                max_fe_map[feat] = (i * embedding_size, (i + 1) * embedding_size)
                if feat in task_yaml['DCN_SEQ']:
                    dcn_feat_map[feat] = i
            if idx == 1:
                min_fe_map[feat] = (feat_list_len[0] * max_emb_size + i * embedding_size,feat_list_len[0] * max_emb_size + (i + 1) * embedding_size)
        sparse_fc_input = tf.concat(feat2emb, axis=1,name='sparse_dim{}_fc_inputs'.format(embedding_size))
        sparse_fc_inputs.append(sparse_fc_input)

    logging.info("in input.py,the sparse_24 and sparse_12 feat nums: {} {}".format(len(max_fe_map), len(min_fe_map)))
    return sparse_fc_inputs,max_fe_map,min_fe_map,dcn_feat_map

def get_sparse_embedded_0627(features, emb_variables, conf_parser, mode, back_list=[]):
    max_fe_map = collections.OrderedDict()
    min_fe_map = collections.OrderedDict()
    dcn_feat_map = collections.OrderedDict()
    feat_list_len = []
    task_yaml = conf_parser.task_yaml
    feature_conf = conf_parser.feature_conf
    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']
    sparse_fc_inputs = []
    ## 获取线上的batch size
    # goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    # batch_size = tf.shape(features[goods_id_sparse_id])[0]
    # 20241011
    user_id_sparse_id = ['user_10060_sparse_user_id'][0]
    batch_size = tf.shape(features[user_id_sparse_id])[0]
    # batch_size = conf_parser.task_yaml['batch_size']
    max_emb_size = max(task_yaml['afm_emb_size'])

    # afm_emb_size: [ 24, 12 ]
    for idx, embedding_size in enumerate(task_yaml['afm_emb_size']):
        if embedding_size not in emb_variables or embedding_size not in feature_conf.sparse_feat:
            continue
        emb_variable = emb_variables[embedding_size]
        feat_list = feature_conf.sparse_feat[embedding_size]
        feat_list = [x for x in feat_list if x not in back_list]
        feat_list = sorted(feat_list)
        feat_list_len.append(len(feat_list))
        logging.info("debug>>> afm_emb_size is {},feat_list: {}".format(idx,feat_list))
        feat2emb = []
        for i, feat in enumerate(feat_list):
            fea_ids = features[feat]
            if mode == "serving":
                fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
            # embedding = ts.embedding_lookup_ops.embedding_lookup(
            #     params=emb_variable,
            #     ids=fea_ids,
            #     name="sparse_embedding_lookup_%s" % feat,
            #     ts=features['dense_ts'][0])
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variable,
                ids=fea_ids,
                name="sparse_embedding_lookup_%s" % feat)
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                embedding = tf.tile(embedding, [batch_size, 1, 1])
            feat2emb.append(embedding)
            if idx == 0:
                max_fe_map[feat] = (i * embedding_size, (i + 1) * embedding_size)
            if idx == 1:
                min_fe_map[feat] = (feat_list_len[0] * max_emb_size + i * embedding_size,feat_list_len[0] * max_emb_size + (i + 1) * embedding_size)
        sparse_fc_input = tf.concat(feat2emb, axis=1,name='sparse_dim{}_fc_inputs'.format(embedding_size))
        sparse_fc_inputs.append(sparse_fc_input)

    logging.info("in input.py,the sparse_24 and sparse_12 feat nums: {} {}".format(len(max_fe_map), len(min_fe_map)))
    return sparse_fc_inputs

def get_sparse_seq_embedded(features, emb_variables, conf_parser, mode, back_list=[]):
    task_yaml = conf_parser.task_yaml
    sparse_seq_map = collections.OrderedDict()

    ## 获取线上的batch size
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    batch_size = tf.shape(features[goods_id_sparse_id])[0]

    feature_conf = conf_parser.feature_conf
    max_emb_size = max(task_yaml['afm_emb_size'])
    min_emb_size = min(task_yaml['afm_emb_size'])

    sparse_max_size_len = len([x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list])
    sparse_min_size_len = len([x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list])

    logging.info('the max size len is {}'.format(sparse_max_size_len))
    logging.info('the min size len is {}'.format(sparse_min_size_len))

    # Sparse 序列特征
    task_yaml = conf_parser.task_yaml
    feature_yaml = conf_parser.feature_conf.feature_yaml
    seq_feat2emb = []

    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']

    seq_list = conf_parser.feature_conf.sparse_seq_feat
    seq_list = [x for x in seq_list if x not in back_list]
    for i, feat in enumerate(sorted(seq_list)):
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
            embedding = tf.tile(embedding, [batch_size, 1, 1])
        seq_feat2emb.append(embedding)
        sparse_seq_map[feat] = (
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + i * max_emb_size,
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + (i + 1) * max_emb_size)

    sparse_seq_fc_input = tf.concat(seq_feat2emb,
                                    axis=1,
                                    name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))

    logging.info("the sparse_seq feat nums: {}".format(len(seq_feat2emb)))

    logging.info("the sparse_seq feat is: {}".format(conf_parser.feature_conf.sparse_seq_feat))

    return sparse_seq_fc_input, sparse_seq_map


def get_sparse_seq_embedded_v1(features, emb_variables, conf_parser, mode, back_list=[], use_gpu=False):
    task_yaml = conf_parser.task_yaml
    sparse_seq_map = collections.OrderedDict()
    dcn_seq_feat_map = collections.OrderedDict()

    feature_conf = conf_parser.feature_conf
    max_emb_size = max(task_yaml['afm_emb_size'])
    min_emb_size = min(task_yaml['afm_emb_size'])

    ## 获取线上的batch size
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    batch_size = tf.shape(features[goods_id_sparse_id])[0]

    sparse_max_size_len = len([x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list])
    sparse_min_size_len = len([x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list])

    logging.info('the max size len is {}'.format(sparse_max_size_len))
    logging.info('the min size len is {}'.format(sparse_min_size_len))

    # Sparse 序列特征
    task_yaml = conf_parser.task_yaml
    feature_yaml = conf_parser.feature_conf.feature_yaml
    seq_feat2emb = []

    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']

    seq_list = conf_parser.feature_conf.sparse_seq_feat
    seq_list = [x for x in seq_list if x not in back_list]

    #   logging.info("task_yaml['DCN_SEQ'] is {}".format(task_yaml['DCN_SEQ']))
    for i, feat in enumerate(sorted(seq_list)):
        fea_ids = features[feat]
        if mode == "serving":
            fea_ids = tf.reshape(fea_ids, shape=[-1, task_yaml['sparse_seq_len']])
        # [batch_size, seq len, dim]
        if use_gpu:
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[max_emb_size],
                ids=fea_ids,
                name="sparse_seq_embedding_lookup_%s" % feat)
            embedding = tf.math.reduce_sum(embedding, axis=1, keepdims=True)
        else:
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[max_emb_size],
                ids=fea_ids,
                reduce_axis=1,
                reduce_combiner='sum',
                reduce_keep_dims=True,
                name="sparse_seq_embedding_lookup_%s" % feat)
        # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
        if mode == "serving" and (feat in level0_feats):
            embedding = tf.tile(embedding, [batch_size, 1, 1])
        seq_feat2emb.append(embedding)
        sparse_seq_map[feat] = (
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + i * max_emb_size,
        sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + (i + 1) * max_emb_size)
        if feat in task_yaml['DCN_SEQ']:
            dcn_seq_feat_map[feat] = i

    sparse_seq_fc_input = tf.concat(seq_feat2emb,
                                    axis=1,
                                    name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))

    logging.info("the sparse_seq feat nums: {}".format(len(seq_feat2emb)))

    logging.info("the sparse_seq feat is: {}".format(conf_parser.feature_conf.sparse_seq_feat))

    return sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map

def get_sparse_seq_embedded_v1_4_csr(features, emb_variables, conf_parser, mode, back_list=[], use_gpu=False):
    task_yaml = conf_parser.task_yaml
    sparse_seq_map = collections.OrderedDict()
    dcn_seq_feat_map = collections.OrderedDict()

    feature_conf = conf_parser.feature_conf
    max_emb_size = max(task_yaml['afm_emb_size'])
    min_emb_size = min(task_yaml['afm_emb_size'])

    ## 获取线上的batch size
    # goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    # batch_size = tf.shape(features[goods_id_sparse_id])[0]
    batch_size = conf_parser.task_yaml['batch_size']

    sparse_max_size_len = len([x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list])
    sparse_min_size_len = len([x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list])

    logging.info('the max size len is {}'.format(sparse_max_size_len))
    logging.info('the min size len is {}'.format(sparse_min_size_len))

    # Sparse 序列特征
    task_yaml = conf_parser.task_yaml
    feature_yaml = conf_parser.feature_conf.feature_yaml
    seq_feat2emb = []
    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']
    seq_list = conf_parser.feature_conf.sparse_seq_feat
    seq_list = [x for x in seq_list if x not in back_list]

    for i, feat in enumerate(sorted(seq_list)):
        if use_gpu:
            embedding = ts.embedding_lookup(params=emb_variables[max_emb_size],ids=SimpleCSRFeature(features[f"{feat}{CSR_INDEX_POSTFIX}"],features[f"{feat}{CSR_OFFSET_POSTFIX}"]),reduce_combiner="sum")
            # 因为之前 reduce_keep_dims 是 True，所以这里还需要 reshape
            embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
        else:
            fea_ids = features[feat]
            if mode == "serving":
                fea_ids = tf.reshape(fea_ids, shape=[-1, task_yaml['sparse_seq_len']])
            embedding = ts.embedding_lookup_ops.embedding_lookup(params=emb_variables[max_emb_size],ids=fea_ids,
                                                                 reduce_axis=1,reduce_combiner='sum',reduce_keep_dims=True,
                                                                 name="sparse_seq_embedding_lookup_%s" % feat)
        # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
        if mode == "serving" and (feat in level0_feats):
            embedding = tf.tile(embedding, [batch_size, 1, 1])
        seq_feat2emb.append(embedding)
        sparse_seq_map[feat] = (sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + i * max_emb_size,sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + (i + 1) * max_emb_size)
        if feat in task_yaml['DCN_SEQ']:
            dcn_seq_feat_map[feat] = i

    sparse_seq_fc_input = tf.concat(seq_feat2emb,axis=1,name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))

    logging.info("the sparse_seq feat nums: {}".format(len(seq_feat2emb)))

    logging.info("the sparse_seq feat is: {}".format(conf_parser.feature_conf.sparse_seq_feat))

    return sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map


def get_sparse_seq_embedded_v3(features, emb_variables, conf_parser, mode, back_list=[]):
    task_yaml = conf_parser.task_yaml
    sparse_seq_map = collections.OrderedDict()
    dcn_seq_feat_map = collections.OrderedDict()

    upsert_feat_map = collections.OrderedDict()
    upsert_feat_dcn_map = collections.OrderedDict()

    upsert_seq_feat_part2_map = collections.OrderedDict()
    upsert_seq_feat_part2_dcn_map = collections.OrderedDict()
    upsert_seq_part2_emb = []

    upsert_seq_feat_part3_map = collections.OrderedDict()
    upsert_seq_feat_part3_dcn_map = collections.OrderedDict()
    upsert_seq_part3_emb = []

    feature_conf = conf_parser.feature_conf
    # 计算feat在mlp和dcn中的位置 用来计算feat_map
    max_emb_size = max(task_yaml['afm_emb_size'])  # afm的24dim
    min_emb_size = min(task_yaml['afm_emb_size'])  # afm的12dim
    sparse_max_size_len = len([x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list])  # afm的24dim对应的feats
    sparse_min_size_len = len([x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list])  # afm的12dim对应的feats
    sparse_seq_size_len = len([x for x in feature_conf.sparse_seq_feat if x not in back_list])  # sparse seq 特征对应的feats

    ## 获取线上的batch size
    # goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    # batch_size = tf.shape(features[goods_id_sparse_id])[0]
    batch_size = conf_parser.task_yaml['batch_size']

    logging.info('the max size len is {}'.format(sparse_max_size_len))
    logging.info('the min size len is {}'.format(sparse_min_size_len))
    logging.info('the sparse seq size len is {}'.format(sparse_seq_size_len))

    # Sparse 序列特征
    task_yaml = conf_parser.task_yaml
    feature_yaml = conf_parser.feature_conf.feature_yaml
    seq_feat2emb = []

    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']

    seq_list = conf_parser.feature_conf.sparse_seq_feat
    seq_list = [x for x in seq_list if x not in back_list]
    logging.info('seq_list {}'.format(seq_list))

    # 获取用到的大模型embdding_size
    lm_embedding_size = task_yaml['lm_emb_size']

    # 获取lm_feat_list中非序列特征的feat_name
    lm_feat_list = task_yaml['LM_SPU_KEY']
    lm_feat_list = [x for x in lm_feat_list if x not in back_list]
    logging.info("debug>>> lm_feat_list: {}".format(lm_feat_list))

    # 获取lm_feat_list中序列特征的feat_name
    lm_seq_feat_list = task_yaml['LM_SEQ']
    lm_seq_feat_list = [x for x in lm_seq_feat_list if x not in back_list]
    lm_seq_feat_list_len = len(lm_seq_feat_list)
    logging.info("debug>>> lm_seq_feat_list: {}".format(lm_seq_feat_list))
    lm_embedding = 0
    # 读取当前item的 大模型emb
    for i, feat in enumerate(lm_feat_list):
        fea_ids = features[feat]
        if mode == "serving":
            fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
        lm_embedding = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variables[lm_embedding_size],
            ids=fea_ids,
            name="lm_embedding_lookup_%s" % feat)
        upsert_feat_map[feat] = ((sparse_max_size_len + sparse_seq_size_len) * max_emb_size + sparse_min_size_len * min_emb_size + i * lm_embedding_size,
                                 (sparse_max_size_len + sparse_seq_size_len) * max_emb_size + sparse_min_size_len * min_emb_size + (i + 1) * lm_embedding_size)
        upsert_feat_dcn_map[feat] = i

    lm_emb_64 = tf.stop_gradient(lm_embedding)
    logging.info("debug>>> lm_emb_64_shape {}".format(lm_emb_64.shape))
    lm_emb_64_t50 = tf.tile(lm_emb_64, [1, 50, 1])
    logging.info("debug>>> lm_emb_64_t50_shape {}".format(lm_emb_64_t50.shape))

    lm_feat_idx = 0
    # 加载seq特征 如果有特征在lm_seq里面，那么会使用attw替代原有特征
    for i, feat in enumerate(sorted(seq_list)):

        # 逻辑:若特征在大模型attw命中的序列特征集合中，则使用attw对序列进行加权
        if feat in lm_seq_feat_list:

            # step1:逻辑:look up序列特征的大模型emb 去计算cos值
            if mode == "serving":
                # 逻辑:推理时将ids转化成csr格式的fea_ids
                fea_ids = SimpleCSRFeature(
                    features[f"{feat}{CSR_INDEX_POSTFIX}"],
                    features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                # 大模型的emb
                lm_embedding = ts.embedding_lookup(
                    params=emb_variables[lm_embedding_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_len'],
                    name="lm_seq_embedding_lookup_%s" % feat)
                if feat in level0_feats:
                    lm_embedding = tf.tile(lm_embedding, [batch_size, 1, 1])
                # 真实emb
                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_len'],
                    name="sparse_seq_embedding_lookup_%s" % feat)
                if feat in level0_feats:
                    embedding_real = tf.tile(embedding_real, [batch_size, 1, 1])
            else:
                # 逻辑:非推理时将ids回退成普通格式的fea_ids
                fea_ids = features[feat]

                lm_embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[lm_embedding_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_len'],
                    name="lm_seq_embedding_lookup_%s" % feat)
                # embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                #     params=emb_variables[max_emb_size],
                #     ids=fea_ids,
                #     padding_cols=task_yaml['sparse_seq_len'],
                #     name="sparse_seq_embedding_lookup_%s" % feat,
                #     ts=features['dense_ts'][0]
                # )
                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    padding_cols=task_yaml['sparse_seq_len'],
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
                # logging.info("i={},feat={},fea_ids={},lm_embedding={},embedding_real={}".format(i, feat, fea_ids, lm_embedding,embedding_real))
            lm_embedding = tf.stop_gradient(lm_embedding)

            # 逻辑:计算给定emb和emb序列之间的相似度,分桶转int64
            cos_round = tf.cast(tf.round(-tf.keras.losses.cosine_similarity(lm_emb_64_t50, lm_embedding, axis=-1) * 200), dtype=tf.int64)

            # step2:逻辑:用计算出来的分桶look up 一张1维的emb table 作为attw
            # embedding_cos = ts.embedding_lookup_ops.embedding_lookup(
            #     params=emb_variables[1],
            #     ids=cos_round,
            #     name="cos_seq_embedding_lookup_%s" % feat,
            #     ts=features['dense_ts'][0]
            # )
            embedding_cos = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[1],
                ids=cos_round,
                name="cos_seq_embedding_lookup_%s" % feat
            )
            cos_value = tf.tile(embedding_cos, [1, 1, max_emb_size])

            # step3:逻辑: 融合 计算attw之后的序列特征作为输出
            embedding = embedding_real * cos_value
            embedding = tf.math.reduce_sum(embedding, axis=1, keepdims=True)
            # logging.info("i={},feat={},cos_round={},embedding_cos={},cos_value={},embedding={}".format(i, feat, cos_round, embedding_cos, cos_value,embedding))

            # step4:逻辑: look up 24 维的emb特征直接做sum pooling 和max pooling
            # embedding_sim = ts.embedding_lookup_ops.embedding_lookup(
            #     params=emb_variables[max_emb_size],
            #     ids=cos_round,
            #     name="embedding_sim_lookup_%s" % feat,
            #     ts=features['dense_ts'][0]
            # )
            embedding_sim = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[max_emb_size],
                ids=cos_round,
                name="embedding_sim_lookup_%s" % feat
            )
            embedding_cos_sum = tf.math.reduce_sum(embedding_sim, axis=1, keepdims=True)
            embedding_cos_max = tf.math.reduce_max(embedding_sim, axis=1, keepdims=True)

            # 将part2特征收集起来
            upsert_seq_part2_emb.append(embedding_cos_sum)
            upsert_seq_feat_part2_map[feat] = ((sparse_max_size_len + sparse_seq_size_len) * max_emb_size + sparse_min_size_len * min_emb_size + lm_embedding_size + lm_feat_idx * max_emb_size,
                                               (sparse_max_size_len + sparse_seq_size_len) * max_emb_size + sparse_min_size_len * min_emb_size + lm_embedding_size + (lm_feat_idx + 1) * max_emb_size)

            upsert_seq_feat_part2_dcn_map[feat] = lm_feat_idx

            # 将part3特征收集起来
            upsert_seq_part3_emb.append(embedding_cos_max)
            upsert_seq_feat_part3_map[feat] = ((sparse_max_size_len + sparse_seq_size_len + lm_seq_feat_list_len) * max_emb_size + sparse_min_size_len * min_emb_size + lm_embedding_size + lm_feat_idx * max_emb_size,
                                               (sparse_max_size_len + sparse_seq_size_len + lm_seq_feat_list_len) * max_emb_size + sparse_min_size_len * min_emb_size + lm_embedding_size + (lm_feat_idx + 1) * max_emb_size)

            upsert_seq_feat_part3_dcn_map[feat] = lm_feat_idx
            lm_feat_idx = lm_feat_idx + 1

        # 逻辑:若特征不在大模型attw命中的序列特征集合中，直接lookup
        else:
            # 逻辑:推理时将ids转化成csr格式的fea_ids 区别于运用大模型结构的severing 这里直接使用ps内置的sum提速
            if mode == "serving":
                fea_ids = SimpleCSRFeature(features[f"{feat}{CSR_INDEX_POSTFIX}"],
                                           features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                embedding = ts.embedding_lookup(params=emb_variables[max_emb_size],
                                                ids=fea_ids,
                                                reduce_combiner="sum")
                # 因为之前 reduce_keep_dims 是 True，所以这里还需要 reshape
                embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
            else:
                fea_ids = features[feat]
                ## 在csr格式下，reduce_keep_dims=True这个参数不生效，所以这样执行后的embedding shape是(None,24)
                # embedding = ts.embedding_lookup_ops.embedding_lookup(
                #     params=emb_variables[max_emb_size],
                #     ids=fea_ids,
                #     reduce_axis=1,
                #     reduce_combiner='sum',
                #     reduce_keep_dims=True,
                #     name="sparse_seq_embedding_lookup_%s" % feat,
                #     ts=features['dense_ts'][0]
                # )
                embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    reduce_axis=1,
                    reduce_combiner='sum',
                    reduce_keep_dims=True,
                    name="sparse_seq_embedding_lookup_%s" % feat
                )
                embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                embedding = tf.tile(embedding, [batch_size, 1, 1])
        seq_feat2emb.append(embedding)
        sparse_seq_map[feat] = (sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + i * max_emb_size, sparse_max_size_len * max_emb_size + sparse_min_size_len * min_emb_size + (i + 1) * max_emb_size)
        if feat in task_yaml['DCN_SEQ']:
            dcn_seq_feat_map[feat] = i

    # logging.info("seq_feat2emb: {}".format(seq_feat2emb))
    sparse_seq_fc_input = tf.concat(seq_feat2emb,
                                    axis=1,
                                    name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))

    lm_p2_seq_fc_input = tf.concat(upsert_seq_part2_emb,
                                   axis=1,
                                   name='lm_p2_seq_fc_input')

    lm_p3_seq_fc_input = tf.concat(upsert_seq_part3_emb,
                                   axis=1,
                                   name='lm_p3_seq_fc_input')

    logging.info("the sparse_seq feat nums: {}".format(len(seq_feat2emb)))

    logging.info("the sparse_seq feat is: {}".format(conf_parser.feature_conf.sparse_seq_feat))

    return sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map, lm_emb_64, upsert_feat_map, upsert_feat_dcn_map, lm_p2_seq_fc_input, upsert_seq_feat_part2_map, upsert_seq_feat_part2_dcn_map, lm_p3_seq_fc_input, upsert_seq_feat_part3_map, upsert_seq_feat_part3_dcn_map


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


class WarmupHandle:
    """

    Warmup 数据生成器，该过程只需要加在 export 阶段。

    Examples:
    ```python
    # Prepare warmup requests
    warmup_requests_file = "warmup_requests.tfrd"
    assets_extra = {warmup_requests_file: warmup_requests_file}
    WarmupHandle(
      FLAGS.tfrecord_data,
      parse_fn,
      level0_feature_names,
      outs,
      out_path=warmup_requests_file,
      max_batch_size = 300).generate()

    ...
    tariner = ts.estimator.Estimator(model_fn=model_lib.model_fn)
    trainer.export_saved_model(
              serving_input_fn,
              export_dir=export_path,
              restore_dir=save_path,
              params=params,
              assets_extra=assets_extra,  // 加上 assets_extra 参数
              use_local_ps=False)

    ```

    """

    def __init__(self,
                 conf_parser,
                 tfrecord_dir,
                 parse_fn,
                 level0_feature_names,
                 output_labels,
                 out_path="warmup_requests.tfrd",
                 max_batch_size=300) -> None:
        """
        Args:
          tfrecord_dir: 训练数据路径
          parse_fn: 数据解析函数
          level0_feature_names: level 0 特征名列表
          output_labels: 模型输出标签列表
          out_path: warmup 数据路径，默认 "warmup_requests.tfrd"，不需要特别指定
          max_batch_size: 最大 batch_size, 默认 300，不需要特别指定

        Returns:
          `ts.distribute.PSServer` 对象
        """
        self.conf_parser = conf_parser
        self._tfrecord_dir = tfrecord_dir
        self._out_path = out_path
        self._parse_fn = parse_fn
        self._level0_feature_names = level0_feature_names
        self._output_labels = output_labels
        self._max_batch_size = max_batch_size

    def generate(self):
        samples = {}
        with tf.Graph().as_default():
            batch_size = tf.compat.v1.placeholder(shape=[], dtype=tf.int64)
            batch = self.__input_fn(batch_size)

            with tf.compat.v1.Session() as sess:
                for i in range(1, self._max_batch_size + 1):
                    samples[i] = sess.run(batch, feed_dict={batch_size: i})

        with tf.io.TFRecordWriter(self._out_path) as io:
            for batch_size in range(1, self._max_batch_size + 1):
                sample = samples[batch_size]
                request = self.__gen_thor_request(sample, self._output_labels)
                io.write(request.SerializeToString())

    def __input_fn(self, batch_size):
        dataset = tf.data.Dataset.list_files(self._tfrecord_dir)
        dataset = dataset.flat_map(
            lambda filename: tf.data.TFRecordDataset(filename, compression_type='GZIP'))

        dataset = dataset.map(lambda serialized: self._parse_fn(serialized, self.conf_parser))

        # dataset = dataset.map(self._parse_fn)
        iterator = tf.compat.v1.data.make_one_shot_iterator(dataset)
        batch = iterator.get_next()

        batch_res = {}
        for k, v in batch.items():
            if k in self._level0_feature_names:
                batch_res[k] = v
            else:
                batch_res[k] = tf.tile(tf.reshape(v, [1, -1]), [batch_size, 1])
        return batch_res

    def __gen_thor_request(self, inputs, outputs):

        def gen_tensor(tensor, dtype):
            tensor_proto = tensor_pb2.Tensor()
            if dtype == np.uint64:
                tensor_proto.dtype = tensor_pb2.DType.DTYPE_UINT64
            elif dtype == np.int64:
                tensor_proto.dtype = tensor_pb2.DType.DTYPE_INT64
            elif dtype == np.float32:
                tensor_proto.dtype = tensor_pb2.DType.DTYPE_FLOAT32
            elif dtype == np.int32:
                tensor_proto.dtype = tensor_pb2.DType.DTYPE_INT32
            else:
                assert 0, "Invalid dtype {}".format(tensor.dtype)
            for dim in tensor.shape:
                tensor_proto.shape.dims.append(dim)
            tensor_proto.data = tensor.tobytes()
            return tensor_proto

        request = service_pb2.InferenceRequest()
        for name, fea in inputs.items():
            # logging.info(f"name={name}, fea={fea}")
            fea = fea.flatten()
            request.inputs[name].CopyFrom(gen_tensor(fea, fea.dtype))

        request.outputs.extend(outputs)
        return request
