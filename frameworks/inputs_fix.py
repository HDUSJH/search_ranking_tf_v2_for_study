import tensorflow as tf
import tensorps_tf as ts
from absl import logging
import collections
import numpy as np
from ai_platform.idls.thor import service_pb2, tensor_pb2
from tensorps_tf.python.types.csr import SimpleCSRFeature

CSR_INDEX_POSTFIX = "_index"
CSR_OFFSET_POSTFIX = "_offset"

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

            if idx == 0:
                max_fe_map[feat] = (i * embedding_size, (i + 1) * embedding_size)
                if feat in task_yaml['DCN_SEQ']:
                    dcn_feat_map[feat] = i

            if idx == 1:
                min_fe_map[feat] = (feat_list_len[0] * max_emb_size + i * embedding_size,
                                    feat_list_len[0] * max_emb_size + (i + 1) * embedding_size)
                # if feat in task_yaml['DCN_SEQ']:
                #     dcn_feat_map[feat] = i

        sparse_fc_input = tf.concat(feat2emb, axis=1,
                                    name='sparse_dim{}_fc_inputs'.format(embedding_size))
        sparse_fc_inputs.append(sparse_fc_input)

    logging.info("the sparse_24 and sparse_12 feat nums: {} {}".format(len(max_fe_map), len(min_fe_map)))
    return sparse_fc_inputs, max_fe_map, min_fe_map, dcn_feat_map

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
    seq_feat2emb = []

    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']
    seq_list = conf_parser.feature_conf.sparse_seq_feat
    seq_list = [x for x in seq_list if x not in back_list]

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
        if use_gpu:
            embedding = ts.embedding_lookup(params=emb_variables[max_emb_size],
                                            ids=SimpleCSRFeature(
                                                features[f"{feat}{CSR_INDEX_POSTFIX}"],
                                                features[f"{feat}{CSR_OFFSET_POSTFIX}"]),
                                            reduce_combiner="sum")
            # 因为之前 reduce_keep_dims 是 True，所以这里还需要 reshape
            embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
        else:
            fea_ids = features[feat]
            if mode == "serving":
                fea_ids = tf.reshape(fea_ids, shape=[-1, task_yaml['sparse_seq_len']])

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

