#!/usr/bin/env bash

dir=$(dirname $0)

# 安装 需要的库
pip3 install pyyaml=='5.3.1' --user -i http://pypi.vip.vip.com/simple --trusted-host pypi.vip.vip.com
pip3 install absl-py=='0.11.0' --user -i http://pypi.vip.vip.com/simple --trusted-host pypi.vip.vip.com
pip3 install pyarrow=='5.0.0' --user -i http://pypi.vip.vip.com/simple --trusted-host pypi.vip.vip.com
pip3 install arrow=='1.2.0' --user -i http://pypi.vip.vip.com/simple --trusted-host pypi.vip.vip.com

#改成自己的oa name
oa_user_name="karl01.mo"

#train_path=/home/mlp/notebooks/${oa_user_name}/project/rank_query_rt/search_ranking_tf_v2
train_path=/home/mlp/notebooks/tom.zhou/code_gpu_csr/search_ranking_tf_v2

export PYTHONPATH=${train_path}

cmd=$@

echo "##cmd is ${cmd}##"

export PS_CLIENT_TIMEOUT_MS=3600000

export GRPC_ARG_KEEPALIVE_TIME_MS=5000
export GRPC_ARG_KEEPALIVE_PERMIT_WITHOUT_CALLS=1
export GRPC_ARG_HTTP2_MAX_PINGS_WITHOUT_DATA=0
sleep 10
python3 ${train_path}/main.py ${cmd} 2>&1 | tee /apps/logs/train.log; exit ${PIPESTATUS[0]}
