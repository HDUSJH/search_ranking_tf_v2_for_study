#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2020/11/02
# @Author  : jimberxin
# @File    : main.py
# coding=utf-8
"""constant variables"""


class Constants(object):
    REG_TFSERVING_URL = 'http://ai.vip.vip.com/api/noauth/open/v1/ml/server/version/add'
    RESTART_URL = 'http://ai.vip.vip.com/api/noauth/open/v1/ml/server/restart'

    PS_DIR = "hdfs://biphotdata/models/export"
    THORT_DIR = "hdfs://biphotdata/models/deploy"

    # ALL_TOWERS = ['ctr', 'car', 'cvr']
    ALL_TOWERS = ['ratio']
    TOWER2INDEX = {
        'ctr': 0,
        'car': 1,
        'cvr': 2,
    }
    TOWER2LABEL = {
        'ctr': 'is_clk',
        'car': 'is_addcart',
        'cvr': 'is_order',
    }

    TOWER2LABEL_NEW = {
        'ctr': 'is_clk',
        'car': 'is_spu_addcart',
        'cvr': 'is_spu_order',
    }

    TOWER2LABEL_ROUGH = {
        'ctr': 'label',
        'car': 'car',
        'cvr': 'cvr',
    }

    TOWER2LABEL_UNIFIED = {
        'ctr': 'is_click',
        'car': 'is_spu_addcart',
        'cvr': 'is_spu_order',
        'ratio': 'ratio',
        'ratio_add': 'ratio_add',
        'ratio_order': 'ratio_order',
        'ratio_click': 'ratio_click',

    }
