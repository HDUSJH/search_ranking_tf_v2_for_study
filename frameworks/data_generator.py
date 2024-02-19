from enum import Enum
import os
import tensorflow as tf
import random
import numpy as np
from frameworks.feature_config import CSR_INDEX_POSTFIX, FeatureConfig, CSR_OFFSET_POSTFIX
from frameworks.thor_helper import ThorFeature, ThorData, ThorHelper
from ai_platform.idls.thor.tensor_pb2 import DTYPE_FLOAT32, DTYPE_INT64

#####################################################################
#  FeatureGenerator
#####################################################################
class FeatureGenerator:
  RNG = np.random.default_rng()
  TYPE_MAP = {
      tf.int64: np.int64,
      tf.uint64: np.uint64,
      tf.float32: np.float32,
  }

  @classmethod
  def __get_first_random(cls, start, end, n, max_stride=None):
    if max_stride is None:
      max_stride = end - start
    start_limit = max(start, end - n * max_stride)
    end_limit = min(start + max_stride, end)

    return random.randint(start_limit, end_limit)

  @classmethod
  def random_feature(cls,
                     shape,
                     dtype,
                     zero_ratio=0.0,
                     minval=None,
                     maxval=None):
    if minval is None:
      minval = dtype.limits[0]
    if maxval is None:
      maxval = dtype.limits[1]

    dtype = cls.TYPE_MAP[dtype]

    if len(shape) == 1:
      raw, dim = 1, shape[0]
    elif len(shape) == 2:
      raw, dim = shape[0], shape[1]
    else:
      raise ValueError(f"shape dim must be 0 or 1, but get {shape}")

    if dtype in [np.int64, np.uint64]:
      if dim > 1 and zero_ratio != 0.0:
        zero_dim = int(dim * zero_ratio)

        ids_tmp = cls.RNG.integers(low=minval,
                                   high=maxval,
                                   size=[raw, dim - zero_dim],
                                   dtype=dtype)
        zero = np.zeros(shape=[raw, zero_dim], dtype=dtype)
        ids = np.reshape(np.concatenate([ids_tmp, zero], axis=1), [raw * dim])
      else:
        ids_tmp = cls.RNG.integers(low=minval,
                                   high=maxval,
                                   size=[raw * dim],
                                   dtype=dtype)
        ids = np.where(
            np.less(ids_tmp, int(minval + (maxval - minval) * zero_ratio)),
            np.zeros(shape=[raw * dim], dtype=dtype), ids_tmp)
      return ids.tolist()
    elif dtype == np.float32:
      return cls.RNG.standard_normal(size=[raw * dim], dtype=dtype).tolist()
    else:
      raise ValueError("Invalid dtype {}".format(dtype))

  @classmethod
  def random_csr(cls,
                 key_num,
                 item_num,
                 dtype=tf.int64,
                 minval=None,
                 maxval=None,
                 max_stride=None):
    if dtype not in [tf.int64, tf.uint64]:
      raise ValueError("Invalid dtype {}".format(dtype))

    key = cls.random_feature([key_num], dtype, minval=minval, maxval=maxval)

    offset = [0]
    start, end = 0, key_num
    x = start
    for i in range(item_num - 1):
      x = cls.__get_first_random(x,
                                 end,
                                 item_num - 1 - i,
                                 max_stride=max_stride)
      offset.append(x)
    offset.append(key_num)
    return key, offset

  @classmethod
  def random_label(cls, shape):
    return cls.RNG.integers(low=0, high=2, size=shape,
                            dtype=np.int32).astype(np.float32).tolist()

  @classmethod
  def csr2sparse(cls, key, offset, padding_num):
    if isinstance(key, tf.Tensor):
      key = key.numpy()
    if isinstance(key, np.ndarray):
      key = key.tolist()
    if isinstance(offset, tf.Tensor):
      offset = offset.numpy()
    if isinstance(offset, np.ndarray):
      offset = offset.tolist()
    res = []
    for i in range(1, len(offset)):
      tmp = key[offset[i - 1]:offset[i]][:padding_num]
      if len(tmp) < padding_num:
        tmp.extend([0] * (padding_num - len(tmp)))
      res.extend(tmp)
    return res

  @classmethod
  def sparse2csr(cls, sparse, item_num):
    if isinstance(sparse, tf.Tensor):
      sparse = sparse.numpy()
    if isinstance(sparse, np.ndarray):
      sparse = sparse.tolist()
    key = []
    offset = [0]
    stride = int(len(sparse) / item_num)

    def rstrip_zero(x):
      zero_num = 0
      for i in x[::-1]:
        if i == 0:
          zero_num += 1
        else:
          break
      return x[:len(x) - zero_num]

    for i in range(item_num):
      tmp = rstrip_zero(sparse[i * stride:(i + 1) * stride])
      key.extend(tmp)
      offset.append(len(key))
    return key, offset


