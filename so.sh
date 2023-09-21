set -e

# 一些环境变量
export http_proxy=http://10.189.222.26:40404
export https_proxy=http://10.189.222.26:40404
export USE_BAZEL_VERSION=4.2.0
source /opt/rh/devtoolset-7/enable

# 安装 fepie
/usr/local/bin/pip3 install --user fepie --extra-index-url http://vip-pypi.vip.vip.com --trusted-host vip-pypi.vip.vip.com
export PATH=$PATH:/home/jenkins/.local/bin

# 更新子模块 idls
git submodule update --init --recursive

sh ./init.sh
python3 recall_pers_qvec.py
fepie compile --target recall_pair \
  --build-path recall_pair \
  --no-werror \
  --extra-file ./reranking_tess2data/conf/tesseract_config.yml \
  --extra-file ./reranking_tess2data/conf/reranking_tess2data.features.yml \
  --extra-file ./flow/flow.json \
  --extra-file ./conf/service/gnp.conf.xml \
  --extra-file ./conf/service/log.properties \
  --extra-file ./conf/service/resource.yml \
  --extra-file ./conf/service/service.yml
./reranking_tess2data/test

ls

# cli 打包
curl http://cider.tools.vipshop.com/api/release/querylatest/\\?sortBy\\=created\\ &
group\\=faas-tess-cli\\ &
repo_path\\=git@gitlab.tools.vipshop.com:tesseract/tesseract-cli.git\\ &
branch\\=origin/feature/test_for_feature_hub >res.log
downloadUrl=$(python -c 'import sys, json, io; x=json.load(io.open("res.log", encoding="UTF-8")); print(x["packages"][0]["downloadUrl"])')
sudo pip3 install http://cider.tools.vipshop.com${downloadUrl}

tesseract.py compile \
  --fepie ./result.fepie \
  --service ./conf/service/service.yml \
  --resource ./conf/service/resource.yml \
  --extra-file ./conf/service/gnp.conf.xml \
  --extra-file ./conf/service/log.properties \
  --output ./build \
  --log-file build_log

zip -j release.zip ./build/config.tess




set -e

# 一些环境变量
 export http_proxy=http://10.189.222.26:40404
 export https_proxy=http://10.189.222.26:40404
 export USE_BAZEL_VERSION=4.2.0
 source /opt/rh/devtoolset-7/enable

# 安装 fepie
# /usr/local/bin/pip3 install --user git+ssh://git@gitlab.tools.vipshop.com/ai_platform/fepie.git@feature/fix_1.3.0 --extra-index-url http://vip-pypi.vip.vip.com --trusted-host vip-pypi.vip.vip.com
/usr/local/bin/pip3 install --user fepie --extra-index-url http://vip-pypi.vip.vip.com --trusted-host vip-pypi.vip.vip.com
export PATH=$PATH:/home/jenkins/.local/bin

# 更新子模块 idls
git submodule update --init --recursive

cd ./reranking_tess2_data

sh ./init.sh
python3 reranking_tess2_data.py
fepie compile --target reranking_tess2data --build-path reranking_tess2data --no-werror  --extra-file ./reranking_tess2data/conf/tesseract_config.yml --extra-file ./reranking_tess2data/conf/reranking_tess2data.features.yml --extra-file ./flow/flow.json --extra-file ./conf/service/gnp.conf.xml --extra-file ./conf/service/log.properties --extra-file ./conf/service/resource.yml --extra-file ./conf/service/service.yml
./reranking_tess2data/test

ls

# cli 打包
curl http://cider.tools.vipshop.com/api/release/querylatest/\\?sortBy\\=created\\&group\\=faas-tess-cli\\&repo_path\\=git@gitlab.tools.vipshop.com:tesseract/tesseract-cli.git\\&branch\\=origin/feature/test_for_feature_hub > res.log
downloadUrl=`python -c 'import sys, json, io; x=json.load(io.open("res.log", encoding="UTF-8")); print(x["packages"][0]["downloadUrl"])'`
 sudo pip3 install http://cider.tools.vipshop.com${downloadUrl}
#sudo pip3 install http://cider.tools.vipshop.com/api/release/download/faas-tess-cli/1.0.0_1425/tesseract-cli-op_test.tar.gz

tesseract.py compile \
    --fepie ./result.fepie \
    --service ./conf/service/service.yml \
    --resource ./conf/service/resource.yml \
    --extra-file ./conf/service/gnp.conf.xml \
    --extra-file ./conf/service/log.properties \
    --output ./build \
    --log-file build_log

zip -j release.zip ./build/config.tess