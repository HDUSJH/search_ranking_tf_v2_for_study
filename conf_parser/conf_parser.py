import logging
import os
import sys

import yaml

from conf_parser.feature_conf import FeatureConfig
from utils.constants import Constants


class ConfParser:
    def __init__(self, args):
        base_path = os.path.dirname(os.path.dirname(__file__))
        task_sub_dir = '/config/tasks/'
        feat_sub_dir = '/config/features/'
        with open(base_path + task_sub_dir + args.task_conf, "r") as io:
            self.task_yaml = yaml.load(io, Loader=yaml.FullLoader)
        with open(base_path + feat_sub_dir + args.feature_conf, "r") as io:
            self.feature_conf = FeatureConfig(yaml.load(io, Loader=yaml.FullLoader), self.task_yaml)

        self.model_fn = self.get_class(args.model_fn, 'model_fn', 'models')
        self.tower2label_name = self.get_tower2label()
        self.args = args
        self.save_dthm = None
        self.train_ts = None

    def get_class(self, file_name, class_name, dirs):
        base_path = os.path.dirname(os.path.dirname(__file__))
        logging.info('debug>>> base_path: {}'.format(base_path))
        sys.path.insert(1, base_path + '/' + dirs)
        module = __import__(file_name)
        func = getattr(module, class_name)
        return func

    def get_tower2label(self):
        if self.task_yaml['label_version'] == 'v1':
            tower2label_name = Constants.TOWER2LABEL_NEW
        elif self.task_yaml['label_version'] == 'rough':
            tower2label_name = Constants.TOWER2LABEL_ROUGH
        elif self.task_yaml['label_version'] == 'unified':
            tower2label_name = Constants.TOWER2LABEL_UNIFIED
        else:
            tower2label_name = Constants.TOWER2LABEL
        return tower2label_name