#####################################################################
#  ExampleGenerator
#####################################################################
class ExampleGenerator:
  FEATURE_INTERVAL = 500

  @classmethod
  def gen_all_data(cls,
                   features: FeatureConfig,
                   labels=None,
                   item_num=1,
                   zero_ratio=0.0):
    feature_index = 0
    sparse_features = {}
    for feat in features.level_0.all_sparse_features:
      sparse_features[feat.name] = FeatureGenerator.random_feature(
          [feat.dim],
          feat.dtype,
          zero_ratio=zero_ratio,
          minval=feature_index * cls.FEATURE_INTERVAL,
          maxval=(feature_index + 1) * cls.FEATURE_INTERVAL)
      feature_index += 1
    for feat in features.level_1.all_sparse_features:
      sparse_features[feat.name] = FeatureGenerator.random_feature(
          [item_num, feat.dim],
          feat.dtype,
          zero_ratio=zero_ratio,
          minval=feature_index * cls.FEATURE_INTERVAL,
          maxval=(feature_index + 1) * cls.FEATURE_INTERVAL)
      feature_index += 1

    dense_features = {}
    for feat in features.level_0.all_dense_features:
      dense_features[feat.name] = FeatureGenerator.random_feature([feat.dim],
                                                                  feat.dtype,
                                                                  minval=0,
                                                                  maxval=100)
    for feat in features.level_1.all_dense_features:
      dense_features[feat.name] = FeatureGenerator.random_feature(
          [item_num, feat.dim], feat.dtype, minval=0, maxval=100)

    csr_features = {}
    for feat in features.level_0.csr:
      key, offset = FeatureGenerator.random_csr(
          key_num=20,
          item_num=1,
          dtype=tf.uint64,
          minval=feature_index * cls.FEATURE_INTERVAL,
          maxval=(feature_index + 1) * cls.FEATURE_INTERVAL)
      feature_index += 1
      csr_features[f"{feat.name}{CSR_INDEX_POSTFIX}"] = key
      csr_features[f"{feat.name}{CSR_OFFSET_POSTFIX}"] = offset
    for feat in features.level_1.csr:
      key, offset = FeatureGenerator.random_csr(
          key_num=5 * item_num,
          item_num=item_num,
          dtype=tf.uint64,
          minval=feature_index * cls.FEATURE_INTERVAL,
          maxval=(feature_index + 1) * cls.FEATURE_INTERVAL)
      feature_index += 1
      csr_features[f"{feat.name}{CSR_INDEX_POSTFIX}"] = key
      csr_features[f"{feat.name}{CSR_OFFSET_POSTFIX}"] = offset

    for feat in features.entity_list.sparse:
      # 用于训练数据，不考虑 item_size 大小
      sparse_features[feat.name] = FeatureGenerator.random_feature(
          [feat.dim],
          feat.dtype,
          zero_ratio=zero_ratio,
          minval=feature_index * cls.FEATURE_INTERVAL,
          maxval=(feature_index + 1) * cls.FEATURE_INTERVAL)
      feature_index += 1
    for feat in features.entity_list.sparse_seq:
      # 用于生产 warmup 数据，和训练数据中 sparse 一一对应
      sparse_features[feat.name] = FeatureGenerator.random_feature(
          [item_num, feat.dim],
          feat.dtype,
          zero_ratio=zero_ratio,
          minval=feature_index * cls.FEATURE_INTERVAL,
          maxval=(feature_index + 1) * cls.FEATURE_INTERVAL)
      feature_index += 1
    for feat in features.entity_list.csr:
      # 用于生产 warmup 数据，和训练数据中 sparse 一一对应
      key, offset = FeatureGenerator.random_csr(
          key_num=(feat.dim - 1) * item_num,
          item_num=item_num,
          dtype=tf.uint64,
          minval=feature_index * cls.FEATURE_INTERVAL,
          maxval=(feature_index + 1) * cls.FEATURE_INTERVAL)
      feature_index += 1
      csr_features[f"{feat.name}{CSR_INDEX_POSTFIX}"] = key
      csr_features[f"{feat.name}{CSR_OFFSET_POSTFIX}"] = offset

    label_features = {}
    if labels is None:
      labels = []
    for label in labels:
      label_features[label] = FeatureGenerator.random_label([item_num])

    return sparse_features, dense_features, csr_features, label_features

  @classmethod
  def TFExample(
      cls,
      sparse_features={},
      dense_features={},
      csr_features={},
      label_features={},
      serialize=True,
  ):
    features = {}
    for name, feat in {**sparse_features, **csr_features}.items():
      features[name] = tf.train.Feature(int64_list=tf.train.Int64List(
          value=feat))
    for name, feat in dense_features.items():
      features[name] = tf.train.Feature(float_list=tf.train.FloatList(
          value=feat))
    for name, feat in label_features.items():
      features[name] = tf.train.Feature(float_list=tf.train.FloatList(
          value=feat))

    example_proto = tf.train.Example(features=tf.train.Features(
        feature=features))
    if serialize:
      return example_proto.SerializeToString()
    return example_proto

  @classmethod
  def ThorExample(cls,
                  sparse_features={},
                  dense_features={},
                  csr_features={},
                  label_features={},
                  serialize=True):
    thor_data = ThorData()
    for name, feat in {**sparse_features, **csr_features}.items():
      thor_data.sparse_feature[name] = ThorFeature(feat, DTYPE_INT64)
    for name, feat in dense_features.items():
      thor_data.dense_feature[name] = ThorFeature(feat, DTYPE_FLOAT32)
    for label, feat in label_features.items():
      thor_data.label[label] = ThorFeature(feat, DTYPE_FLOAT32)

    return ThorHelper.new_example(thor_data, serialize=serialize)

  @classmethod
  def ThorRequest(cls,
                  sparse_features={},
                  dense_features={},
                  csr_features={},
                  outputs=[],
                  serialize=False):
    thor_data = ThorData()
    for name, feat in {**sparse_features, **csr_features}.items():
      thor_data.sparse_feature[name] = ThorFeature(feat, DTYPE_INT64)
    for name, feat in dense_features.items():
      thor_data.dense_feature[name] = ThorFeature(feat, DTYPE_FLOAT32)
    thor_data.outputs.extend(outputs)

    return ThorHelper.new_request(thor_data, serialize=serialize)

  @classmethod
  def KafkaExample(cls, config: FeatureConfig, item_num=1):
    pass


