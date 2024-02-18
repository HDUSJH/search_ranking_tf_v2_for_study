from typing import List
import yaml
from dataclasses import dataclass, field
import tensorflow as tf

CSR_INDEX_POSTFIX = "_index"
CSR_OFFSET_POSTFIX = "_offset"

@dataclass
class Feature:
  name: str = field(default=None)
  dim: int = field(default=None)
  dtype: tf.DType = field(default=None)


@dataclass
class LevelFeature:
  sparse: List[Feature] = field(default_factory=list)
  sparse_seq: List[Feature] = field(default_factory=list)
  dense: List[Feature] = field(default_factory=list)
  dense_seq: List[Feature] = field(default_factory=list)
  csr: List[Feature] = field(default_factory=list)

  @property
  def all_features(self) -> List[Feature]:
    return self.sparse + self.sparse_seq + self.dense + self.dense_seq + self.csr

  @property
  def all_sparse_features(self) -> List[Feature]:
    return self.sparse + self.sparse_seq

  @property
  def all_dense_features(self) -> List[Feature]:
    return self.dense + self.dense_seq

  @property
  def sparse_name(self) -> List[str]:
    return [f.name for f in self.sparse]

  @property
  def sparse_seq_name(self) -> List[str]:
    return [f.name for f in self.sparse_seq]

  @property
  def dense_name(self) -> List[str]:
    return [f.name for f in self.dense]

  @property
  def dense_seq_name(self) -> List[str]:
    return [f.name for f in self.dense_seq]

  @property
  def csr_name(self) -> List[str]:
    res = []
    for f in self.csr:
      res.extend([f"{f.name}{CSR_INDEX_POSTFIX}", f"{f.name}{CSR_OFFSET_POSTFIX}"])
    return res

  def all_feature_name(self, exclude_csr=False) -> List[str]:
    res = [f.name for f in self.sparse] + [f.name for f in self.dense] + [
        f.name for f in self.sparse_seq
    ] + [f.name for f in self.dense_seq]
    return res if exclude_csr else res + [f.name for f in self.csr]


def load_yaml(path):
  with open(path, "r") as io:
    feature_config = yaml.safe_load(io)
  return feature_config


@dataclass
class FeatureConfig:
  labels: List[str] = field(default_factory=list)
  level_0: LevelFeature = field(default=LevelFeature())
  level_1: LevelFeature = field(default=LevelFeature())
  entity_list: LevelFeature = field(default=LevelFeature())

  @classmethod
  def parse_old(cls, path, separator=":", default_seq_len=50):
    data = load_yaml(path)
    feat_conf = FeatureConfig()
    feat_conf.labels.extend(data["labels"])

    def parse_feat(name, default_dim=None):
      res = name.rsplit(separator, 1)
      if len(res) == 2 and res[1].isdigit():
        dim = int(res[1])
        name = name if separator == "_" else res[0]  # hard code
      else:
        dim = default_dim
      return name, dim

    def parse_level(feat_conf_level: LevelFeature, data_level):
      if data_level:
        feat_conf_level.sparse = [
            Feature(parse_feat(name, 1)[0], 1, tf.int64)
            for name in data_level.get("sparse", [])
        ]
        feat_conf_level.sparse_seq = [
            Feature(*parse_feat(name, default_seq_len), tf.int64)
            for name in data_level.get("sparse_seq", [])
        ]
        feat_conf_level.dense = [
            Feature(parse_feat(name, 1)[0], 1, tf.float32)
            for name in data_level.get("dense", [])
        ]
        feat_conf_level.dense_seq = [
            Feature(*parse_feat(name, default_seq_len), tf.float32)
            for name in data_level.get("dense_seq", [])
        ]
        feat_conf_level.csr = [
            Feature(*parse_feat(name, None))
            for name in data_level.get("csr", [])
        ]

    parse_level(feat_conf.level_0, data.get("level_0", {}))
    parse_level(feat_conf.level_1, data.get("level_1", {}))
    return feat_conf

  @classmethod
  def parse_new(cls, path):
    data = load_yaml(path)
    feat_conf = FeatureConfig()
    feat_conf.labels.extend(data["labels"])

    def parse_level(feat_conf_level: LevelFeature, data_level):
      if data_level:
        feat_conf_level.sparse = [
            Feature(f["name"], f["dim"], tf.int64)
            for f in data_level.get("sparse", [])
        ]
        feat_conf_level.sparse_seq = [
            Feature(f["name"], f["dim"], tf.int64)
            for f in data_level.get("sparse_seq", [])
        ]
        feat_conf_level.dense = [
            Feature(f["name"], f["dim"], tf.float32)
            for f in data_level.get("dense", [])
        ]
        feat_conf_level.dense_seq = [
            Feature(f["name"], f["dim"], tf.float32)
            for f in data_level.get("dense_seq", [])
        ]
        feat_conf_level.csr = [
            Feature(f["name"], None, None) for f in data_level.get("csr", [])
        ]

    parse_level(feat_conf.level_0, data.get("level_0", {}))
    parse_level(feat_conf.level_1, data.get("level_1", {}))
    return feat_conf

  @property
  def all_features(self) -> List[Feature]:
    return self.level_0.all_features + self.level_1.all_features + self.entity_list.all_features

  @property
  def all_sparse_features(self) -> List[Feature]:
    return self.level_0.all_sparse_features + self.level_1.all_sparse_features + self.entity_list.all_sparse_features

  @property
  def all_dense_features(self) -> List[Feature]:
    return self.level_0.all_dense_features + self.level_1.all_dense_features + self.entity_list.all_dense_features

  @property
  def all_csr_features(self) -> List[Feature]:
    return self.level_0.csr + self.level_1.csr + self.entity_list.csr

  @property
  def level0_feature_name(self) -> List[str]:
    return self.level_0.all_feature_name()

  @property
  def level1_feature_name(self) -> List[str]:
    return self.level_1.all_feature_name()

  @property
  def fixed_level0_feature_name(self) -> List[str]:
    return self.level_0.all_feature_name(exclude_csr=True)

  @property
  def fixed_level1_feature_name(self) -> List[str]:
    return self.level_1.all_feature_name(exclude_csr=True)
