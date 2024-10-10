#!/usr/bin/env python
# coding=utf-8
import logging


class FeatureConfig:
    def __init__(self, feature_yaml, task_yaml):
        self.feature_yaml = feature_yaml
        self.task_yaml = task_yaml
        self.feature_type_dict = dict()
        self.feature_type_dict['uid'] = ['sparse_1']
        self.feature_type_dict['goods_id'] = ['sparse_601']
        self.feature_type_dict['spu_id'] = ['sparse_602']
        self.feature_type_dict['query_id'] = ['sparse_101']

        self.dense_seq_feat = None
        self.dense_feat = None
        self.sparse_seq_feat = None
        self.sparse_feat = {}
        self.get_features()

    def get_features(self):
        # 特征包括 level_0 和 level_1 ，导出推理图需要将 level_0 特征 tf.tile batch_size

        level0_feat_params = self.feature_yaml.get("level_0", {})
        level1_feat_params = self.feature_yaml.get("level_1", {})

        level0_sparse_feat = level0_feat_params.get("sparse", [])
        level1_sparse_feat = level1_feat_params.get("sparse", [])
        level0_sparse_seq_feat = level0_feat_params.get("sparse_seq", [])
        level1_sparse_seq_feat = level1_feat_params.get("sparse_seq", [])
        level0_dense_feat = level0_feat_params.get("dense", [])
        level1_dense_feat = level1_feat_params.get("dense", [])
        level0_dense_seq_feat = level0_feat_params.get("dense_seq", [])
        #20241010
        # level0_dense_seq_feat = [f.split(':')[0] for f in level0_dense_seq_feat]
        level1_dense_seq_feat = level1_feat_params.get("dense_seq", [])
        level1_dense_seq_feat = [f.split(':')[0] for f in level1_dense_seq_feat]

        level0_sparse_feat_split = [feat.split(':')[0] for feat in level0_sparse_feat]
        self.feature_type_dict['level0_feats'] = set(level0_sparse_feat_split + level0_sparse_seq_feat + level0_dense_feat + level0_dense_seq_feat)

        raw_sparse_feature_set = set(level0_sparse_feat + level1_sparse_feat)
        for embedding_size in self.task_yaml['afm_emb_size']:
            feat_list = []
            for fea in (level0_sparse_feat + level1_sparse_feat):
                fea_embed_size = fea.split(':')
                assert len(fea_embed_size) == 2
                if fea_embed_size[1] == str(embedding_size):
                    feat_list.append(fea_embed_size[0])
                    raw_sparse_feature_set.remove(fea)
            if len(feat_list) != 0:
                self.sparse_feat[embedding_size] = feat_list
        if len(raw_sparse_feature_set) != 0:
            logging.error("raw_sparse_feature_set left: {}".format(raw_sparse_feature_set))
        assert len(raw_sparse_feature_set) == 0
        self.sparse_seq_feat = level0_sparse_seq_feat + level1_sparse_seq_feat
        self.dense_feat = level0_dense_feat + level1_dense_feat
        self.dense_seq_feat = level0_dense_seq_feat + level1_dense_seq_feat
