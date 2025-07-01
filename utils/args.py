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
    parser.add_argument('--task_conf', type=str, default="xxx.yml",
                        help='task_conf file, must be given')
    parser.add_argument('--feature_conf', type=str, default="xxx.yml",
                        help='feature_file')
    parser.add_argument('--task_name', type=str, default="7556", help='task name or model name')
    parser.add_argument('--start_date', type=str, default="20201027",
                        help='train start date, like YYYYMMDD')
    parser.add_argument('--end_date', type=str, default="20201127",
                        help='train end date, like YYYYMMDD')
    parser.add_argument('--restore_dthm', type=str, default="",
                        help='restore_dthm, like YYYYMMDD_YYYYMMDD')
    
    parser.add_argument('--dt', type=str, default="",
                        help='dt, like 20230721')

    parser.add_argument('--hm', type=str, default="",
                        help='dt, like 0000')
    
    parser.add_argument('--restore_path', type=str, default="",
                        help='restore_path: hdfs://bipcluster08/ai/vip_searecap_reclist/user/jialin01.shen/tf_model/train/gt_base_ckp_dcn_head/20201127_20201127')
    parser.add_argument('--warmup_path', type=str, default="",
                        help='warmup_path:')

    parser.add_argument('--warmup_part', type=str, default="v1",
                        help='warmup_part, v1,v2,v3')
    parser.add_argument('--model_fn', type=str, default="search_dcn",
                        help='model_fn, support: [search_dcn]')
    parser.add_argument('--ps_name', type=str, default="",
                        help='ps service name, e.g. search-online-ps-xxx')
    parser.add_argument('--thor_name', type=str, default="",
                        help='thor service name, e.g. thor-search-xxx')
    parser.add_argument('--eval_days', type=str, default="5",
                        help='eval_days, like 5')
    parser.add_argument('--eval_index', type=int, default="0",
                        help='feature importance eval_index, default 0')
    parser.add_argument('--feature_importance', type=bool, default=False,
                        help='is feature importance assessment enabled, default False')
    parser.add_argument('--skip_dt', type=str, default="",
                        help='skip_dt, like 20231006|20231007|20231031')
    parser.add_argument('--warm_export', type=bool, default=False,
                        help='warm_export, default False')
    parser.add_argument('--save_model_n_days', type=str, default="15",
                        help='eval_days, like 15')
    parser.add_argument('--use_loss', type=str, default="MSE",help='use_loss, MSE')
    parser.add_argument('--use_calib_price', type=bool, default=False,help='use_calib_price, default False')
    parser.add_argument('--feature_importance_dense', type=bool, default=False,help='is dense feature importance assessment enabled, default False')
    parser.add_argument('--use_calib_bi_cat3', type=bool, default=False,help='use_calib_bi_cat3, default False')
    parser.add_argument('--use_top_query_num', type=int, default=0,help='use_top_query_num, default 0')
    parser.add_argument('--use_query_type', type=str, default="",help='use_query_type, like 2|3|4|5|6|7|8')
    parser.add_argument('--use_cate_level', type=int, default=0,help='use_cate_level, like 1 or 2 or 3, default 0')
    parser.add_argument('--use_add_weight_to_order_cal_loss', type=str, default=0,help='use_add_weight_to_order_cal_loss, like 1, default 0')
    parser.add_argument('--use_loss_bucket', type=str, default='buckets',help='use_loss_bucket,default buckets')



    args, _ = parser.parse_known_args()

  #  assert args.restore_dthm != ''
    return args
