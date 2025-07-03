#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2020/11/22
# @Author  : kelvincai
# @File    : main.py
# coding=utf-8
"""main function"""
from __future__ import absolute_import, division, print_function

import logging
import time

from conf_parser.conf_parser import ConfParser
from frameworks.base_framework import BaseFramework
from utils.args import get_args

logging.basicConfig(format='%(asctime)s - %(levelname)s: %(message)s',
                    level=logging.INFO)

def batch_train_model(running_config):
    """build train model"""
    frameworker = BaseFramework(running_config)
    frameworker.batch_train()

def daily_train_model(running_config):
    """build train model"""
    frameworker = BaseFramework(running_config)
    frameworker.daily_train()

def export_model_0627(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.export_model_0627()

def export_model(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.export_model()
def export_model_quant(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.export_model_quant()

def predict(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.predict(None, None)
def predict_cread(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.predict_cread(None, None)

'''
函数功能：逐天评估一份测试集
'''
def daily_predict(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.daily_predict()

'''
函数功能：“逐天+同时”评估训练集、全量不采样测试集
'''
def daily_predict_train_sample_eval_sample(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.daily_predict_train_sample_eval_sample()
def daily_predict_train_sample_eval_sample_0627(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.daily_predict_train_sample_eval_sample_0627()
def daily_predict_train_sample_eval_sample_from_mul_file(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.daily_predict_train_sample_eval_sample_from_mul_file()
'''
函数功能：特征重要性
'''
def features_importance(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.features_importance()
def features_importance_dense(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.features_importance_dense()
'''
函数功能：快速生产每一天的train文件
'''
def daily_train_pure(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.daily_train_pure()
def daily_train_pure_from_mul_file(running_config):
    """build export model"""
    frameworker = BaseFramework(running_config)
    frameworker.daily_train_pure_from_mul_file()

def batch_train_ct_model(running_config):
    """build train model"""
    frameworker = BaseFramework(running_config)
    frameworker.batch_train_ct()
def batch_train_ct_from_mul_file(running_config):
    """build train model"""
    frameworker = BaseFramework(running_config)
    frameworker.batch_train_ct_from_mul_file()

def batch_train_ct_shuffle(running_config):
    """build train model"""
    frameworker = BaseFramework(running_config)
    frameworker.batch_train_ct_shuffle()

def get_conf_parser(args):
    running_config = ConfParser(args)
    return running_config

def upsert(running_config):
    """build train model"""
    frameworker = BaseFramework(running_config)
    frameworker.upsert_v2()


def main():
    """start main entrance"""
    args = get_args()
    running_config = get_conf_parser(args)

    start_time = time.time()
    for step in args.task_steps.split("|"):
        if step == "batch_train":
            logging.info("begin batch_train steps")
            batch_train_model(running_config)
        elif step == "daily_train":
            logging.info("begin daily_train steps")
            daily_train_model(running_config)
        elif step == "feature_importance":
            pass
        elif step == "export":
            logging.info("begin export steps")
            export_model(running_config)
        elif step == "export_0627":
            logging.info("begin export_0627 steps")
            export_model_0627(running_config)
        elif step == "export_quant":
            logging.info("begin export_quant steps")
            export_model_quant(running_config)
        elif step == "predict":
            logging.info("begin predict steps")
            predict(running_config)
        elif step == "predict_cread":
            logging.info("begin predict_cread steps")
            predict_cread(running_config)
        elif step == "daily_predict":
            logging.info("begin daily_predict steps")
            daily_predict(running_config)
        elif step == "daily_predict_train_sample_eval_sample":
            logging.info("begin daily_predict_train_sample_eval_sample steps")
            daily_predict_train_sample_eval_sample(running_config)
        elif step == "daily_predict_train_sample_eval_sample_0627":
            logging.info("begin daily_predict_train_sample_eval_sample_0627 steps")
            daily_predict_train_sample_eval_sample_0627(running_config)
        elif step == "daily_predict_train_sample_eval_sample_from_mul_file":
            logging.info("begin daily_predict_train_sample_eval_sample_from_mul_file steps")
            daily_predict_train_sample_eval_sample_from_mul_file(running_config)
        elif step == "features_importance":
            logging.info("begin features_importance steps")
            features_importance(running_config)
        elif step == "features_importance_dense":
            logging.info("begin features_importance_dense steps")
            features_importance_dense(running_config)
        elif step == "daily_train_pure":
            logging.info("begin daily_train_pure steps")
            daily_train_pure(running_config)
        elif step == "daily_train_pure_from_mul_file":
            logging.info("begin daily_train_pure_from_mul_file steps")
            daily_train_pure_from_mul_file(running_config)
        elif step == "upsert":
            logging.info("begin upsert steps")
            upsert(running_config)
        elif step == "batch_train_ct":
            logging.info("begin batch_train_ct steps")
            batch_train_ct_model(running_config)
        elif step == "batch_train_ct_from_mul_file":
            logging.info("begin batch_train_ct_from_mul_file steps")
            batch_train_ct_from_mul_file(running_config)
        elif step == "batch_train_ct_shuffle":
            logging.info("begin batch_train_ct_shuffle steps")
            batch_train_ct_shuffle(running_config)
        else:
            raise ValueError("not supported step types")
    end_time = time.time()
    logging.info("cost time: " + str(end_time - start_time))


if __name__ == "__main__":
    main()
