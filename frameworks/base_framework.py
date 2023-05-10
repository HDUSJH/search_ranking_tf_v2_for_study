#!/usr/bin/env python
# coding=utf-8

import heapq
import random
import time
from datetime import timedelta

import pyarrow as pa
import tensorflow as tf
import tensorps_tf as ts
from absl import logging

from data import dataset_utils
from utils.hdfs import hdfs_exist, hdfs_ls, hdfs_rm, hdfs_put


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

        self.task_config = conf_parser.task_yaml
        self.model_fn = conf_parser.model_fn
        self.args = conf_parser.args
        self.start_date = conf_parser.args.start_date
        self.end_date = conf_parser.args.end_date

        self.save_dthm = None

        self.checkpoint_path = self.task_config["model_dir"]
        self.saved_model_path = self.task_config["export_path"]

        self.save_dir = None

        self.date_arr = self.get_train_dates()
        self.task_restore_dir = None
        if self.args.restore_dthm != '':
            self.restore_dthm = self.args.restore_dthm
            self.task_restore_dir = self.get_restore_dir(self.restore_dthm)
        elif self.args.warmup_dthm != '':
            self.warmup_dthm = self.args.warmup_dthm
            self.task_restore_dir = self.warm_up(self.warmup_dthm)
        ts.init()
        tf.random.set_seed(42)
        logging.info("model_fn:" + str(self.args.model_fn))

    def get_save_dir(self, end):
        if self.restore_dthm is not None:
            ckp_start = self.restore_dthm.split('_')[0]
        elif self.warmup_dthm is not None:
            ckp_start = self.warmup_dthm.split('_')[0]
        else:
            ckp_start = self.start_date
        self.save_dthm = ckp_start + '_' + end
        self.save_dir = self.checkpoint_path.format(task=self.args.model_id, dthm=self.save_dthm)
        logging.info("self.save_dir:" + self.save_dir)

    def get_restore_dir(self, dthm):
        restore_dir = self.checkpoint_path.format(dthm=dthm)
        assert hdfs_exist(restore_dir) is True
        logging.info('model_dir: %s is existed' % restore_dir)
        return restore_dir

    def remove_invalid_dir(self, paths):
        res_paths = [p for p in paths if hdfs_exist(p)]
        return res_paths

    def get_train_dates(self):
        dates_arr = []
        cur_day = self.start_date
        while cur_day <= self.end_date:
            if cur_day not in self.task_config['skip_days']:
                dates_arr.append(cur_day.strftime("%Y%m%d"))
            cur_day += timedelta(days=1)
        return dates_arr

    def daily_train(self):
        for one_date in self.date_arr:
            if self.save_dir is not None:
                self.task_restore_dir = self.save_dir
            self.get_save_dir(one_date)
            train_path = self.task_config["data.path.train"].format(one_date)
            all_train_files = hdfs_ls(train_path)
            random.shuffle(all_train_files)

            assert len(all_train_files) > 10
            train_size = int(len(all_train_files) * 0.95)

            train_files = all_train_files[0:train_size]
            test_files = all_train_files[train_size:]
            predict_out = self.task_config["all_predict_out"]
            remote_save_dir = predict_out.format(task=self.args.model_id, dthm=one_date + '_' + one_date)
            if self.task_restore_dir is not None:
                self.predict(all_train_files, remote_save_dir)
            self.train(train_files)
            self.task_restore_dir = self.save_dir
            test_predict_out = self.task_config["test_predict_out"]
            remote_save_dir = test_predict_out.format(task=self.args.model_id, dthm=one_date + '_' + one_date)
            self.predict(test_files, remote_save_dir)
            self.train(test_files)

    def batch_train(self):
        train_files = []
        dates_arr = self.get_train_dates()
        end = max(dates_arr)
        self.get_save_dir(end)
        for one_date in dates_arr:
            train_files.append(self.task_config["data.path.train"].format(one_date))
        train_files = self.remove_invalid_dir(train_files)
        if not train_files:
            exit(-1)
        self.train(train_files)

    def train(self, train_files):
        if ts.is_chief() and hdfs_exist(self.save_dir):
            logging.info('train_files: {}'.format(train_files))
            hdfs_rm(self.save_dir)
        self.conf_parser.save_dthm = self.save_dthm
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.train(lambda: dataset_utils.input_fn(train_files, self.conf_parser),
                        params=self.conf_parser,
                        keep_checkpoint_max=self.task_config["keep_checkpoint_max"],
                        save_every_n_steps=self.task_config["save_every_n_steps"],
                        restore_dir=self.task_restore_dir,
                        save_dir=self.save_dir,
                        warm_start_config=None
                        )

    def predict(self, eval_files, remote_save_dir):
        def loop_fn(tf_config, predictions):
            save_path = "%s_%s_%d" % (self.args.model_id, tf_config.task_type, tf_config.task_index)
            with open(save_path, "w") as f:
                index = 0
                for pred in predictions:
                    if index % 100000 == 0:
                        logging.info(pred)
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
                        sample_pred_cvr[0])
                    if index % 10000 == 0:
                        logging.info("values is : {}".format(res))
                    f.write(res)
                    index = index + 1
                logging.info('save_path: %s, index_num: %s' % (save_path, index))
            logging.info('begin transfe`r')

            hdfs_cluster = remote_save_dir.split('//')[-1].split('/')[0]
            hdfs = pa.hdfs.connect(hdfs_cluster)
            remote_path = remote_save_dir.split('//')[-1].replace(hdfs_cluster, '')
            if not hdfs.exists(remote_save_dir):
                hdfs.mkdir(remote_save_dir)
            hdfs_put(remote_save_dir, remote_path, save_path)
            logging.info('end')
            logging.info("worker output Finished!")

        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        estimator.predict(
            input_fn=lambda: dataset_utils.input_fn(eval_files, self.conf_parser),
            restore_dir=self.task_restore_dir,  # 模型恢复路径，如指定，训练前从该路径恢复参数
            params=self.conf_parser,  # 模型配置，作为 model_fn 的 params 参数传入
            loop_fn=loop_fn
        )
        logging.info('end')
        logging.info("worker output Finished!")

    def export_model(self):
        estimator = ts.estimator.Estimator(model_fn=self.model_fn)
        export_dir = self.saved_model_path.format(task=self.args.model_id, dthm=self.save_dthm,
                                                  version=str(int(time.time())))
        logging.info("export: self.save_dir=" + str(self.save_dir))
        estimator.export_saved_model(
            lambda: dataset_utils.input_fn_serving(self.conf_parser),
            params=self.conf_parser,
            restore_dir=self.save_dir,
            export_dir=export_dir,
            use_local_ps=self.args.use_local_ps
        )

    def clean_ckp(self, reserve_days=7, reserve_months=3):
        model_path = self.checkpoint_path.format(task=self.args.model_id, dthm="")
        logging.info("model_path:" + model_path)
        cpk_dirs = hdfs_ls(model_path)
        last_ckp_of_month = {}
        reserved_month_cnt = 0
        for cpk_dir in cpk_dirs:
            dthm = cpk_dir.split('/')[-1]
            end = dthm.split('_')[1]
            cpk_month = end.substr(0, 6)  # 得拼上year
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
