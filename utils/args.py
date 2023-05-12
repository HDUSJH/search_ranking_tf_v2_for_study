#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2020/11/21
# @Author  : kelvincai
# @File    : args.py
# coding=utf-8
"""parse args of input"""
import argparse


def get_args():
    """get args"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--task_steps', type=str, default="batch_train",
                        help='task_steps, support: [batch_train|daily_train|export] concat')
    parser.add_argument('--task_conf', type=str, default="tasks_20221014_08.yml",
                        help='task_conf file, must be given')
    parser.add_argument('--feature_conf', type=str, default="features_20220804.yml",
                        help='feature_file')
    parser.add_argument('--task_name', type=str, default="7556", help='task name or model name')
    parser.add_argument('--start_date', type=str, default="20201027",
                        help='train start date, like YYYYMMDD')
    parser.add_argument('--end_date', type=str, default="20201127",
                        help='train end date, like YYYYMMDD')
    parser.add_argument('--restore_dthm', type=str, default="",
                        help='restore_dthm, like YYYYMMDD_YYYYMMDD')
    parser.add_argument('--warmup_dthm', type=str, default="",
                        help='warmup_dthm, like YYYYMMDD_YYYYMMDD')
    parser.add_argument('--warmup_part', type=str, default="v1",
                        help='warmup_part, v1,v2')
    parser.add_argument('--model_fn', type=str, default="search_dcn",
                        help='model_fn, support: [search_dcn]')
    parser.add_argument('--ps_name', type=str, default="",
                        help='ps service name, e.g. search-online-ps-xxx')
    parser.add_argument('--thor_name', type=str, default="",
                        help='thor service name, e.g. thor-search-xxx')
    args, _ = parser.parse_known_args()
    return args
