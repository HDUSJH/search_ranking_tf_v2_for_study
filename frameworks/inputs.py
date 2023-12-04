import tensorflow as tf
import tensorps_tf as ts
from absl import logging
import collections

def get_sparse_embedded( features, emb_variables, conf_parser, mode, back_list = []):
    max_fe_map = collections.OrderedDict()
    min_fe_map = collections.OrderedDict()
    
    feat_list_len = []
    
    task_yaml = conf_parser.task_yaml
    feature_conf = conf_parser.feature_conf
    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']
    sparse_fc_inputs = []

    ## 获取线上的batch size
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    batch_size = tf.shape(features[goods_id_sparse_id])[0]

    max_emb_size = max(task_yaml['afm_emb_size'])

    for idx, embedding_size in enumerate(task_yaml['afm_emb_size']):
        if embedding_size not in emb_variables or embedding_size not in feature_conf.sparse_feat:
            continue
        emb_variable = emb_variables[embedding_size]
        feat_list = feature_conf.sparse_feat[embedding_size]
        
        feat_list = [x for x in feat_list if x not in back_list]
        
        feat_list = sorted(feat_list)
        
        feat_list_len.append(len(feat_list))
        
        logging.info("debug>>> feat_list: {}".format(feat_list))
        feat2emb = []
        for i, feat in enumerate(feat_list):
            fea_ids = features[feat]
            if mode == "serving":
                fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variable,
                ids=fea_ids,
                name="sparse_embedding_lookup_%s" % feat)
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                embedding = tf.tile(embedding, [batch_size, 1, 1])
            feat2emb.append(embedding)
            
            if idx==0:
                max_fe_map[feat] = (i*embedding_size, (i+1)*embedding_size)
                
            if idx==1:
                min_fe_map[feat] = (feat_list_len[0]*max_emb_size+i*embedding_size, feat_list_len[0]*max_emb_size+(i+1)*embedding_size)

        sparse_fc_input = tf.concat(feat2emb, axis=1,
                                    name='sparse_dim{}_fc_inputs'.format(embedding_size))
        sparse_fc_inputs.append(sparse_fc_input)
        
    logging.info("the sparse_24 and sparse_12 feat nums: {} {}".format(len(max_fe_map), len(min_fe_map)))
    return sparse_fc_inputs, max_fe_map, min_fe_map


def get_sparse_embedded_test( features, emb_variables, conf_parser, mode, back_list = []):
    max_fe_map = collections.OrderedDict()
    min_fe_map = collections.OrderedDict()
    
    feat_list_len = []
    
    ## 获取线上的batch size
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    batch_size = tf.shape(features[goods_id_sparse_id])[0]

    task_yaml = conf_parser.task_yaml
    feature_conf = conf_parser.feature_conf
    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']
    sparse_fc_inputs = []

    max_emb_size = max(task_yaml['afm_emb_size'])

    for idx, embedding_size in enumerate(task_yaml['afm_emb_size']):
        if embedding_size not in emb_variables or embedding_size not in feature_conf.sparse_feat:
            continue
        emb_variable = emb_variables[embedding_size]
        feat_list = feature_conf.sparse_feat[embedding_size]
        
        feat_list = [x for x in feat_list if x not in back_list]
        
        feat_list = sorted(feat_list)
        
        feat_list_len.append(len(feat_list))
        
        logging.info("debug>>> feat_list: {}".format(feat_list))
        feat2emb = []
        
        back_list = ['sparse_3100', 'sparse_3101', 'sparse_3102', 'sparse_3103',
                    'sparse_3104', 'sparse_3105', 'sparse_3106', 'sparse_3107', 'sparse_3108',
                    'sparse_3109', 'sparse_3110', 'sparse_3111', 'sparse_3112', 'sparse_3114', 'sparse_3115'
                    ]
        
        for i, feat in enumerate(feat_list):
            
                
            fea_ids = features[feat]
            
            if feat in back_list:
                fea_ids = 1
            if mode == "serving":
                fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variable,
                ids=fea_ids,
                name="sparse_embedding_lookup_%s" % feat)
            # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
            if mode == "serving" and (feat in level0_feats):
                embedding = tf.tile(embedding, [batch_size, 1, 1])
            feat2emb.append(embedding)
            
            if idx==0:
                max_fe_map[feat] = (i*embedding_size, (i+1)*embedding_size)
                
            if idx==1:
                min_fe_map[feat] = (feat_list_len[0]*max_emb_size+i*embedding_size, feat_list_len[0]*max_emb_size+(i+1)*embedding_size)

        sparse_fc_input = tf.concat(feat2emb, axis=1,
                                    name='sparse_dim{}_fc_inputs'.format(embedding_size))
        sparse_fc_inputs.append(sparse_fc_input)
        
    logging.info("the sparse_24 and sparse_12 feat nums: {} {}".format(len(max_fe_map), len(min_fe_map)))
    return sparse_fc_inputs, max_fe_map, min_fe_map





def get_sparse_seq_embedded( features, emb_variables, conf_parser, mode, back_list = []):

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
        sparse_seq_map[feat] = (sparse_max_size_len*max_emb_size+sparse_min_size_len*min_emb_size+i*max_emb_size, sparse_max_size_len*max_emb_size+sparse_min_size_len*min_emb_size+(i+1)*max_emb_size)
        
    sparse_seq_fc_input = tf.concat(seq_feat2emb,
                                    axis=1,
                                    name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))
    
    logging.info("debug>>> ------ sparse_seq_fc_input_shape:{} -------".format(sparse_seq_fc_input.shape))
    
    logging.info("the sparse_seq feat nums: {}".format(len(seq_feat2emb)))
    
    logging.info("the sparse_seq feat is: {}".format(conf_parser.feature_conf.sparse_seq_feat))
    
    return sparse_seq_fc_input, sparse_seq_map


def get_sparse_seq_embedded_v1( features, emb_variables, conf_parser, mode, back_list = []):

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
        sparse_seq_map[feat] = (sparse_max_size_len*max_emb_size+sparse_min_size_len*min_emb_size+i*max_emb_size, sparse_max_size_len*max_emb_size+sparse_min_size_len*min_emb_size+(i+1)*max_emb_size)
        if feat in task_yaml['DCN_SEQ']:
            dcn_seq_feat_map[feat] = i
        
    logging.info("debug>>> ------ seq_feat2emb:{} -------".format(seq_feat2emb))
    logging.info("debug>>> ------ seq_feat2emb[0]:{} -------".format(seq_feat2emb[0].shape))
                 
    
    sparse_seq_fc_input = tf.concat(seq_feat2emb,
                                    axis=1,
                                    name='sparse_seq_dim{}_fc_inputs'.format(max_emb_size))
    
    logging.info("debug>>> ------ sparse_seq_fc_input_shape:{} -------".format(sparse_seq_fc_input.shape))
    
    logging.info("the sparse_seq feat nums: {}".format(len(seq_feat2emb)))
    
    logging.info("the sparse_seq feat is: {}".format(seq_list))
    
    return sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map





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
