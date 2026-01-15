#!/usr/bin/env python
# coding=utf-8
# query_rt

import heapq,random
import os
import time
from datetime import timedelta, datetime

import tensorflow as tf
import tensorps_tf as ts
from absl import logging
import os
import re
from data import dataset_utils
from utils.constants import Constants
from utils.hdfs import hdfs_exist, hdfs_ls, hdfs_rm, hdfs_put, remove_invalid_dir, hdfs_mkdir, run_cmd
from utils.constants import Constants
from utils.date_utils import parse_to_ts
from tensorps_tf.python.training import distributed_utils
import pyarrow as pa
from frameworks.feature_config import FeatureConfig
from frameworks.warmup import WarmupHandle
import requests


class BaseFramework:
    def __init__(self, conf_parser) -> None:
        """
        Initializes the class instance with the given configuration parser object.

        Args:
        - conf_parser: a configuration parser object.

        Returns:
        - None

        Attributes:
        - conf_parser: the configuration parser object.
        - task_yaml: the task configuration.
        - args: the command-line arguments.
        - start_date: the start date.
        - end_date: the end date.
        - save_dthm: save directory path.
        - checkpoint_path: the path to the model checkpoint.
        - saved_model_path: the path to the saved model.
        - save_dir: the save directory path.
        - date_arr: array of dates.
        - restore_dthm: the restore directory path.
        - task_restore_dir: the task restore directory path.
        - warmup_dthm: the warmup directory path.
        """

        self.conf_parser = conf_parser

        self.task_yaml = conf_parser.task_yaml
        self.model_fn = conf_parser.model_fn
        self.args = conf_parser.args
        self.start_date = datetime.strptime(conf_parser.args.start_date, "%Y%m%d")
        self.end_date = datetime.strptime(conf_parser.args.end_date, "%Y%m%d")

        self.save_dthm = None

        self.checkpoint_path = self.task_yaml["model_dir"]
        self.saved_model_path = self.task_yaml["export_path"]
        self.warmup_path = None

        self.save_dir = None

        self.task_restore_dir = None
        self.restore_dthm = None
        if self.args.restore_path != '':
            assert hdfs_exist(self.args.restore_path)
            self.task_restore_dir = self.args.restore_path
        elif self.args.warmup_path != '':
            assert hdfs_exist(self.args.warmup_path)
            logging.info("warmup_path: {}".format(self.args.warmup_path))
            self.warmup_part = self.args.warmup_part
            self.warmup_path = self.args.warmup_path
        elif self.args.restore_dthm != '':
            if self.args.dt != '':
                logging.info("self.args.dt {}".format(self.args.dt))
                if self.args.task_steps == "upsert":
                    last_restore_date = (datetime.strptime(self.args.dt, '%Y%m%d')).strftime('%Y%m%d')
                else:
                    last_restore_date = (datetime.strptime(self.args.dt, '%Y%m%d') + timedelta(days=-1)).strftime(
                        '%Y%m%d')

                logging.info("debug>>>>> last_restore_date is {}".format(last_restore_date))

                self.restore_dthm = self.args.restore_dthm.format(last_restore_date).split('_')[
                                        0] + '_' + last_restore_date

                logging.info("debug>>>>> self.restore_dthm is {}".format(self.restore_dthm))

                self.start_date = datetime.strptime(conf_parser.args.dt, "%Y%m%d")
                self.end_date = datetime.strptime(conf_parser.args.dt, "%Y%m%d")

            else:
                self.restore_dthm = self.args.restore_dthm
            if self.args.task_steps != 'export':
                self.task_restore_dir = self.get_restore_dir(self.restore_dthm)
            else:
                self.task_restore_dir = None

        self.skip_days = [x for x in conf_parser.args.skip_dt.split('|')] if conf_parser.args.skip_dt else []
        logging.info("skip_days:")
        logging.info(self.skip_days)
        self.date_arr = self.get_train_dates()
        self.eval_days = self.args.eval_days
        self.save_model_n_days = int(self.args.save_model_n_days)

        ts.init()
        tf.random.set_seed(42)
        logging.info("model_fn:" + str(self.args.model_fn))

    def get_warm_params(self):
        if self.warmup_path is not None:
            ## only warm up embeding
            if self.warmup_part == 'v1':
                logging.info("warmup v1")
                warmup_part_v1 = 'emb_variable.*'.split(",")
                warm_start_config = ts.WarmStartConfig(
                    ckpt_to_initialize_from=self.args.warmup_path,
                    var_name_to_prev_var_name=None,
                    vars_to_warm_start=warmup_part_v1
                )
            elif self.warmup_part == 'v2':
                warmup_part_v1 =  '^(?!.*mix_output).*$'
                warm_start_config = ts.WarmStartConfig(
                    ckpt_to_initialize_from=self.args.warmup_path,
                    var_name_to_prev_var_name=None,
                    vars_to_warm_start=warmup_part_v1
                )
            else:
                logging.info("error warm up part!!!!!!!!!")
                exit(-1)
        else:
            logging.info("############# warmup : none")
            warm_start_config = None
        logging.info("warm up config is {}".format(warm_start_config))
        return warm_start_config

    def get_save_dir(self, end):
        if self.restore_dthm and self.restore_dthm != '':
            ckp_start = self.restore_dthm.split('_')[0]
        else:
            ckp_start = self.start_date.strftime("%Y%m%d")
        self.save_dthm = ckp_start + '_' + end
        self.save_dir = self.checkpoint_path.format(task=self.args.task_name, dthm=self.save_dthm)
        logging.info("self.save_dir:" + self.save_dir)
    # 函数功能:自动获取 self.save_dir self.save_dthm
    # 这里支持了读取restore_path、restore_dthm、start-end模式的读取方式
    # restore_path方式支持读取到路径的初始start，如"xxx/xxx/xxx/start_end"会获取"start" 拼接函数输入的"end" 作为最终的save_dthm
    # restore_dthm方式支持读取到路径的初始start，如"start_end"会获取"start" 拼接函数输入的"end" 作为最终的save_dthm
    # start-end模式 直接获取start
    def get_save_dir_v2(self, end):
        if self.args.restore_dthm != '':
            ckp_start = self.restore_dthm.split('_')[0]
        elif self.args.restore_path != '':
            ckp_start = re.split(r'(?<!/)/(?!/)', self.args.restore_path)[-1].split('_')[0]
        else:
            ckp_start = self.start_date.strftime("%Y%m%d")

        self.save_dthm = ckp_start + '_' + end
        self.save_dir = self.checkpoint_path.format(task=self.args.task_name, dthm=self.save_dthm)
        logging.info("self.save_dir:" + self.save_dir)
    #简化v2版本，输出最后的模型ckpt的dt
    def get_save_dir_v3(self, end):
        if self.args.restore_dthm != '':
            ckp_start = self.restore_dthm.split('_')[0]
        elif self.args.restore_path != '':
            ckp_start = re.split(r'(?<!/)/(?!/)', self.args.restore_path)[-1].split('_')[0]
        else:
            ckp_start = self.start_date.strftime("%Y%m%d")

        self.save_dthm = ckp_start + '_' + end
        logging.info("self.save_dthm:" + self.save_dthm)

    def get_restore_dir(self, dthm):
        restore_dir = self.checkpoint_path.format(task=self.args.task_name, dthm=dthm)
        logging.info("the restore_dir is {}".format(restore_dir))
        assert hdfs_exist(restore_dir) is True
        logging.info('model_dir: %s is existed' % restore_dir)
        return restore_dir

    def get_train_dates(self):
        dates_arr = []
        cur_day = self.start_date
        end_date = self.end_date
        while cur_day <= end_date:
            if cur_day.strftime("%Y%m%d") not in self.skip_days:
                dates_arr.append(cur_day.strftime("%Y%m%d"))
            cur_day += timedelta(days=1)
        return dates_arr

    def get_latest_train_paths(self, train_path, end_day_str, try_times=50):
        hdfs_fs = train_path.split('/')[2]
        hdfs = pa.hdfs.connect(hdfs_fs)
        cur_day = datetime.strptime(end_day_str, '%Y%m%d')
        find_times = 0
        cur_train_path = None
        while find_times <= try_times:
            cur_day_str = cur_day.strftime('%Y%m%d')
            cur_train_path = train_path.format(cur_day_str)
            find_times += 1

            if hdfs.exists(os.path.dirname(cur_train_path)):
                logging.info(f"found latest train tfrecord dir: {cur_train_path}")
                return cur_train_path
            cur_day += timedelta(days=-1)
        logging.info(f"not found tfrecord dir after try {try_times} times.")
        return cur_train_path

    def daily_train(self, date_arr=None):
        self.warmup_path = None
        if date_arr is None:
            date_arr = self.date_arr
        datetime_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
        logging.info("{} the daily train data : {}".format(datetime_now, date_arr))
        for one_date in date_arr:
            if self.save_dir is not None:
                self.task_restore_dir = self.save_dir
            self.get_save_dir(one_date)
            logging.info("{} save_dir: {}".format(datetime_now, self.save_dir))
            logging.info("{} task_restore_dir before: {}".format(datetime_now, self.task_restore_dir))
            train_path = self.task_yaml["data.path.train"].format(one_date)
            logging.info("train_files: {}".format(train_path))
            all_train_files = hdfs_ls(train_path, exclude_files=['_SUCCESS'])

            assert len(all_train_files) > 10
            train_size = int(len(all_train_files) * 0.95)
            train_files = all_train_files[0:train_size]
            test_files = all_train_files[train_size:]
            logging.info("{} train_files nums: {}".format(datetime_now, len(train_files)))
            logging.info("{} test_files nums: {}".format(datetime_now, len(test_files)))
            predict_out = self.task_yaml["predict_out"]
            remote_save_dir = predict_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            if self.task_restore_dir is not None:
                logging.info("{} begin all predict".format(datetime_now))
                self.predict(all_train_files, remote_save_dir)
            self.train([train_files], [one_date])
            self.task_restore_dir = self.save_dir
            logging.info("{} task_restore_dir after: {}".format(datetime_now, self.task_restore_dir))
            test_predict_out = self.task_yaml["test_predict_out"]
            logging.info("{} begin test predict".format(datetime_now))
            remote_save_dir = test_predict_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            self.predict(test_files, remote_save_dir)
            logging.info("{} begin second train".format(datetime_now))
            self.train([test_files], [one_date], is_load_save_dir=True)
            if ts.is_chief():
                self.clean_ckp()

    def daily_train_pure_from_mul_file(self, date_arr=None):
        self.warmup_path = None
        if date_arr is None:
            date_arr = self.date_arr
        logging.info("the daily train data : {}".format(date_arr))
        for one_date in date_arr:
            if self.save_dir is not None:
                self.task_restore_dir = self.save_dir
            self.get_save_dir(one_date)
            logging.info("save_dir: {}".format(self.save_dir))
            logging.info("task_restore_dir before: {}".format(self.task_restore_dir))
            # train_path = self.task_yaml["data.path.train"].format(one_date)
            train_path1 = self.task_yaml["data.path.train1"].format(one_date)
            train_path2 = self.task_yaml["data.path.train2"].format(one_date)
            train_path = [train_path1]+[train_path2]
            logging.info("train_files: {}".format(train_path))
            # self.train_from_mul_file([train_path], [one_date])
            self.train_from_mul_file(train_path, [one_date])
            self.task_restore_dir = self.save_dir
            logging.info("task_restore_dir after: {}".format(self.task_restore_dir))

    def daily_train_pure(self, date_arr=None):
        self.warmup_path = None
        if date_arr is None:
            date_arr = self.date_arr
        logging.info("the daily train data : {}".format(date_arr))
        for one_date in date_arr:
            if self.save_dir is not None:
                self.task_restore_dir = self.save_dir
            self.get_save_dir(one_date)
            logging.info("save_dir: {}".format(self.save_dir))
            logging.info("task_restore_dir before: {}".format(self.task_restore_dir))
            train_path = self.task_yaml["data.path.train"].format(one_date)
            logging.info("train_files: {}".format(train_path))
            self.train([train_path], [one_date])
            self.task_restore_dir = self.save_dir
            logging.info("task_restore_dir after: {}".format(self.task_restore_dir))

    def batch_train(self):
        train_files = []
        dates_arr = self.get_train_dates()
        if int(self.eval_days) > 0:
            batch_dates = dates_arr[:-int(self.eval_days)]
            daily_dates = dates_arr[-int(self.eval_days):]
        else:
            batch_dates = dates_arr
            daily_dates = []
        end = max(batch_dates)
        self.get_save_dir(end)
        for one_date in batch_dates:
            logging.info("append train_files: {}".format(self.task_yaml["data.path.train"].format(one_date)))
            one_date_train_path = self.task_yaml["data.path.train"].format(one_date)
            if hdfs_exist(os.path.dirname(one_date_train_path)):
                train_files.append([one_date_train_path])
        logging.info("train_files : {}".format(train_files))
        if not train_files:
            exit(-1)
        self.train(train_files, batch_dates)
        self.daily_train_pure(date_arr=daily_dates)

    def batch_train_ct(self):
        # hdfs://bipcluster08/ai/vip_searecap_reclist/user/karl01.mo/tf_model/train/{task}/{dthm}  last_slash_index=80
        last_slash_index = self.checkpoint_path.rfind("/")
        # hdfs://bipcluster08/ai/vip_searecap_reclist/user/karl01.mo/tf_model/train/{task}/
        save_dir_root = self.checkpoint_path[:last_slash_index + 1].format(task=self.args.task_name)
        if hdfs_exist(save_dir_root):
            all_train_files = hdfs_ls(save_dir_root)
            if all_train_files:
                last_ckpt = all_train_files[-1]
                self.task_restore_dir = last_ckpt
                self.restore_dthm = last_ckpt[last_ckpt.rfind("/") + 1:]
                self.start_date = datetime.strptime(last_ckpt[last_ckpt.rfind("/") + 1:].split('_')[1],
                                                    "%Y%m%d") + timedelta(days=1)
                logging.info("continue train, restore_dthm={}, start_date={}".format(self.task_restore_dir,self.start_date.strftime("%Y%m%d")))
                self.warmup_path = None
                self.warmup_part = None

        dates_arr = self.get_train_dates()
        if int(self.eval_days) > 0:
            batch_dates = dates_arr[:-int(self.eval_days)]
            daily_dates = dates_arr[-int(self.eval_days):]
        else:
            batch_dates = dates_arr
            daily_dates = []

        train_files = batch_dates
        logging.info("train_files/batch_dates : {}".format(train_files))
        logging.info("daily_dates : {}".format(daily_dates))
        if train_files:
            # 分批训练
            train_files_lst = [train_files[i:i + self.save_model_n_days] for i in
                               range(0, len(train_files), self.save_model_n_days)]
            for train_dates in train_files_lst:
                logging.info("train_dates : {}".format(train_dates))
                end = max(train_dates)
                self.get_save_dir(end)
                logging.info("save_dir: {}".format(self.save_dir))
                logging.info("task_restore_dir before: {}".format(self.task_restore_dir))
                train_files = [self.task_yaml["data.path.train"].format(f) for f in train_dates]
                train_files = [f for f in train_files if hdfs_exist(os.path.dirname(f))]
                self.train(train_files, train_dates)
                self.task_restore_dir = self.save_dir
                logging.info("task_restore_dir after: {}".format(self.task_restore_dir))
                self.warmup_path = None
                self.warmup_part = None

        self.daily_train_pure(date_arr=daily_dates)

    def batch_train_ct_from_mul_file(self):
        last_slash_index = self.checkpoint_path.rfind("/")
        save_dir_root = self.checkpoint_path[:last_slash_index + 1].format(task=self.args.task_name)
        if hdfs_exist(save_dir_root):
            all_train_files = hdfs_ls(save_dir_root)
            if all_train_files:
                last_ckpt = all_train_files[-1]
                self.task_restore_dir = last_ckpt
                self.restore_dthm = last_ckpt[last_ckpt.rfind("/") + 1:]
                self.start_date = datetime.strptime(last_ckpt[last_ckpt.rfind("/") + 1:].split('_')[1],"%Y%m%d") + timedelta(days=1)
                logging.info("continue train, restore_dthm={}, start_date={}".format(self.task_restore_dir,self.start_date.strftime("%Y%m%d")))
                self.warmup_path = None
                self.warmup_part = None
        dates_arr = self.get_train_dates()
        if int(self.eval_days) > 0:
            batch_dates = dates_arr[:-int(self.eval_days)]
            daily_dates = dates_arr[-int(self.eval_days):]
        else:
            batch_dates = dates_arr
            daily_dates = []

        train_files = batch_dates
        logging.info("train_files/batch_dates : {}".format(train_files))
        logging.info("daily_dates : {}".format(daily_dates))
        if train_files:
            # 分批训练
            train_files_lst = [train_files[i:i + self.save_model_n_days] for i in range(0, len(train_files), self.save_model_n_days)]
            for train_dates in train_files_lst:
                logging.info("train_dates : {}".format(train_dates))
                end = max(train_dates)
                self.get_save_dir(end)
                logging.info("save_dir: {}".format(self.save_dir))
                logging.info("task_restore_dir before: {}".format(self.task_restore_dir))
                # train_files = [self.task_yaml["data.path.train"].format(f) for f in train_dates]
                # train_files = [f for f in train_files if hdfs_exist(os.path.dirname(f))]
                train_files1 = [self.task_yaml["data.path.train1"].format(f) for f in train_dates]
                train_files1 = [f for f in train_files1 if hdfs_exist(os.path.dirname(f))]
                train_files2 = [self.task_yaml["data.path.train2"].format(f) for f in train_dates]
                train_files2 = [f for f in train_files2 if hdfs_exist(os.path.dirname(f))]
                train_files = train_files1+train_files2
                logging.info("base_framework.py,train_files is: {}".format(train_files))
                logging.info("base_framework.py,start train_from_mul_file")
                self.train_from_mul_file(train_files, train_dates)
                self.task_restore_dir = self.save_dir
                logging.info("task_restore_dir after: {}".format(self.task_restore_dir))
                self.warmup_path = None
                self.warmup_part = None

        self.daily_train_pure_from_mul_file(date_arr=daily_dates)

    def batch_train_ct_shuffle(self):
        # hdfs://bipcluster08/ai/vip_searecap_reclist/user/karl01.mo/tf_model/train/{task}/{dthm}  last_slash_index=80
        last_slash_index = self.checkpoint_path.rfind("/")
        # hdfs://bipcluster08/ai/vip_searecap_reclist/user/karl01.mo/tf_model/train/{task}/
        save_dir_root = self.checkpoint_path[:last_slash_index + 1].format(task=self.args.task_name)
        if hdfs_exist(save_dir_root):
            all_train_files = hdfs_ls(save_dir_root)
            if all_train_files:
                last_ckpt = all_train_files[-1]
                self.task_restore_dir = last_ckpt
                self.restore_dthm = last_ckpt[last_ckpt.rfind("/") + 1:]
                self.start_date = datetime.strptime(last_ckpt[last_ckpt.rfind("/") + 1:].split('_')[1],
                                                    "%Y%m%d") + timedelta(days=1)
                logging.info("continue train, restore_dthm={}, start_date={}".format(self.task_restore_dir,
                                                                                     self.start_date.strftime(
                                                                                         "%Y%m%d")))
                self.warmup_path = None
                self.warmup_part = None

        dates_arr = self.get_train_dates()
        if int(self.eval_days) > 0:
            batch_dates = dates_arr[:-int(self.eval_days)]
            daily_dates = dates_arr[-int(self.eval_days):]
        else:
            batch_dates = dates_arr
            daily_dates = []

        train_files = batch_dates
        logging.info("train_files/batch_dates : {}".format(train_files))
        logging.info("daily_dates : {}".format(daily_dates))
        if train_files:
            # 分批训练
            train_files_lst = [train_files[i:i + self.save_model_n_days] for i in
                               range(0, len(train_files), self.save_model_n_days)]
            # logging.info("341,train_files_lst: {}".format(train_files_lst))
            # 341, train_files_lst: [['20240814', '20240815', '20240816', '20240817', '20240818', '20240819', '20240820', '20240821','20240822', '20240823', '20240824', '20240825', '20240826', '20240827', '20240828'],
            for train_dates in train_files_lst:
                logging.info("train_dates : {}".format(train_dates))
                random.shuffle(train_dates)
                logging.info("348,train_dates : {}".format(train_dates))
                end = max(train_dates)
                self.get_save_dir(end)
                logging.info("save_dir: {}".format(self.save_dir))
                logging.info("task_restore_dir before: {}".format(self.task_restore_dir))
                train_files = [self.task_yaml["data.path.train"].format(f) for f in train_dates]
                train_files = [f for f in train_files if hdfs_exist(os.path.dirname(f))]
                self.train(train_files, train_dates)
                self.task_restore_dir = self.save_dir
                logging.info("task_restore_dir after: {}".format(self.task_restore_dir))
                self.warmup_path = None
                self.warmup_part = None

        self.daily_train_pure(date_arr=daily_dates)

    def daily_train_pure(self, date_arr=None):
        self.warmup_path = None
        if date_arr is None:
            date_arr = self.date_arr
        logging.info("the daily train data : {}".format(date_arr))
        for one_date in date_arr:
            if self.save_dir is not None:
                self.task_restore_dir = self.save_dir
            self.get_save_dir(one_date)
            logging.info("save_dir: {}".format(self.save_dir))
            logging.info("task_restore_dir before: {}".format(self.task_restore_dir))
            train_path = self.task_yaml["data.path.train"].format(one_date)
            logging.info("train_files: {}".format(train_path))
            self.train([train_path], [one_date])
            self.task_restore_dir = self.save_dir
            logging.info("task_restore_dir after: {}".format(self.task_restore_dir))

    def train(self, train_files, date_arr, is_load_save_dir=False):
        if ts.is_chief() and not is_load_save_dir and hdfs_exist(self.save_dir):
            hdfs_rm(self.save_dir)
        self.conf_parser.save_dthm = self.save_dthm
        self.conf_parser.train_ts = parse_to_ts(date_arr[-1])
        logging.info("self.conf_parser.train_ts : {}".format(self.conf_parser.train_ts))
        logging.info("self.conf_parser.feature_conf : {}".format(self.conf_parser.feature_conf))
        # logging.info("self.conf_parser.feature_conf.dense_seq_feat : {}".format(self.conf_parser.feature_conf.dense_seq_feat))
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        # 0905 add for warmup
        tag = ''
        if is_load_save_dir:
            tag = '_re'
        estimator.train(lambda: dataset_utils.input_fn(train_files, self.conf_parser, str(date_arr[0]) + tag + "_train"),
                        params=self.conf_parser,
                        keep_checkpoint_max=self.task_yaml["keep_checkpoint_max"],
                        save_every_n_seconds=4320000,
                        restore_dir=self.task_restore_dir,
                        save_dir=self.save_dir,warm_start_config=self.get_warm_params()
                        )
    def train_from_mul_file(self, train_files_list, date_arr, is_load_save_dir=False):
        if ts.is_chief() and not is_load_save_dir and hdfs_exist(self.save_dir):
            hdfs_rm(self.save_dir)
        self.conf_parser.save_dthm = self.save_dthm
        self.conf_parser.train_ts = parse_to_ts(date_arr[-1])
        logging.info("self.conf_parser.train_ts : {}".format(self.conf_parser.train_ts))
        logging.info("self.conf_parser.feature_conf : {}".format(self.conf_parser.feature_conf))
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        logging.info("start estimator.train,train_files_list is: {}".format(train_files_list))
        estimator.train(lambda: dataset_utils.input_fn_mul_file(train_files_list, self.conf_parser, str(date_arr[0]) + "_train"),
                        params=self.conf_parser,
                        keep_checkpoint_max=self.task_yaml["keep_checkpoint_max"],
                        save_every_n_seconds=4320000,
                        restore_dir=self.task_restore_dir,
                        save_dir=self.save_dir
                        )

    def predict(self, eval_files=None, remote_save_dir=None, one_date=""):
        # eval_files is : None;remote_save_dir is : None;one_date is :
        if eval_files is None and remote_save_dir is None:
            predict_out = self.task_yaml["predict_out"]
            # predict_out 看task的yml文件
            dates_arr_list = self.get_train_dates()
            # dates_arr_list is : ['20240902', '20240903', '20240904', '20240905']。通过ai任务参数--start_date 20240902 --end_date 20240905
            eval_files = [self.task_yaml["data.path.eval"].format(one_date) for one_date in dates_arr_list]
            remote_save_dir = predict_out.format(task=self.args.task_name,
                                                 dthm=dates_arr_list[0] + '_' + dates_arr_list[-1])
            # remote_save_dir is : hdfs://bipcluster08/ai/vip_searecap_reclist/user/yifei01.chen/tf_model/predict_out/cyf_price_0922/20240902_20240905

        def loop_fn(tf_config, predictions):
            save_path = "%s_%s_%d" % (self.args.task_name, tf_config.task_type, tf_config.task_index)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 1000000 == 0:
                        logging.info('current predict count = %d' % index)
                    logid = pred["logid"]
                    labels_original_ratio = pred["labels_original_ratio"]
                    label_ratio = pred["labels_ratio"]
                    p_ratio = pred["p_ratio"]
                    p_ratio_adjust = pred["p_ratio_adjust"]
                    query_avg_price_30 = pred["query_avg_price_30"]
                    if self.args.use_calib_price == True:
                        p_price = pred["p_price"]
                        p_price_adjust = pred["p_price_adjust"]
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\n" % (
                        str(logid[0], 'utf-8'), labels_original_ratio[0], label_ratio[0], p_ratio[0], p_ratio_adjust[0],
                        query_avg_price_30[0], p_price[0], p_price_adjust[0])
                    else:
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\n" % (
                        str(logid[0], 'utf-8'), labels_original_ratio[0], label_ratio[0], p_ratio[0], p_ratio_adjust[0],
                        query_avg_price_30[0])
                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            logging.info('begin transfer')

            if not hdfs_exist(remote_save_dir):
                hdfs_mkdir(remote_save_dir)
            hdfs_put(remote_save_dir, save_path)

        if ts.is_chief() and hdfs_exist(remote_save_dir):
            hdfs_rm(remote_save_dir)
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn(eval_files, self.conf_parser, one_date + "_predict"),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info('end')
        logging.info("worker output Finished!")
        del estimator
        logging.info("del estimator finish!")


    def predict_from_mul_file(self, eval_files=None, remote_save_dir=None, one_date=""):
        # eval_files is : None;remote_save_dir is : None;one_date is :
        if eval_files is None and remote_save_dir is None:
            logging.info('eval_files is None and remote_save_dir is None')
            predict_out = self.task_yaml["predict_out"]# predict_out 看task的yml文件
            dates_arr_list = self.get_train_dates()  # dates_arr_list is : ['20240902', '20240903', '20240904', '20240905']。通过ai任务参数--start_date 20240902 --end_date 20240905
            eval_files1 = [self.task_yaml["data.path.eval1"].format(one_date) for one_date in dates_arr_list]
            eval_files2 = [self.task_yaml["data.path.eval2"].format(one_date) for one_date in dates_arr_list]
            eval_files = eval_files1+eval_files2
            # eval_files = [self.task_yaml["data.path.eval"].format(one_date) for one_date in dates_arr_list]
            remote_save_dir = predict_out.format(task=self.args.task_name,dthm=dates_arr_list[0] + '_' + dates_arr_list[-1])

        def loop_fn(tf_config, predictions):
            save_path = "%s_%s_%d" % (self.args.task_name, tf_config.task_type, tf_config.task_index)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 1000000 == 0:
                        logging.info('current predict count = %d' % index)
                    logid = pred["logid"]
                    labels_original_ratio = pred["labels_original_ratio"]
                    label_ratio = pred["labels_ratio"]
                    p_ratio = pred["p_ratio"]
                    p_ratio_adjust = pred["p_ratio_adjust"]
                    query_avg_price_30 = pred["query_avg_price_30"]
                    if self.args.use_calib_price == True:
                        p_price = pred["p_price"]
                        p_price_adjust = pred["p_price_adjust"]
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), labels_original_ratio[0], label_ratio[0], p_ratio[0], p_ratio_adjust[0],
                        query_avg_price_30[0], p_price[0], p_price_adjust[0])
                    else:
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), labels_original_ratio[0], label_ratio[0], p_ratio[0], p_ratio_adjust[0],
                        query_avg_price_30[0])
                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            logging.info('begin transfer')

            if not hdfs_exist(remote_save_dir):
                hdfs_mkdir(remote_save_dir)
            hdfs_put(remote_save_dir, save_path)

        if ts.is_chief() and hdfs_exist(remote_save_dir):
            hdfs_rm(remote_save_dir)
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn_mul_file(eval_files, self.conf_parser, one_date + "_predict"),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info('end')
        logging.info("worker output Finished!")
        del estimator
        logging.info("del estimator finish!")

    def predict_cread(self, eval_files=None, remote_save_dir=None, one_date=""):
        # eval_files is : None;remote_save_dir is : None;one_date is :
        if eval_files is None and remote_save_dir is None:
            predict_out = self.task_yaml["predict_out"]
            # predict_out 看task的yml文件
            dates_arr_list = self.get_train_dates()
            # dates_arr_list is : ['20240902', '20240903', '20240904', '20240905']。通过ai任务参数--start_date 20240902 --end_date 20240905
            eval_files = [self.task_yaml["data.path.eval"].format(one_date) for one_date in dates_arr_list]
            remote_save_dir = predict_out.format(task=self.args.task_name,dthm=dates_arr_list[0] + '_' + dates_arr_list[-1])

        def loop_fn(tf_config, predictions):
            save_path = "%s_%s_%d" % (self.args.task_name, tf_config.task_type, tf_config.task_index)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 1000000 == 0:
                        logging.info('current predict count = %d' % index)
                    logid = pred["logid"]
                    label_ratio = pred["labels_ratio"]
                    p_ratio = pred["p_ratio"]
                    query_avg_price_30 = pred["query_avg_price_30"]
                    if self.args.use_calib_price == True:
                        p_price = pred["p_price"]
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), label_ratio[0], p_ratio[0], query_avg_price_30[0], p_price[0])
                    else:
                        res = "%s\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), label_ratio[0], p_ratio[0], query_avg_price_30[0])
                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            logging.info('begin transfer')

            if not hdfs_exist(remote_save_dir):
                hdfs_mkdir(remote_save_dir)
            hdfs_put(remote_save_dir, save_path)

        if ts.is_chief() and hdfs_exist(remote_save_dir):
            hdfs_rm(remote_save_dir)
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn(eval_files, self.conf_parser, one_date + "_predict"),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info('end')
        logging.info("worker output Finished!")
        del estimator
        logging.info("del estimator finish!")
    def predict_cread_0627(self, eval_files=None, remote_save_dir=None, one_date=""):
        # eval_files is : None;remote_save_dir is : None;one_date is :
        if eval_files is None and remote_save_dir is None:
            predict_out = self.task_yaml["predict_out"] #predict_out 看task的yml文件
            dates_arr_list = self.get_train_dates()# dates_arr_list is : ['20240902', '20240903', '20240904', '20240905']。通过ai任务参数--start_date 20240902 --end_date 20240905
            eval_files = [self.task_yaml["data.path.eval"].format(one_date) for one_date in dates_arr_list]
            remote_save_dir = predict_out.format(task=self.args.task_name,dthm=dates_arr_list[0] + '_' + dates_arr_list[-1])
        def loop_fn(tf_config, predictions):
            save_path = "%s_%s_%d" % (self.args.task_name, tf_config.task_type, tf_config.task_index)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 1000000 == 0:
                        logging.info('current predict count = %d' % index)
                    logid = pred["logid"]
                    label_ratio = pred["labels_ratio"]
                    p_ratio = pred["p_ratio"]
                    query_quantile_50 = pred["query_quantile_50"]
                    if self.args.use_calib_price == True:
                        p_price = pred["p_price"]
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), label_ratio[0], p_ratio[0], query_quantile_50[0], p_price[0])
                    else:
                        res = "%s\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), label_ratio[0], p_ratio[0], query_quantile_50[0])
                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            logging.info('begin transfer')

            if not hdfs_exist(remote_save_dir):
                hdfs_mkdir(remote_save_dir)
            hdfs_put(remote_save_dir, save_path)

        if ts.is_chief() and hdfs_exist(remote_save_dir):
            hdfs_rm(remote_save_dir)
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn(eval_files, self.conf_parser, one_date + "_predict"),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info('end')
        logging.info("worker output Finished!")
        del estimator
        logging.info("del estimator finish!")
    def predict_cread_from_mul_file(self, eval_files=None, remote_save_dir=None, one_date=""):
        logging.info('in predict_cread_from_mul_file function')
        if eval_files is None and remote_save_dir is None:
            logging.info('eval_files is None and remote_save_dir is None')
            predict_out = self.task_yaml["predict_out"]   # predict_out 看task的yml文件
            dates_arr_list = self.get_train_dates()
            # eval_files = [self.task_yaml["data.path.eval"].format(one_date) for one_date in dates_arr_list]
            eval_files1 = [self.task_yaml["data.path.eval1"].format(one_date) for one_date in dates_arr_list]
            eval_files2 = [self.task_yaml["data.path.eval2"].format(one_date) for one_date in dates_arr_list]
            eval_files = eval_files1 + eval_files2
            remote_save_dir = predict_out.format(task=self.args.task_name,dthm=dates_arr_list[0] + '_' + dates_arr_list[-1])
        logging.info('eval_files and remote_save_dir is not None')
        logging.info('start model_fn')
        def loop_fn(tf_config, predictions):
            save_path = "%s_%s_%d" % (self.args.task_name, tf_config.task_type, tf_config.task_index)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 1000000 == 0:
                        logging.info('current predict count = %d' % index)
                    logid = pred["logid"]
                    label_ratio = pred["labels_ratio"]
                    p_ratio = pred["p_ratio"]
                    query_avg_price_30 = pred["query_avg_price_30"]
                    if self.args.use_calib_price == True:
                        p_price = pred["p_price"]
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), label_ratio[0], p_ratio[0], query_avg_price_30[0], p_price[0])
                    else:
                        res = "%s\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'), label_ratio[0], p_ratio[0], query_avg_price_30[0])
                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            logging.info('begin transfer')

            if not hdfs_exist(remote_save_dir):
                hdfs_mkdir(remote_save_dir)
            hdfs_put(remote_save_dir, save_path)

        if ts.is_chief() and hdfs_exist(remote_save_dir):
            hdfs_rm(remote_save_dir)
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn_mul_file(eval_files, self.conf_parser, one_date + "_predict"),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info("worker output Finished!")
        del estimator
        logging.info("del estimator finish!")

    # 更新daily_predict 同时预测auc和gauc
    def daily_predict(self):
        daily_predict_eval_train = self.task_yaml["daily_predict_eval_train"]
        daily_predict_eval_eval = self.task_yaml["daily_predict_eval_eval"]
        dates_arr_list = self.get_train_dates()
        logging.info('dates_arr_list: %s' % dates_arr_list)
        dthm = self.restore_dthm
        logging.info('dthm: %s' % dthm)
        for one_date in dates_arr_list:
            self.task_restore_dir = self.get_restore_dir(dthm)
            logging.info('task_restore_dir: %s' % self.task_restore_dir)
            ckp_start = dthm.split('_')[0] if dthm != '' and dthm is not None else self.start_date
            eval_files = [self.task_yaml["data.path.eval"].format(one_date)]
            # train_files = [self.task_yaml["data.path.train"].format(one_date)]
            # logging.info('训练数据路径: {}'.format(train_files))
            # if not train_files:
            #     logging.info("缺少训练数据路径: " + one_date)
            #     return
            logging.info('全量不采样数据路径: {}'.format(eval_files))
            if not eval_files:
                logging.info("缺少全量不采样数据路径: " + one_date)
                return
            remote_save_dir_train = daily_predict_eval_train.format(task=self.args.task_name,
                                                                    dthm=one_date + '_' + one_date)
            remote_save_dir_eval = daily_predict_eval_eval.format(task=self.args.task_name,
                                                                  dthm=one_date + '_' + one_date)

            # logging.info("开始预测训练集合日期:%s " % one_date)
            # self.predict(train_files, remote_save_dir_train, str(one_date) + "_train_files")
            # logging.info("完成预测训练集合日期:%s " % one_date)

            logging.info("开始预测全量不采样集合日期:%s " % one_date)
            self.predict(eval_files, remote_save_dir_eval, str(one_date) + "_eval_files")
            logging.info("完成预测全量不采样集合日期:%s " % one_date)
            dthm = ckp_start + '_' + one_date

    def daily_predict_mse(self):
        eval_out = self.task_yaml["eval_sample_out"]
        train_out = self.task_yaml["train_sample_out"]
        logging.info('eval_out: %s' % eval_out)
        logging.info('train_out: %s' % train_out)
        dates_arr_list = self.get_train_dates()
        if (int(self.eval_days) > 0):
            batch_dates = dates_arr_list[:-int(self.eval_days)]
            daily_dates = dates_arr_list[-int(self.eval_days):]
        else:
            batch_dates = dates_arr_list
            daily_dates = []
        logging.info(
            'dates_arr_list={}, batch_dates={}, daily_dates={}'.format(dates_arr_list, batch_dates, daily_dates))
        dthm = dates_arr_list[0] + "_" + batch_dates[-1]
        for one_date in daily_dates:  # [20230904,20230905,20230906,20230907,20230908]
            # 加载模型
            self.task_restore_dir = self.get_restore_dir(dthm)
            logging.info('load_model_dir={}, eval_day={}'.format(self.task_restore_dir, one_date))
            eval_files = [self.task_yaml["data.path.eval"].format(one_date)]
            train_files = [self.task_yaml["data.path.train"].format(one_date)]
            logging.info('eval_files: {}'.format(eval_files))
            logging.info('train_files: {}'.format(train_files))
            if not eval_files:
                logging.info("no eval_files: " + one_date)
                return
            if not train_files:
                logging.info("no train_files: " + one_date)
                return
            remote_save_dir_eval = eval_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            remote_save_dir_train = train_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            self.predict(eval_files, remote_save_dir_eval, str(one_date) + "_eval_files")
            self.predict(train_files, remote_save_dir_train, str(one_date) + "_train_files")
            dthm = dates_arr_list[0] + '_' + one_date

    def daily_predict_train_sample_eval_sample(self):
        eval_out = self.task_yaml["eval_sample_out"]
        train_out = self.task_yaml["train_sample_out"]
        logging.info('eval_out: %s' % eval_out)
        logging.info('train_out: %s' % train_out)
        dates_arr_list = self.get_train_dates()
        if (int(self.eval_days) > 0):
            batch_dates = dates_arr_list[:-int(self.eval_days)]
            daily_dates = dates_arr_list[-int(self.eval_days):]
        else:
            batch_dates = dates_arr_list
            daily_dates = []
        logging.info('dates_arr_list={}, batch_dates={}, daily_dates={}'.format(dates_arr_list, batch_dates, daily_dates))
        dthm = dates_arr_list[0] + "_" + batch_dates[-1]
        for one_date in daily_dates:  # [20230904,20230905,20230906,20230907,20230908]
            # 加载模型
            self.task_restore_dir = self.get_restore_dir(dthm)
            logging.info('load_model_dir={}, eval_day={}'.format(self.task_restore_dir, one_date))
            eval_files = [self.task_yaml["data.path.eval"].format(one_date)]
            train_files = [self.task_yaml["data.path.train"].format(one_date)]
            logging.info('eval_files: {}'.format(eval_files))
            logging.info('train_files: {}'.format(train_files))
            if not eval_files:
                logging.info("no eval_files: " + one_date)
                return
            if not train_files:
                logging.info("no train_files: " + one_date)
                return
            remote_save_dir_eval = eval_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            remote_save_dir_train = train_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            self.predict_cread(eval_files, remote_save_dir_eval, str(one_date) + "_eval_files")
            self.predict_cread(train_files, remote_save_dir_train, str(one_date) + "_train_files")
            dthm = dates_arr_list[0] + '_' + one_date

    def daily_predict_train_sample_eval_sample_0627(self):
        eval_out = self.task_yaml["eval_sample_out"]
        train_out = self.task_yaml["train_sample_out"]
        logging.info('eval_out: %s' % eval_out)
        logging.info('train_out: %s' % train_out)
        dates_arr_list = self.get_train_dates()
        if (int(self.eval_days) > 0):
            batch_dates = dates_arr_list[:-int(self.eval_days)]
            daily_dates = dates_arr_list[-int(self.eval_days):]
        else:
            batch_dates = dates_arr_list
            daily_dates = []
        logging.info('dates_arr_list={}, batch_dates={}, daily_dates={}'.format(dates_arr_list, batch_dates, daily_dates))
        dthm = dates_arr_list[0] + "_" + batch_dates[-1]
        for one_date in daily_dates:  # [20230904,20230905,20230906,20230907,20230908]
            # 加载模型
            self.task_restore_dir = self.get_restore_dir(dthm)
            logging.info('load_model_dir={}, eval_day={}'.format(self.task_restore_dir, one_date))
            eval_files = [self.task_yaml["data.path.eval"].format(one_date)]
            train_files = [self.task_yaml["data.path.train"].format(one_date)]
            logging.info('eval_files: {}'.format(eval_files))
            logging.info('train_files: {}'.format(train_files))
            if not eval_files:
                logging.info("no eval_files: " + one_date)
                return
            if not train_files:
                logging.info("no train_files: " + one_date)
                return
            remote_save_dir_eval = eval_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            remote_save_dir_train = train_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            self.predict_cread_0627(eval_files, remote_save_dir_eval, str(one_date) + "_eval_files")
            self.predict_cread_0627(train_files, remote_save_dir_train, str(one_date) + "_train_files")
            dthm = dates_arr_list[0] + '_' + one_date

    def daily_predict_train_sample_eval_sample_from_mul_file(self):
        eval_out = self.task_yaml["eval_sample_out"]
        train_out = self.task_yaml["train_sample_out"]
        logging.info('eval_out: %s' % eval_out)
        logging.info('train_out: %s' % train_out)
        dates_arr_list = self.get_train_dates()
        if (int(self.eval_days) > 0):
            batch_dates = dates_arr_list[:-int(self.eval_days)]
            daily_dates = dates_arr_list[-int(self.eval_days):]
        else:
            batch_dates = dates_arr_list
            daily_dates = []
        logging.info('dates_arr_list={}, batch_dates={}, daily_dates={}'.format(dates_arr_list, batch_dates, daily_dates))
        dthm = dates_arr_list[0] + "_" + batch_dates[-1]
        for one_date in daily_dates:  # [20230904,20230905,20230906,20230907,20230908]
            # 加载模型
            self.task_restore_dir = self.get_restore_dir(dthm)
            logging.info('load_model_dir={}, eval_day={}'.format(self.task_restore_dir, one_date))
            eval_files1 = [self.task_yaml["data.path.eval1"].format(one_date)]
            eval_files2 = [self.task_yaml["data.path.eval2"].format(one_date)]
            train_files1 = [self.task_yaml["data.path.train1"].format(one_date)]
            train_files2 = [self.task_yaml["data.path.train2"].format(one_date)]
            # eval_files = [self.task_yaml["data.path.eval"].format(one_date)]
            # train_files = [self.task_yaml["data.path.train"].format(one_date)]
            eval_files = eval_files1+eval_files2
            train_files = train_files1+train_files2
            logging.info('daily_predict_train_sample_eval_sample_from_mul_file,eval_files: {}'.format(eval_files))
            logging.info('daily_predict_train_sample_eval_sample_from_mul_file,train_files: {}'.format(train_files))
            if not eval_files:
                logging.info("no eval_files: " + one_date)
                return
            if not train_files:
                logging.info("no train_files: " + one_date)
                return
            remote_save_dir_eval = eval_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            remote_save_dir_train = train_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            logging.info('start predict_cread_from_mul_file eval_files: {}'.format(one_date))
            self.predict_cread_from_mul_file(eval_files, remote_save_dir_eval, str(one_date) + "_eval_files")
            logging.info('end predict_cread_from_mul_file eval_files: {}'.format(one_date))
            logging.info('start predict_cread_from_mul_file train_files: {}'.format(one_date))
            self.predict_cread_from_mul_file(train_files, remote_save_dir_train, str(one_date) + "_train_files")
            logging.info('end predict_cread_from_mul_file train_files: {}'.format(one_date))
            dthm = dates_arr_list[0] + '_' + one_date

    def predict_ce(self, eval_files=None, remote_save_dir=None, one_date=""):
        # eval_files is : None;remote_save_dir is : None;one_date is :
        if eval_files is None and remote_save_dir is None:
            predict_out = self.task_yaml["predict_out"]
            # predict_out 看task的yml文件
            dates_arr_list = self.get_train_dates()
            eval_files = [self.task_yaml["data.path.eval"].format(one_date) for one_date in dates_arr_list]
            remote_save_dir = predict_out.format(task=self.args.task_name,
                                                 dthm=dates_arr_list[0] + '_' + dates_arr_list[-1])

        def loop_fn(tf_config, predictions):
            save_path = "%s_%s_%d" % (self.args.task_name, tf_config.task_type, tf_config.task_index)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 1000000 == 0:
                        logging.info('current predict count = %d' % index)
                    logid = pred["logid"]
                    label_original_ratio = pred["labels_original_ratio"]
                    label_ratio = pred["labels_ratio"]
                    p_ratio = pred["p_ratio"]
                    p_ratio_adjust = pred["p_ratio_adjust"]
                    query_avg_price_30 = pred["query_avg_price_30"]
                    if self.args.use_calib_price == True:
                        p_price = pred["p_price"]
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\n" % (
                        str(logid[0], 'utf-8'), label_original_ratio[0], label_ratio[0], p_ratio[0], p_ratio_adjust[0],
                        query_avg_price_30[0], p_price[0])
                    else:
                        res = "%s\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\n" % (str(logid[0], 'utf-8'),
                                                                      label_original_ratio[0],
                                                                      label_ratio[0],
                                                                      p_ratio[0],
                                                                      p_ratio_adjust[0],
                                                                      query_avg_price_30[0])
                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            logging.info('begin transfer')

            if not hdfs_exist(remote_save_dir):
                hdfs_mkdir(remote_save_dir)
            hdfs_put(remote_save_dir, save_path)

        if ts.is_chief() and hdfs_exist(remote_save_dir):
            hdfs_rm(remote_save_dir)
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn(eval_files, self.conf_parser, one_date + "_predict"),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info('end')
        logging.info("worker output Finished!")
        del estimator
        logging.info("del estimator finish!")

    def daily_predict_ce(self):
        eval_out = self.task_yaml["eval_sample_out"]
        train_out = self.task_yaml["train_sample_out"]
        logging.info('eval_out: %s' % eval_out)
        logging.info('train_out: %s' % train_out)
        dates_arr_list = self.get_train_dates()
        if (int(self.eval_days) > 0):
            batch_dates = dates_arr_list[:-int(self.eval_days)]
            daily_dates = dates_arr_list[-int(self.eval_days):]
        else:
            batch_dates = dates_arr_list
            daily_dates = []
        logging.info(
            'dates_arr_list={}, batch_dates={}, daily_dates={}'.format(dates_arr_list, batch_dates, daily_dates))
        dthm = dates_arr_list[0] + "_" + batch_dates[-1]
        for one_date in daily_dates:  # [20230904,20230905,20230906,20230907,20230908]
            # 加载模型
            self.task_restore_dir = self.get_restore_dir(dthm)
            logging.info('load_model_dir={}, eval_day={}'.format(self.task_restore_dir, one_date))
            eval_files = [self.task_yaml["data.path.eval"].format(one_date)]
            train_files = [self.task_yaml["data.path.train"].format(one_date)]
            logging.info('eval_files: {}'.format(eval_files))
            logging.info('train_files: {}'.format(train_files))
            if not eval_files:
                logging.info("no eval_files: " + one_date)
                return
            if not train_files:
                logging.info("no train_files: " + one_date)
                return
            remote_save_dir_eval = eval_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            remote_save_dir_train = train_out.format(task=self.args.task_name, dthm=one_date + '_' + one_date)
            self.predict_ce(eval_files, remote_save_dir_eval, str(one_date) + "_eval_files")
            # self.predict_ce(train_files, remote_save_dir_train, str(one_date) + "_train_files")
            dthm = dates_arr_list[0] + '_' + one_date
    def export_model_0627(self):
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        if self.args.dt != '':
            logging.info("export_model function:self.args.dt:%s " % self.args.dt)
            self.get_save_dir(self.args.dt)
            export_dir = self.saved_model_path.format(serving_name=self.args.ps_name, dthm=self.args.dt)
            if hdfs_exist(export_dir):
                hdfs_rm(export_dir)

        logging.info("export: self.save_dir=" + str(self.save_dir))
        if self.args.warm_export == True:
            estimator = ts.estimator.Estimator(model_fn=self.model_fn)
            if self.args.dt != '':
                logging.info("export_model function:self.args.dt:%s " % self.args.dt)
                self.get_save_dir(self.args.dt)
                export_dir = self.saved_model_path.format(serving_name=self.args.ps_name, dthm=self.args.dt)
                if hdfs_exist(export_dir):
                    hdfs_rm(export_dir)

            logging.info("export: self.save_dir=" + str(self.save_dir))
            # 基本不用
            if self.args.warm_export == True:
                base_path = os.path.dirname(os.path.dirname(__file__))
                feature_conf_path = base_path + '/config/features/' + self.args.feature_conf
                logging.info("-------------------------feature_conf_path:{}".format(feature_conf_path))
                feature_config = FeatureConfig.parse_old(feature_conf_path, default_seq_len=50)
                ## for csr
                feature_config.level_0.csr.extend(feature_config.level_0.sparse_seq)
                feature_config.level_0.sparse_seq.clear()
                feature_config.level_1.csr.extend(feature_config.level_1.sparse_seq)
                feature_config.level_1.sparse_seq.clear()

                assets_extra = None
                warmup_requests_file = "warmup_requests.tfrd"
                assets_extra = {warmup_requests_file: warmup_requests_file}

                warmup_requests_file = "warmup_requests.tfrd"
                WarmupHandle.generate_by_conf(feature_config,
                                              outputs=['p_ratio','qp_cate3_max','query_quantile_10','query_quantile_25','query_quantile_50','query_quantile_75','query_quantile_90',],
                                              out_file=warmup_requests_file)
                estimator.export_saved_model(
                    #                 lambda: dataset_utils.input_fn_serving(self.conf_parser),
                    lambda: dataset_utils.input_fn_serving_4_csr(self.conf_parser),
                    export_dir=export_dir,
                    restore_dir=self.save_dir,
                    params=self.conf_parser,
                    assets_extra=assets_extra,
                    use_local_ps=False)
                if ts.is_chief():
                    logging.info("self.args is {}".format(self.args))
                    if self.args.thor_name != "":
                        logging.info("begin deploy thor.")
                        self.update_gpu_serving(export_dir, datetime.now().strftime("%Y%m%d%H%M"))
            else:
                logging.info("self.args.warm_export is false")
                estimator.export_saved_model(lambda: dataset_utils.input_fn_serving(self.conf_parser),params=self.conf_parser,restore_dir=self.save_dir,export_dir=export_dir,use_local_ps=False)
                if ts.is_chief():
                    if self.args.thor_name != "":
                        logging.info("begin deploy thor.")
                        # 20241016
                        self.update_gpu_serving(export_dir, datetime.now().strftime("%Y%m%d%H%M"))
                        # self.deploy2thor(export_dir, datetime.now().strftime("%Y%m%d%H%M"))

    def export_model(self):
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        if self.args.dt != '':
            logging.info("export_model function:self.args.dt:%s " % self.args.dt)
            self.get_save_dir(self.args.dt)
            export_dir = self.saved_model_path.format(serving_name=self.args.ps_name, dthm=self.args.dt)
            if hdfs_exist(export_dir):
                hdfs_rm(export_dir)

        logging.info("export: self.save_dir=" + str(self.save_dir))
        if self.args.warm_export == True:
            base_path = os.path.dirname(os.path.dirname(__file__))
            feature_conf_path = base_path + '/config/features/' + self.args.feature_conf
            logging.info("-------------------------feature_conf_path:{}".format(feature_conf_path))
            feature_config = FeatureConfig.parse_old(feature_conf_path, default_seq_len=50)
            ## for csr
            feature_config.level_0.csr.extend(feature_config.level_0.sparse_seq)
            feature_config.level_0.sparse_seq.clear()
            feature_config.level_1.csr.extend(feature_config.level_1.sparse_seq)
            feature_config.level_1.sparse_seq.clear()

            assets_extra = None
            warmup_requests_file = "warmup_requests.tfrd"
            assets_extra = {warmup_requests_file: warmup_requests_file}

            warmup_requests_file = "warmup_requests.tfrd"
            WarmupHandle.generate_by_conf(feature_config,
                                          outputs=[
                                              'p_ratio',
                                              'query_avg_price_30',
                                              'qp_cate3_max',
                                              # 'p_img_ctr',
                                              # 'p_img_car',
                                              # 'p_img_cvr',
                                          ],
                                          out_file=warmup_requests_file)

            estimator.export_saved_model(
                #                 lambda: dataset_utils.input_fn_serving(self.conf_parser),
                lambda: dataset_utils.input_fn_serving_4_csr(self.conf_parser),
                export_dir=export_dir,
                restore_dir=self.save_dir,
                params=self.conf_parser,
                assets_extra=assets_extra,
                use_local_ps=False)
            if ts.is_chief():
                if self.args.thor_name != "":
                    logging.info("begin deploy thor.")
                    self.update_gpu_serving(export_dir, datetime.now().strftime("%Y%m%d%H%M"))
        else:
            estimator.export_saved_model(
                lambda: dataset_utils.input_fn_serving(self.conf_parser),
                params=self.conf_parser,
                restore_dir=self.save_dir,
                export_dir=export_dir,
                use_local_ps=False
            )
            if ts.is_chief():
                if self.args.thor_name != "":
                    logging.info("begin deploy thor.")
                    # 20241016
                    self.update_gpu_serving(export_dir, datetime.now().strftime("%Y%m%d%H%M"))
                    # self.deploy2thor(export_dir, datetime.now().strftime("%Y%m%d%H%M"))

    def export_model_quant(self):
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        if self.args.dt != '':
            logging.info("export_model function:self.args.dt:%s " % self.args.dt)
            self.get_save_dir(self.args.dt)
            export_dir = self.saved_model_path.format(serving_name=self.args.ps_name, dthm=self.args.dt)
            if hdfs_exist(export_dir):
                hdfs_rm(export_dir)

        logging.info("export: self.save_dir=" + str(self.save_dir))
        if self.args.warm_export == True:
            base_path = os.path.dirname(os.path.dirname(__file__))
            feature_conf_path = base_path + '/config/features/' + self.args.feature_conf
            logging.info("-------------------------feature_conf_path:{}".format(feature_conf_path))
            feature_config = FeatureConfig.parse_old(feature_conf_path, default_seq_len=50)
            ## for csr
            feature_config.level_0.csr.extend(feature_config.level_0.sparse_seq)
            feature_config.level_0.sparse_seq.clear()
            feature_config.level_1.csr.extend(feature_config.level_1.sparse_seq)
            feature_config.level_1.sparse_seq.clear()

            assets_extra = None
            warmup_requests_file = "warmup_requests.tfrd"
            assets_extra = {warmup_requests_file: warmup_requests_file}

            warmup_requests_file = "warmup_requests.tfrd"
            WarmupHandle.generate_by_conf(feature_config,
                                          outputs=[
                                              'p_ratio',
                                              'qp_cate3_max',
                                              'query_avg_price_30',
                                              'query_quantile_10',
                                              'query_quantile_25',
                                              'query_quantile_50',
                                              'query_quantile_75',
                                              'query_quantile_90',
                                          ],
                                          out_file=warmup_requests_file)

            estimator.export_saved_model(
                #                 lambda: dataset_utils.input_fn_serving(self.conf_parser),
                lambda: dataset_utils.input_fn_serving_4_csr(self.conf_parser),
                export_dir=export_dir,
                restore_dir=self.save_dir,
                params=self.conf_parser,
                assets_extra=assets_extra,
                use_local_ps=False)
            if ts.is_chief():
                if self.args.thor_name != "":
                    logging.info("begin deploy thor.")
                    self.update_gpu_serving(export_dir, datetime.now().strftime("%Y%m%d%H%M"))
        else:
            estimator.export_saved_model(
                lambda: dataset_utils.input_fn_serving(self.conf_parser),
                params=self.conf_parser,
                restore_dir=self.save_dir,
                export_dir=export_dir,
                use_local_ps=False
            )
            if ts.is_chief():
                if self.args.thor_name != "":
                    logging.info("begin deploy thor.")
                    # 20241016
                    self.update_gpu_serving(export_dir, datetime.now().strftime("%Y%m%d%H%M"))
                    # self.deploy2thor(export_dir, datetime.now().strftime("%Y%m%d%H%M"))

    def clean_ckp(self, reserve_days=20, reserve_months=3):
        model_path = self.checkpoint_path.format(task=self.args.task_name, dthm="")
        logging.info("model_path:" + model_path)
        cpk_dirs = hdfs_ls(model_path)
        last_ckp_of_month = {}
        reserved_month_cnt = 0
        for cpk_dir in cpk_dirs:
            dthm = cpk_dir.split('/')[-1]
            end = dthm.split('_')[1]
            cpk_month = end[0:6]  # 得拼上year
            if cpk_month in last_ckp_of_month:
                last_ckp_of_month[cpk_month] = last_ckp_of_month[cpk_month] if last_ckp_of_month[
                                                                                   cpk_month] > end else end
            else:
                last_ckp_of_month[cpk_month] = end
        reserve_months_cpk = []
        for cpk_month in sorted(last_ckp_of_month, reverse=True):
            if reserved_month_cnt <= reserve_months:
                reserve_months_cpk.append(last_ckp_of_month[cpk_month])
            else:
                break
        reserve_days_cpk = heapq.nlargest(reserve_days, [cpk_dir.split('/')[-1].split('_')[1] for cpk_dir in cpk_dirs])
        logging.info("reserve_months_cpk:" + ','.join(reserve_months_cpk))
        logging.info("reserve_days_cpk:" + ','.join(reserve_days_cpk))

        for cpk_dir in cpk_dirs:
            dthm = cpk_dir.split('/')[-1]
            end = dthm.split('_')[1]
            if end not in reserve_months_cpk and end not in reserve_days_cpk and hdfs_exist(cpk_dir):
                logging.info("hdfs rm:" + cpk_dir)
                hdfs_rm(cpk_dir)

    def deploy2reshard(self, export_dir):
        deploy_dthm = self.end_date.strftime("%Y%m%d")
        deploy_dir = Constants.PS_DIR + '/' + self.args.ps_name + '-serving.ai.vip.com/' + deploy_dthm
        logging.info("debug>>> reshard export_dir is {}, deploy_dir is {}".format(export_dir, deploy_dir))
        if hdfs_exist(deploy_dir):
            hdfs_rm(deploy_dir)
        hdfs_mkdir(deploy_dir)
        run_cmd("hdfs dfs -cp {}/* {}".format(export_dir, deploy_dir))
        run_cmd("hdfs dfs -touchz {}/variables/params/_SUCCESS".format(deploy_dir))
        logging.info('debug>>> finish deploy')

    def deploy2thor(self, export_dir, deploy_dthm):
        server_name = '%s-serving.ai.vip.com' % self.args.thor_name
        deploy_dir = Constants.THORT_DIR + "/%s/%s" % (server_name, deploy_dthm)
        logging.info("debug>>> thor export_dir is {}, deploy_dir is {}".format(export_dir, deploy_dir))

        if hdfs_exist(deploy_dir):
            hdfs_rm(deploy_dir)
        hdfs_mkdir(deploy_dir + '/variables/params')

        run_cmd("hdfs dfs -cp {}/saved_model.pbtxt {}/".format(export_dir, deploy_dir))
        run_cmd("hdfs dfs -cp {}/variables/variables* {}/variables/".format(export_dir, deploy_dir))
        run_cmd("hdfs dfs -cp {}/variables/params/dense.bin {}/variables/params/".format(export_dir, deploy_dir))

        addversion_code = run_cmd("curl {add_tf_url}?name={name}\&version={dthm}\&hdfsAddr={hdfsAddr}".format(
            add_tf_url=Constants.REG_TFSERVING_URL,
            name=server_name,
            dthm=deploy_dthm,
            hdfsAddr=deploy_dir
        ))
        if addversion_code == 0:
            run_cmd("curl {restart_url}?domain={name}".format(
                restart_url=Constants.RESTART_URL,
                name=server_name
            ))

    def deploy2reshard_speed(export_dir, deploy_dthm, old_version=False):
        if old_version:
            _, export_dir = get_dthm_id(export_dir)
        deploy_dir = FLAGS.ps_dir + '/' + FLAGS.ps_name + '-serving.ai.vip.com/' + deploy_dthm
        logging.info("debug>>> reshard export_dir is {}, deploy_dir is {}".format(export_dir, deploy_dir))

        model_hdfs_fs = deploy_dir.split('//')[-1].split('/')[0]
        is_deploy_dir_exist = pa.hdfs.connect(model_hdfs_fs).exists(deploy_dir)

        if is_deploy_dir_exist:
            try:
                run_cmd("hdfs dfs -rm -r {}".format(deploy_dir))
            except Exception as e:
                logging.info(e)
        # run_cmd("hdfs dfs -mkdir -p {}".format(deploy_dir))
        # run_cmd("hdfs dfs -cp {}/* {}".format(export_dir, deploy_dir))
        #  run_cmd("hdfs dfs -touchz {}/variables/params/_SUCCESS".format(deploy_dir))
        logging.info('debug>>> finish deploy')

    def features_importance(self):
        def loop_fn(tf_config, predictions):
            feature_conf = self.conf_parser.feature_conf
            feature_conf_sparse_feat = []
            for i in list(feature_conf.sparse_feat.values()):
                feature_conf_sparse_feat += i
            mask_cols = feature_conf_sparse_feat + feature_conf.sparse_seq_feat
            logging.info("mask_cols before sort:{}".format(mask_cols))
            mask_cols.sort()
            logging.info("mask_cols after sort:{}".format(mask_cols))

            task_index = tf_config.task_index
            if tf_config.task_type == 'worker':
                task_index = task_index + 1
            feat_index = task_index + self.args.eval_index * 200  # + task_number * t_index
            if feat_index >= len(mask_cols):
                mask_col = mask_cols[0]
            else:
                mask_col = mask_cols[feat_index]

            save_path = "%s_%s_%d_%d_%s" % (self.args.task_name, tf_config.task_type,
                                            tf_config.task_index, len(tf_config.worker_cluster) + 1, mask_col)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 100000 == 0:
                        logging.info('current predict count = %d' % index)
                    logid = pred["logid"]
                    label_ctr = pred["labels_ctr"]
                    label_car = pred["labels_car"]
                    label_cvr = pred["labels_cvr"]
                    pred_ctr = pred["p_ctr"]
                    pred_car = pred["p_car"]
                    pred_cvr = pred["p_cvr"]

                    sample_pred_ctr = pred["sample_p_ctr"]
                    sample_pred_car = pred["sample_p_car"]
                    sample_pred_cvr = pred["sample_p_cvr"]

                    res = "%s\t%.1f\t%.1f\t%.1f\t%.8f\t%.8f\t%.8f\t%.8f\t%.8f\t%.8f\n" % (
                        str(logid[0], 'utf-8'),
                        label_ctr[0],
                        label_car[0],
                        label_cvr[0],
                        pred_ctr[0],
                        pred_car[0],
                        pred_cvr[0],
                        sample_pred_ctr[0],
                        sample_pred_car[0],
                        sample_pred_cvr[0],
                    )

                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            if feat_index < len(mask_cols):
                logging.info('begin transfer')
                remote_save_dir = predict_out.format(task=self.args.task_name,
                                                     dthm=dates_arr_list[0] + '_' + dates_arr_list[-1] + '_' + str(
                                                         self.args.eval_index))
                remote_save_dir = "{}/{}/{}".format(remote_save_dir, mask_col, self.args.end_date)
                if not hdfs_exist(remote_save_dir):
                    hdfs_mkdir(remote_save_dir)
                hdfs_put(remote_save_dir, save_path)
            logging.info('end')
            logging.info("worker output Finished!")

        # 提前将结果保存路径清空
        dates_arr_list = self.get_train_dates()
        predict_out = self.task_yaml["feature_importance_sample_out"]
        remote_save_dir = predict_out.format(task=self.args.task_name,
                                             dthm=dates_arr_list[0] + '_' + dates_arr_list[-1] + '_' + str(
                                                 self.args.eval_index))
        if ts.is_chief() and hdfs_exist(remote_save_dir):
            hdfs_rm(remote_save_dir)
        # 评估集
        eval_files = [self.task_yaml["data.path.features_importance"].format(one_date) for one_date in dates_arr_list]
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn_share(eval_files, self.conf_parser),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info('end')
        logging.info("worker output Finished!")

    def update_gpu_serving(self, export_dir, deploy_dthm):
        thor_domain = '%s-serving.ai.vip.com' % self.args.thor_name
        version = deploy_dthm
        saved_model_hdfs = export_dir
        convert_type = "GPU"
        warm_max_bath_size = 300
        convert_addr = "converter-v2-serving.ai.vip.com"
        report_addr = f"http://odin-serving.ai.vip.com/odin/report?name={thor_domain}&version={version}&hdfsAddr={saved_model_hdfs}&type=full&mode=atreus"
        resp = requests.get(report_addr)
        logging.info(f"update response: {resp}")
        return resp

    def upsert_v2(self):

        upsert_files = self.task_yaml["data.path.upsert"].format(self.args.dt)
        # 判断地址
        restore_model_dir = self.task_restore_dir
        self.get_save_dir_v2(self.args.dt)
        save_dir = self.save_dir

        logging.info("[DEBUG] restore model dir: {}".format(restore_model_dir))
        logging.info("[DEBUG] save_dir: {}".format(save_dir))
        logging.info("[DEBUG] upsert files: {}".format(upsert_files))

        trainer = ts.estimator.Estimator(
            model_fn=self.model_fn
        )
        trainer.train(
            lambda: dataset_utils.upsert_fn_lm(paths=upsert_files),
            params=self.conf_parser,
            save_dir=save_dir,
            restore_dir=restore_model_dir,
            save_every_n_steps=43200,
            keep_checkpoint_max=1
        )
        # ts.barrier("UPSERT_DONE", timeout_sec=3600)

        logging.info("[DEBUG] UPSERT END")
