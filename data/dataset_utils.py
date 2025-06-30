#!/usr/bin/env python
# coding=utf-8
import tensorflow as tf
import tensorps_tf as ts
from absl import logging
def parse_fn(serialized, conf_parser):
    feat_params = conf_parser.feature_conf.feature_yaml
    labels = feat_params["labels"]

    features = {}
    attn_feature_list = conf_parser.task_yaml['attn_feature_list']
    sparse_seq_len = conf_parser.task_yaml['sparse_seq_len']
    sparse_seq_behavior_len = conf_parser.task_yaml['sparse_seq_behavior_len']
    dense_seq_len = conf_parser.task_yaml['dense_seq_len']
    for feats in list(conf_parser.feature_conf.sparse_feat.values()):
        for feat in feats:
            features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.int64, default_value=[0])

    for feat in conf_parser.feature_conf.sparse_seq_feat:
        #非csr方式
        # features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_len], dtype=tf.int64,default_value=[0] * sparse_seq_len)
        # features[feat] = tf.io.VarLenFeature(dtype=tf.int64)
        #20250630
        if feat in attn_feature_list:
            features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_behavior_len], dtype=tf.int64,default_value=[0] * sparse_seq_behavior_len)
        else:
            features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_len], dtype=tf.int64,default_value=[0] * sparse_seq_len)
    for feat in conf_parser.feature_conf.dense_feat:
        if(feat == 'dense_ts'):
            #如果是dense_ts，就用int64去接收，同时要修改成uint32（会杰让这样写的，没有尝试过不写会不会有bug）
            features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.int64, default_value=[0])
        else:
            features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.float32, default_value=[0])

    for feat in conf_parser.feature_conf.dense_seq_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[dense_seq_len], dtype=tf.float32,default_value=[0] * dense_seq_len)

    for label in labels:
        features[label] = tf.io.FixedLenFeature(shape=[1], dtype=tf.float32)

    features["logid"] = tf.io.FixedLenFeature(shape=[1], dtype=tf.string, default_value="")
    return tf.io.parse_example(serialized, features)
    # return ts.io.parse_thor_example(serialized, features)

def parse_fn_export_gpu(serialized, conf_parser):
    feat_params = conf_parser.feature_conf.feature_yaml

    labels = feat_params["labels"]

    features = {}
    sparse_seq_len = conf_parser.task_yaml['sparse_seq_len']
    dense_seq_len = conf_parser.task_yaml['dense_seq_len']
    for feats in list(conf_parser.feature_conf.sparse_feat.values()):
        for feat in feats:
            features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.int64, default_value=[0])

    for feat in conf_parser.feature_conf.sparse_seq_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_len], dtype=tf.int64,
                                               default_value=[0] * sparse_seq_len)

    for feat in conf_parser.feature_conf.dense_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.float32, default_value=[0])

    for feat in conf_parser.feature_conf.dense_seq_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[dense_seq_len], dtype=tf.float32,
                                               default_value=[0] * dense_seq_len)

    # for label in labels:
    #     features[label] = tf.io.FixedLenFeature(shape=[1], dtype=tf.float32)

    # features["logid"] = tf.io.FixedLenFeature(shape=[1], dtype=tf.string, default_value="")
    return tf.io.parse_example(serialized, features)

def input_fn(paths, conf_parser, dataset_key, old_version=False):
    batch_size = conf_parser.task_yaml['batch_size']
    dataset = ts.data.FileFeederDataset(paths, file_handle=dataset_key)
    dataset = dataset.flat_map(lambda filename: tf.data.TFRecordDataset(
        filename, compression_type="GZIP", buffer_size=100 * 1024 * 1024))
    dataset = dataset.prefetch(batch_size * 4)
    dataset = dataset.batch(batch_size)
    dataset = dataset.map(lambda serialized: parse_fn(serialized, conf_parser), num_parallel_calls=20)
    if old_version:
        return tf.compat.v1.data.make_one_shot_iterator(dataset).get_next()
    else:
        return dataset

def input_fn_mul_file(paths_list, conf_parser, dataset_key, old_version=False):
    batch_size = conf_parser.task_yaml['batch_size']
    logging.info("start input_fn_mul_file,paths_list is: {}".format(paths_list))
    dataset = ts.data.FileFeederDataset(paths_list)
    dataset = dataset.flat_map(lambda filename: tf.data.TFRecordDataset(filename, compression_type="GZIP", buffer_size=100 * 1024 * 1024))
    dataset = dataset.prefetch(batch_size * 4)
    dataset = dataset.batch(batch_size)
    dataset = dataset.map(lambda serialized: parse_fn(serialized, conf_parser), num_parallel_calls=20)
    if old_version:
        return tf.compat.v1.data.make_one_shot_iterator(dataset).get_next()
    else:
        return dataset

def input_fn_share(paths, conf_parser, old_version=False, num_epochs=1):
    batch_size = conf_parser.task_yaml['batch_size']
    data = tf.data.Dataset.list_files(paths, shuffle=False)
    prefetch_input_elements = None
    data = data.apply(tf.data.experimental.parallel_interleave(
        lambda filename: tf.data.TFRecordDataset(filename, compression_type='GZIP', buffer_size=batch_size * 10),
        sloppy=True,
        block_length=1, cycle_length=16, prefetch_input_elements=prefetch_input_elements))
    data = data.prefetch(buffer_size=batch_size * 10)
    data = data.repeat(num_epochs)
    data = data.map(lambda serialized: parse_fn(serialized, conf_parser), num_parallel_calls=16)
    data = data.batch(batch_size)
    return data


def input_fn_serving(conf_parser):
    features = {}
    for feat in conf_parser.feature_conf.sparse_seq_feat:
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feats in list(conf_parser.feature_conf.sparse_feat.values()):
        for feat in feats:
            features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feat in conf_parser.feature_conf.dense_feat:
        # if feat == 'qp_10050_element_cate3_max':
        #     features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
        # else:
        #     features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    for feat in conf_parser.feature_conf.dense_seq_feat:
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    return features

CSR_INDEX_POSTFIX = "_index"
CSR_OFFSET_POSTFIX = "_offset"

def input_fn_serving_4_csr(conf_parser):
    features = {}
    for feat in conf_parser.feature_conf.sparse_seq_feat:
        features[f"{feat}{CSR_INDEX_POSTFIX}"] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
        features[f"{feat}{CSR_OFFSET_POSTFIX}"] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feats in list(conf_parser.feature_conf.sparse_feat.values()):
        for feat in feats:
            features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feat in conf_parser.feature_conf.dense_feat:
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    for feat in conf_parser.feature_conf.dense_seq_feat:
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    return features

def parse_fn_lm(serialized):
    feature_description = {
        'hashid': tf.io.FixedLenFeature([1], tf.int64),
        'dense_seq_lm64_emb': tf.io.FixedLenFeature([64], tf.float32),
    }
    return tf.io.parse_example(serialized, feature_description)


def upsert_fn_lm(paths):
    batch_size = 2048
    dataset = ts.data.FileFeederDataset(paths)
    dataset = dataset.flat_map(lambda filename: tf.data.TFRecordDataset(
        filename, compression_type="GZIP", buffer_size=100 * 1024 * 1024))
    dataset = dataset.prefetch(batch_size * 4)
    dataset = dataset.map(lambda serialized: parse_fn_lm(serialized), num_parallel_calls=20)
    dataset = dataset.batch(batch_size)
    return dataset
