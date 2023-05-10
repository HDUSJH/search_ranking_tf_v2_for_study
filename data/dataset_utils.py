#!/usr/bin/env python
# coding=utf-8

import tensorflow as tf
import tensorps_tf as ts


def parse_fn(serialized, conf_parser):
    feat_params = conf_parser.feature_conf.feature_yaml
    level0_feat_params = feat_params.get("level_0", {})
    level1_feat_params = feat_params.get("level_1", {})
    level0_sparse_feat = level0_feat_params.get("sparse", [])
    level1_sparse_feat = level1_feat_params.get("sparse", [])
    level0_sparse_seq_feat = level0_feat_params.get("sparse_seq", [])
    level1_sparse_seq_feat = level1_feat_params.get("sparse_seq", [])
    level0_dense_feat = level0_feat_params.get("dense", [])
    level1_dense_feat = level1_feat_params.get("dense", [])
    level0_dense_seq_feat = level0_feat_params.get("dense_seq", [])
    level1_dense_seq_feat = level1_feat_params.get("dense_seq", [])
    labels = feat_params["labels"]

    features = {}
    sparse_seq_len = conf_parser.task_yaml['sparse_seq_len']
    for feat in level0_sparse_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.int64, default_value=[0])
    for feat in level1_sparse_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.int64, default_value=[0])
    for feat in level0_sparse_seq_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_len], dtype=tf.int64,
                                               default_value=[0] * sparse_seq_len)
    for feat in level1_sparse_seq_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_len], dtype=tf.int64,
                                               default_value=[0] * sparse_seq_len)
    for feat in level0_dense_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.float32, default_value=[0])
    for feat in level1_dense_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[1], dtype=tf.float32, default_value=[0])
    for feat in level0_dense_seq_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_len], dtype=tf.float32,
                                               default_value=[0] * sparse_seq_len)
    for feat in level1_dense_seq_feat:
        features[feat] = tf.io.FixedLenFeature(shape=[sparse_seq_len], dtype=tf.float32,
                                               default_value=[0] * sparse_seq_len)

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
    feat_params = conf_parser.feature_conf.feature_yaml
    level0_feat_params = feat_params.get("level_0", {})
    level1_feat_params = feat_params.get("level_1", {})
    level0_sparse_feat = level0_feat_params.get("sparse", [])
    level1_sparse_feat = level1_feat_params.get("sparse", [])
    level0_sparse_seq_feat = level0_feat_params.get("sparse_seq", [])
    level1_sparse_seq_feat = level1_feat_params.get("sparse_seq", [])
    level0_dense_feat = level0_feat_params.get("dense", [])
    level1_dense_feat = level1_feat_params.get("dense", [])
    level0_dense_seq_feat = level0_feat_params.get("dense_seq", [])
    level1_dense_seq_feat = level1_feat_params.get("dense_seq", [])

    features = {}
    for feat in (level0_sparse_seq_feat + level1_sparse_seq_feat):
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feat in (level0_sparse_feat + level1_sparse_feat):
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.int64)
    for feat in (level0_dense_feat + level1_dense_feat):
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    for feat in (level0_dense_seq_feat + level1_dense_seq_feat):
        features[feat] = tf.compat.v1.placeholder(shape=[None], dtype=tf.float32)
    return features
