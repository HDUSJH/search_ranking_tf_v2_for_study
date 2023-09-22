set -e

# 一些环境变量
export http_proxy=http://10.189.222.26:40404
export https_proxy=http://10.189.222.26:40404
export USE_BAZEL_VERSION=4.2.0
source /opt/rh/devtoolset-7/enable
export module_name=recall_pair

# 安装 fepie
# /usr/local/bin/pip3 install --user git+ssh://git@gitlab.tools.vipshop.com/ai_platform/fepie.git@feature/fix_1.3.0 --extra-index-url http://vip-pypi.vip.vip.com --trusted-host vip-pypi.vip.vip.com
/usr/local/bin/pip3 install --user fepie==1.4.2 --extra-index-url http://vip-pypi.vip.vip.com --trusted-host vip-pypi.vip.vip.com
export PATH=$PATH:/home/jenkins/.local/bin

# 更新子模块 idls
git submodule update --init --recursive

sh ./init.sh


python3 recall_pers_qvec.py

fepie compile --target ${module_name} \
  --build-path ${module_name} \
  --no-werror \
  --extra-file ./conf/service/service.yml \
  --extra-file ${module_name}/conf/tesseract_config.yml \
  --extra-file ${module_name}/conf/fe.features.yml \
  --extra-file ./flow/query_vec/flow.json \
  --extra-file ./conf/service/gnp.conf.xml \
  --extra-file ./conf/service/log.properties \
  --extra-file ./conf/service/resource.yml

# so 自测
./${module_name}/test

ls