#get_sparse_seq_embedded_v2版本 自动支持csr版本 只支持gpu版本
def get_sparse_seq_embedded_v2(features, emb_variables, conf_parser, mode, back_list = []):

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
    #计算feat在mlp和dcn中的位置 用来计算feat_map
    max_emb_size = max(task_yaml['afm_emb_size'])  #afm的24dim
    min_emb_size = min(task_yaml['afm_emb_size'])  #afm的12dim
    sparse_max_size_len = len([x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list]) #afm的24dim对应的feats
    sparse_min_size_len = len([x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list]) #afm的12dim对应的feats
    sparse_seq_size_len = len([x for x in feature_conf.sparse_seq_feat[max_emb_size] if x not in back_list]) #sparse seq 特征对应的feats

    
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

    #获取用到的大模型embdding_size
    lm_embedding_size = task_yaml['lm_emb_size']

    #获取lm_feat_list中非序列特征的feat_name
    lm_feat_list = task_yaml['LM_SPU_KEY']
    lm_feat_list = [x for x in lm_feat_list if x not in back_list]
    logging.info("debug>>> lm_feat_list: {}".format(lm_feat_list))

    #获取lm_feat_list中序列特征的feat_name
    lm_seq_feat_list = task_yaml['LM_SEQ']
    lm_seq_feat_list = [x for x in lm_seq_feat_list if x not in back_list]
    lm_seq_feat_list_len = len(lm_seq_feat_list)
    logging.info("debug>>> lm_seq_feat_list: {}".format(lm_seq_feat_list))

    #读取当前item的 大模型emb 
    for i, feat in enumerate(lm_feat_list):
        fea_ids = features[feat]
        if mode == "serving":
            fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
        lm_embedding = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variables[lm_embedding_size],
            ids=fea_ids,
            name="lm_embedding_lookup_%s" % feat)
        upsert_feat_map[feat] = ((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+i*lm_embedding_size, 
                         (sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+(i+1)*lm_embedding_size)
        upsert_feat_dcn_map[feat] = i
        
    lm_emb_64 = tf.stop_gradient(lm_embedding)
    logging.info("debug>>> lm_emb_64_shape {}".format(lm_emb_64.shape))
    lm_emb_64_t50 = tf.tile(lm_emb_64,[1, 50, 1])
    logging.info("debug>>> lm_emb_64_t50_shape {}".format(lm_emb_64_t50.shape))

    lm_feat_idx = 0
    #加载seq特征 如果有特征在lm_seq里面，那么会使用attw替代原有特征
    for i, feat in enumerate(sorted(seq_list)):
        # 逻辑:推理时将ids转化成csr格式的fea_ids
        if mode == "serving":
            fea_ids = SimpleCSRFeature(
                                        features[f"{feat}{CSR_INDEX_POSTFIX}"],
                                        features[f"{feat}{CSR_OFFSET_POSTFIX}"])
        else:
            fea_ids = features[feat]
        
        #逻辑:若特征在大模型attw命中的序列特征集合中，则使用attw对序列进行加权
        if feat in lm_seq_feat_list:
            #step1:逻辑:look up序列特征的大模型emb 去计算cos值
            if mode == "serving":
                lm_embedding = ts.embedding_lookup(
                    params=emb_variables[lm_embedding_size],
                    ids=fea_ids,
                    padding_cols = task_yaml['sparse_seq_len'],
                    name="lm_seq_embedding_lookup_%s" % feat)
            else:
                lm_embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[lm_embedding_size],
                    ids=fea_ids,
                    name="lm_seq_embedding_lookup_%s" % feat)
            lm_embedding= tf.stop_gradient(lm_embedding)


            #逻辑:计算给定emb和emb序列之间的相似度,分桶转int64
            cos_round = tf.cast(tf.round(-tf.keras.losses.cosine_similarity(lm_emb_64_t50, lm_embedding, axis=-1)*200),dtype=tf.uint64 if mode !="serving" else tf.int64) 

            #step2:逻辑:用计算出来的分桶look up 一张1维的emb table 作为attw
            embedding_cos = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[1],
                ids=cos_round,
                name="cos_seq_embedding_lookup_%s" % feat)
            cos_value = tf.tile(embedding_cos,[1,1,max_emb_size])

            #step3:逻辑: look up 正常的emb table 取出对应的序列特征
            embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[max_emb_size],
                ids=fea_ids,
                name="sparse_seq_embedding_lookup_%s" % feat)

            #step4:逻辑: 融合 计算attw之后的序列特征作为输出
            embedding = embedding_real * cos_value
            embedding = tf.math.reduce_sum(embedding, axis=1, keepdims=True)

            #step5:逻辑: look up 24 维的emb特征直接做sum pooling 和max pooling
            embedding_sim = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[max_emb_size],
                ids=cos_round,
                name="embedding_sim_lookup_%s" % feat)
            embedding_cos_sum = tf.math.reduce_sum(embedding_sim, axis=1, keepdims=True)
            embedding_cos_max = tf.math.reduce_max(embedding_sim, axis=1, keepdims=True)

            # 将part2特征收集起来
            upsert_seq_part2_emb.append(embedding_cos_sum)
            upsert_seq_feat_part2_map[feat] = ((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+i*max_emb_size, 
                            (sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+(i+1)*max_emb_size)

            upsert_seq_feat_part2_dcn_map[feat] = lm_feat_idx
            lm_feat_idx = lm_feat_idx+1

            #将part3特征收集起来
            upsert_seq_part3_emb.append(embedding_cos_max)
            upsert_seq_feat_part3_map[feat] = ((sparse_max_size_len+sparse_seq_size_len+lm_seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+i*max_emb_size, 
                            (sparse_max_size_len+sparse_seq_size_len+lm_seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+(i+1)*max_emb_size)

            upsert_seq_feat_part3_dcn_map[feat] = lm_feat_idx
            lm_feat_idx = lm_feat_idx+1

        #逻辑:若特征不在大模型attw命中的序列特征集合中，正在lookup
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
        sparse_seq_map[feat] = (sparse_max_size_len*max_emb_size+sparse_min_size_len*min_emb_size+i*max_emb_size, sparse_max_size_len*max_emb_size+sparse_min_size_len*min_emb_size+(i+1)*max_emb_size)
        if feat in task_yaml['DCN_SEQ']:
            dcn_seq_feat_map[feat] = i
        
        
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
    
    return sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map,lm_emb_64,upsert_feat_map,upsert_feat_dcn_map,lm_p2_seq_fc_input,upsert_seq_feat_part2_map,upsert_seq_feat_part2_dcn_map,lm_p3_seq_fc_input,upsert_seq_feat_part3_map,upsert_seq_feat_part3_dcn_map

def get_sparse_seq_embedded_v3(features, emb_variables, conf_parser, mode, back_list = []):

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
    #计算feat在mlp和dcn中的位置 用来计算feat_map
    logging.info('the feature_conf.sparse_seq_feat is {}'.format(feature_conf.sparse_seq_feat))
    max_emb_size = max(task_yaml['afm_emb_size'])  #afm的24dim
    min_emb_size = min(task_yaml['afm_emb_size'])  #afm的12dim
    sparse_max_size_len = len([x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list]) #afm的24dim对应的feats
    sparse_min_size_len = len([x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list]) #afm的12dim对应的feats
    sparse_seq_size_len = len([x for x in feature_conf.sparse_seq_feat if x not in back_list]) #sparse seq 特征对应的feats

    
    ## 获取线上的batch size
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    batch_size = tf.shape(features[goods_id_sparse_id])[0]
    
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

    #获取用到的大模型embdding_size
    lm_embedding_size = task_yaml['lm_emb_size']

    #获取lm_feat_list中非序列特征的feat_name
    lm_feat_list = task_yaml['LM_SPU_KEY']
    lm_feat_list = [x for x in lm_feat_list if x not in back_list]
    logging.info("debug>>> lm_feat_list: {}".format(lm_feat_list))

    #获取lm_feat_list中序列特征的feat_name
    lm_seq_feat_list = task_yaml['LM_SEQ']
    lm_seq_feat_list = [x for x in lm_seq_feat_list if x not in back_list]
    lm_seq_feat_list_len = len(lm_seq_feat_list)
    logging.info("debug>>> lm_seq_feat_list: {}".format(lm_seq_feat_list))

    #读取当前item的 大模型emb 
    for i, feat in enumerate(lm_feat_list):
        fea_ids = features[feat]
        if mode == "serving":
            fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
        lm_embedding = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variables[lm_embedding_size],
            ids=fea_ids,
            name="lm_embedding_lookup_%s" % feat)
        logging.info('lm sparse begin is {}'.format((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+i*lm_embedding_size))
        logging.info('lm sparse_max_size_len begin is {}'.format(sparse_max_size_len))
        logging.info('lm sparse_seq_size_len begin is {}'.format(sparse_seq_size_len))
        logging.info('lm max_emb_size begin is {}'.format(max_emb_size))
        logging.info('lm sparse_min_size_len begin is {}'.format(sparse_min_size_len))
        logging.info('lm min_emb_size begin is {}'.format(min_emb_size))
        logging.info('lm i begin is {}'.format(i))
        logging.info('lm lm_embedding_size begin is {}'.format(lm_embedding_size))
        logging.info('lm sparse end is {}'.format((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+(i+1)*lm_embedding_size))
        upsert_feat_map[feat] = ((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+i*lm_embedding_size, 
                         (sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+(i+1)*lm_embedding_size)
        upsert_feat_dcn_map[feat] = i
        
    lm_emb_64 = tf.stop_gradient(lm_embedding)
    logging.info("debug>>> lm_emb_64_shape {}".format(lm_emb_64.shape))
    lm_emb_64_t50 = tf.tile(lm_emb_64,[1, 50, 1])
    logging.info("debug>>> lm_emb_64_t50_shape {}".format(lm_emb_64_t50.shape))

    lm_feat_idx = 0
    #加载seq特征 如果有特征在lm_seq里面，那么会使用attw替代原有特征
    for i, feat in enumerate(sorted(seq_list)):
        
        #逻辑:若特征在大模型attw命中的序列特征集合中，则使用attw对序列进行加权
        if feat in lm_seq_feat_list:

            #step1:逻辑:look up序列特征的大模型emb 去计算cos值
            if mode == "serving":
                # 逻辑:推理时将ids转化成csr格式的fea_ids
                fea_ids = SimpleCSRFeature(
                                            features[f"{feat}{CSR_INDEX_POSTFIX}"],
                                            features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                #大模型的emb
                lm_embedding = ts.embedding_lookup(
                    params=emb_variables[lm_embedding_size],
                    ids=fea_ids,
                    padding_cols = task_yaml['sparse_seq_len'],
                    name="lm_seq_embedding_lookup_%s" % feat)
                if feat in level0_feats:
                    lm_embedding = tf.tile(lm_embedding, [batch_size, 1, 1])
                #真实emb
                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    padding_cols = task_yaml['sparse_seq_len'],
                    name="sparse_seq_embedding_lookup_%s" % feat)
                if feat in level0_feats:
                    embedding_real = tf.tile(embedding_real, [batch_size, 1, 1])
            else:
                # 逻辑:非推理时将ids回退成普通格式的fea_ids
                fea_ids = features[feat]
                lm_embedding = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[lm_embedding_size],
                    ids=fea_ids,
                    name="lm_seq_embedding_lookup_%s" % feat)
                embedding_real = ts.embedding_lookup_ops.embedding_lookup(
                    params=emb_variables[max_emb_size],
                    ids=fea_ids,
                    name="sparse_seq_embedding_lookup_%s" % feat)
            lm_embedding= tf.stop_gradient(lm_embedding)


            #逻辑:计算给定emb和emb序列之间的相似度,分桶转int64
            cos_round = tf.cast(tf.round(-tf.keras.losses.cosine_similarity(lm_emb_64_t50, lm_embedding, axis=-1)*200),dtype=tf.int64) 

            #step2:逻辑:用计算出来的分桶look up 一张1维的emb table 作为attw
            embedding_cos = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[1],
                ids=cos_round,
                name="cos_seq_embedding_lookup_%s" % feat)
            cos_value = tf.tile(embedding_cos,[1,1,max_emb_size])

            #step3:逻辑: 融合 计算attw之后的序列特征作为输出
            embedding = embedding_real * cos_value
            embedding = tf.math.reduce_sum(embedding, axis=1, keepdims=True)

            #step4:逻辑: look up 24 维的emb特征直接做sum pooling 和max pooling
            embedding_sim = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[max_emb_size],
                ids=cos_round,
                name="embedding_sim_lookup_%s" % feat)
            embedding_cos_sum = tf.math.reduce_sum(embedding_sim, axis=1, keepdims=True)
            embedding_cos_max = tf.math.reduce_max(embedding_sim, axis=1, keepdims=True)

            # 将part2特征收集起来
            upsert_seq_part2_emb.append(embedding_cos_sum)
            logging.info('lm p2 begin is {}'.format((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+lm_feat_idx*max_emb_size))
            # logging.info('lm sparse_max_size_len begin is {}'.format(sparse_max_size_len))
            # logging.info('lm sparse_seq_size_len begin is {}'.format(sparse_seq_size_len))
            # logging.info('lm max_emb_size begin is {}'.format(max_emb_size))
            # logging.info('lm sparse_min_size_len begin is {}'.format(sparse_min_size_len))
            # logging.info('lm min_emb_size begin is {}'.format(min_emb_size))
            # logging.info('lm i begin is {}'.format(i))
            # logging.info('lm lm_embedding_size begin is {}'.format(lm_embedding_size))
            logging.info('lm p2 end is {}'.format((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+(lm_feat_idx+1)*max_emb_size))
            upsert_seq_feat_part2_map[feat] = ((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+lm_feat_idx*max_emb_size, 
                            (sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+(lm_feat_idx+1)*max_emb_size)

            upsert_seq_feat_part2_dcn_map[feat] = lm_feat_idx

            #将part3特征收集起来
            upsert_seq_part3_emb.append(embedding_cos_max)
            logging.info('lm p3 begin is {}'.format((sparse_max_size_len+sparse_seq_size_len+lm_seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+lm_feat_idx*max_emb_size))
            logging.info('lm p3 end is {}'.format((sparse_max_size_len+sparse_seq_size_len+lm_seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+(lm_feat_idx+1)*max_emb_size))
            upsert_seq_feat_part3_map[feat] = ((sparse_max_size_len+sparse_seq_size_len+lm_seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+lm_feat_idx*max_emb_size, 
                            (sparse_max_size_len+sparse_seq_size_len+lm_seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+lm_embedding_size+(lm_feat_idx+1)*max_emb_size)

            upsert_seq_feat_part3_dcn_map[feat] = lm_feat_idx
            lm_feat_idx = lm_feat_idx+1

        #逻辑:若特征不在大模型attw命中的序列特征集合中，直接lookup
        else:
            # 逻辑:推理时将ids转化成csr格式的fea_ids 区别于运用大模型结构的severing 这里直接使用ps内置的sum提速
            if mode == "serving":
                fea_ids = SimpleCSRFeature(
                                            features[f"{feat}{CSR_INDEX_POSTFIX}"],
                                            features[f"{feat}{CSR_OFFSET_POSTFIX}"])
                embedding = ts.embedding_lookup(params=emb_variables[max_emb_size],
                                            ids=fea_ids,
                                            reduce_combiner="sum")
                # 因为之前 reduce_keep_dims 是 True，所以这里还需要 reshape
                embedding = tf.reshape(embedding, [-1, 1, max_emb_size])
            else:
                fea_ids = features[feat]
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
    
    return sparse_seq_fc_input, sparse_seq_map, dcn_seq_feat_map,lm_emb_64,upsert_feat_map,upsert_feat_dcn_map,lm_p2_seq_fc_input,upsert_seq_feat_part2_map,upsert_seq_feat_part2_dcn_map,lm_p3_seq_fc_input,upsert_seq_feat_part3_map,upsert_seq_feat_part3_dcn_map



def get_upsert_embedded_v22_csr(features, emb_variables, conf_parser, mode, back_list = [],use_gpu = True):
    
    #需要输出的各个结果
    upsert_feat_map = collections.OrderedDict()
    upsert_feat_dcn_map = collections.OrderedDict()
    
    upsert_seq_feat_map = collections.OrderedDict()
    upsert_seq_feat_dcn_map = collections.OrderedDict()
    upsert_seq_emb = []

    upsert_seq_feat_part2_map = collections.OrderedDict()
    upsert_seq_feat_part2_dcn_map = collections.OrderedDict()
    upsert_seq_part2_emb = []

    upsert_seq_feat_part3_map = collections.OrderedDict()
    upsert_seq_feat_part3_dcn_map = collections.OrderedDict()
    upsert_seq_part3_emb = []


    task_yaml = conf_parser.task_yaml
    feature_conf = conf_parser.feature_conf
    
    #计算feat在mlp和dcn中的位置 用来计算feat_map
    max_emb_size = max(task_yaml['afm_emb_size'])  #afm的24dim
    min_emb_size = min(task_yaml['afm_emb_size'])  #afm的12dim
    sparse_max_size_len = len([x for x in feature_conf.sparse_feat[max_emb_size] if x not in back_list]) #afm的24dim对应的feats
    sparse_min_size_len = len([x for x in feature_conf.sparse_feat[min_emb_size] if x not in back_list]) #afm的12dim对应的feats
    sparse_seq_size_len = len([x for x in feature_conf.sparse_seq_feat[max_emb_size] if x not in back_list]) #sparse seq 特征对应的feats

    ##获取用到的embdding_table
    lm_embedding_size = task_yaml['lm_emb_size']
    emb_variable = emb_variables[lm_embedding_size]

    ## 获取线上的batch size
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    batch_size = tf.shape(features[goods_id_sparse_id])[0]

    #获取feat_list中非序列特征的feat_name
    feat_list = ['sparse_602']
    feat_list = [x for x in feat_list if x not in back_list]
    feat_list = sorted(feat_list)
    feat_list_len = len(feat_list)
    logging.info("debug>>> feat_list: {}".format(feat_list))

    #获取feat_list中序列特征的feat_name
    seq_feat_list = task_yaml['LM_SEQ']
    seq_feat_list = [x for x in seq_feat_list if x not in back_list]
    seq_feat_list_len = len(feat_list)
    logging.info("debug>>> feat_list: {}".format(feat_list))


    #emb_look_up 获取feat_list中每一个feat_name对应的feat_emb 获取sparse特征
    for i, feat in enumerate(feat_list):
        fea_ids = features[feat]
        if mode == "serving":
            fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
        embedding = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variable,
            ids=fea_ids,
            name="lm_embedding_lookup_%s" % feat)
        upsert_feat_map[feat] = ((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+i*lm_embedding_size, 
                         (sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+(i+1)*lm_embedding_size)
        upsert_feat_dcn_map[feat] = i

    lm_emb_64 = tf.stop_gradient(embedding)
    logging.info("debug>>> lm_emb_64_shape {}".format(lm_emb_64.shape))
    lm_emb_64_t50 = tf.tile(lm_emb_64,[1, 50, 1])
    logging.info("debug>>> lm_emb_64_t50_shape {}".format(lm_emb_64_t50.shape))

    #load 序列特征
    for i, feat in enumerate(sorted(seq_feat_list)):
        # 逻辑:推理时将ids转化成csr格式的fea_ids
        if mode == "serving":
            fea_ids = SimpleCSRFeature(
                                        features[f"{feat}{CSR_INDEX_POSTFIX}"],
                                        features[f"{feat}{CSR_OFFSET_POSTFIX}"])
            #大模型emb
            embedding = ts.embedding_lookup(
                    params=emb_variables[lm_embedding_size],
                    ids=fea_ids,
                    padding_cols = task_yaml['sparse_seq_len'],
                    name="lm_seq_embedding_lookup_%s" % feat)
            embedding= tf.stop_gradient(embedding)

            #真实emb 这里name
            embedding_real = ts.embedding_lookup(
            params=emb_variables[max_emb_size],
            ids=fea_ids,
            padding_cols = task_yaml['sparse_seq_len'],
            name="lm_seq_embedding_lookup_%s" % feat)
        else:
            fea_ids = features[feat]
            #大模型emb
            embedding = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variable,
            ids=fea_ids,
            name="lm_seq_embedding_lookup_%s" % feat)
            embedding= tf.stop_gradient(embedding)
            #真实emb
            embedding_real = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variables[max_emb_size],
            ids=fea_ids,
            name="lm_seq_embedding_lookup_%s" % feat)

        # embedding_real=tf.compat.v1.Print(embedding_real,[embedding],message='embedding:',summarize=64)
        logging.info("debug>>>before reduce sum lm_seq_emb_64_shape {}".format(embedding.shape))
        cos_round = tf.cast(tf.round(-tf.keras.losses.cosine_similarity(lm_emb_64_t50, embedding, axis=-1)*200),dtype=tf.uint64 if mode !="serving" else tf.int64)                          #计算给定emb和emb序列之间的相似度,分桶转int64
        logging.info("debug>>>cos_no_clip {}".format(cos_round.shape))

        #利用新算的emb进行分桶emb 这里不进行stop梯度
        dim_feat_emb_size = 1
        embedding_cos = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variables[dim_feat_emb_size],
            ids=cos_round,
            name="cos_seq_embedding_lookup_%s" % feat)
        logging.info("debug>>>embedding_cos {}".format(embedding_cos.shape))

        #embedding_cos_p2是直接的sum_pooling特征 不接attw
        embedding_cos_p2 = ts.embedding_lookup_ops.embedding_lookup(
            params=emb_variables[max_emb_size],
            ids=cos_round,
            name="cos_seq_p2_embedding_lookup_%s" % feat)
        logging.info("debug>>>embedding_cos_p2 {}".format(embedding_cos_p2.shape))
        embedding_cos_sum = tf.math.reduce_sum(embedding_cos_p2, axis=1, keepdims=True)
        embedding_cos_max = tf.math.reduce_max(embedding_cos_p2, axis=1, keepdims=True)

        #利用一维emb去做attw
        cos_value = tf.tile(embedding_cos,[1,1,max_emb_size])
        embedding = embedding_real * cos_value
        embedding = tf.math.reduce_sum(embedding, axis=1, keepdims=True)
        # embedding=tf.compat.v1.Print(embedding,[embedding_cos],message='embedding_cos:',summarize=64)

        # 导出推理图，对 level 0 特征先做 embedding_lookup 再 tf.tile
        #将part1特征（attw）收集起来
        upsert_seq_emb.append(embedding)
        upsert_seq_feat_map[feat] = ((sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+feat_list_len*lm_embedding_size+i*max_emb_size, 
                         (sparse_max_size_len+sparse_seq_size_len)*max_emb_size+sparse_min_size_len*min_emb_size+feat_list_len*lm_embedding_size+(i+1)*max_emb_size)

        upsert_seq_feat_dcn_map[feat] = i

        # 将part2特征收集起来
        upsert_seq_part2_emb.append(embedding_cos_sum)
        upsert_seq_feat_part2_map[feat] = ((sparse_max_size_len+sparse_seq_size_len+seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+feat_list_len*lm_embedding_size+i*max_emb_size, 
                         (sparse_max_size_len+sparse_seq_size_len+seq_feat_list_len)*max_emb_size+sparse_min_size_len*min_emb_size+feat_list_len*lm_embedding_size+(i+1)*max_emb_size)

        upsert_seq_feat_part2_dcn_map[feat] = i

        #将part3特征收集起来
        upsert_seq_part3_emb.append(embedding_cos_max)
        upsert_seq_feat_part3_map[feat] = ((sparse_max_size_len+sparse_seq_size_len+seq_feat_list_len*2)*max_emb_size+sparse_min_size_len*min_emb_size+feat_list_len*lm_embedding_size+i*max_emb_size, 
                         (sparse_max_size_len+sparse_seq_size_len+seq_feat_list_len*2)*max_emb_size+sparse_min_size_len*min_emb_size+feat_list_len*lm_embedding_size+(i+1)*max_emb_size)

        upsert_seq_feat_part3_dcn_map[feat] = i

    lm_seq_fc_input = tf.concat(upsert_seq_emb,
                                    axis=1,
                                    name='lm_seq_fc_inputs')
    
    lm_p2_seq_fc_input = tf.concat(upsert_seq_part2_emb,
                                    axis=1,
                                    name='lm_p2_seq_fc_input')
    
    lm_p3_seq_fc_input = tf.concat(upsert_seq_part3_emb,
                                    axis=1,
                                    name='lm_p3_seq_fc_input')
    
    logging.info("the lm_seq feat nums: {}".format(len(upsert_seq_emb)))
    
    logging.info("the lm_seq feat is: {}".format(seq_feat_list))
    
    return lm_emb_64,upsert_feat_map,upsert_feat_dcn_map,lm_seq_fc_input,upsert_seq_feat_map,upsert_seq_feat_dcn_map,lm_p2_seq_fc_input,upsert_seq_feat_part2_map,upsert_seq_feat_part2_dcn_map,lm_p3_seq_fc_input,upsert_seq_feat_part3_map,upsert_seq_feat_part3_dcn_map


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

