#!/usr/bin/env python
# coding=utf-8

import tensorflow as tf
import tensorps_tf as ts


def parse_fn(serialized, conf_parser):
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

    for label in labels:
        features[label] = tf.io.FixedLenFeature(shape=[1], dtype=tf.float32)

    features["logid"] = tf.io.FixedLenFeature(shape=[1], dtype=tf.string, default_value="")
    return tf.io.parse_example(serialized, features)


def input_fn(paths, conf_parser, old_version=False):
    batch_size = conf_parser.task_yaml['batch_size']
    dataset = ts.data.FileFeederDataset(paths)
    dataset = dataset.flat_map(lambda filename: tf.data.TFRecordDataset(
        filename, compression_type="GZIP", buffer_size=100 * 1024 * 1024))
    dataset = dataset.prefetch(batch_size * 4)
    dataset = dataset.map(lambda serialized: parse_fn(serialized, conf_parser), num_parallel_calls=20)
    dataset = dataset.batch(batch_size)
    if old_version:
        return tf.compat.v1.data.make_one_shot_iterator(dataset).get_next()
    else:
        return dataset


def input_fn_serving(conf_parser):
    features = {}
    for feat in conf_parser.feature_conf.sparse_seq_feat:
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feats in list(conf_parser.feature_conf.sparse_feat.values()):
        for feat in feats:
            features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feat in conf_parser.feature_conf.dense_feat:
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    for feat in conf_parser.feature_conf.dense_seq_feat:
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    return features