#####################################################################
#  TfrecordGenerator
#####################################################################
class ExampleType(Enum):
  TFExample = 0
  ThorExample = 1


class TfrecordGenerator:

  @classmethod
  def generate(cls,
               output_path: str,
               config: FeatureConfig,
               type: ExampleType,
               item_num: int,
               example_num: int,
               labels: None,
               zero_ratio=0.0):
    if not os.path.exists(output_path):
      os.makedirs(output_path)
    if type == ExampleType.TFExample:
      for i in range(example_num):
        if i % 10000 == 0:
          f = os.path.join(output_path, f"part-{int(i // 10000)}")
          print(f"write {f}...")
          io = tf.io.TFRecordWriter(f)
        sparse_tensors, dense_tensors, csr_tensors, _ = ExampleGenerator.gen_all_data(
            config, labels=labels, item_num=item_num, zero_ratio=zero_ratio)
        io.write(
            ExampleGenerator.TFExample(sparse_tensors, dense_tensors,
                                       csr_tensors))
    elif type == ExampleType.ThorExample:
      for i in range(example_num):
        if i % 10000 == 0:
          f = os.path.join(output_path, f"part-{int(i // 10000)}")
          print(f"write {f}...")
          io = tf.io.TFRecordWriter(f)
        sparse_tensors, dense_tensors, csr_tensors, _ = ExampleGenerator.gen_all_data(
            config, labels=labels, item_num=item_num, zero_ratio=zero_ratio)
        io.write(
            ExampleGenerator.ThorExample(sparse_tensors, dense_tensors,
                                         csr_tensors))
    else:
      raise TypeError(
          "type must be `ExampleType.TFExample` or `ExampleType.ThorExample`, but get `{}`"
          .format(type))
