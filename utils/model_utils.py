import tensorflow as tf
import tensorps_tf as ts
from absl import logging


def get_optimizer(optimizer, lr):
    optimizer_type = optimizer
    if optimizer_type == 'Adam':
        optimizer = ts.optimizer.Adam(learning_rate=lr)
    elif optimizer_type == 'Sgd':
        optimizer = ts.optimizer.SGD(learning_rate=lr)
    else:
        optimizer = ts.optimizer.Adam(learning_rate=lr)
    return optimizer

def extract_fea(features,key,mode,seq_len):
    CSR_INDEX_POSTFIX = "_index"
    CSR_OFFSET_POSTFIX = "_offset"
    if mode == "serving":
        # 逻辑:推理时将ids转化成csr格式的fea_ids
        # fea_ids = SimpleCSRFeature(
        #         features[f"{key}{CSR_INDEX_POSTFIX}"],
        #         features[f"{key}{CSR_OFFSET_POSTFIX}"])
        fea_ids = features[key]
        #Tensor("Reshape_263:0", shape=(None, 50), dtype=int64) or shape=(None, 200)
        fea_ids = tf.reshape(fea_ids, shape=[-1, seq_len])
    else:
        # 逻辑:非推理时将ids回退成普通格式的fea_ids
        # 注释:csr格式的样本会input_fn的时候解析，所以同样不需要做额外处理
        fea_ids = features[key]
    return fea_ids


def remove_laji_feas(features, attn_feature_list, need_remove_feature_list, mode):
    CSR_INDEX_POSTFIX = "_index"
    CSR_OFFSET_POSTFIX = "_offset"
    attn_feas = {}
    feas = {}

    if mode == "serving":
        # attn_feature_list2 = []
        # attn_feature_list2.extend([k + CSR_INDEX_POSTFIX for k in attn_feature_list])
        # attn_feature_list2.extend([k + CSR_OFFSET_POSTFIX for k in attn_feature_list])
        # redund_attn_feas2 = []
        # redund_attn_feas2.extend([k + CSR_INDEX_POSTFIX for k in redund_attn_feas])
        # redund_attn_feas2.extend([k + CSR_OFFSET_POSTFIX for k in redund_attn_feas])
        # 非csr的
        attn_feature_list2 = attn_feature_list
        redund_attn_feas2 = need_remove_feature_list
    else:
        attn_feature_list2 = attn_feature_list
        redund_attn_feas2 = need_remove_feature_list
    # fenlei
    # for k, v in features.items():
    #     if k in redund_attn_feas2:
    #         attn_feas[k] = v
    #         feas[k] = v
    #     elif k in attn_feature_list2:
    #         attn_feas[k] = v
    #     else:
    #         feas[k] = v
    for k, v in features.items():
        if k in attn_feature_list2:
            attn_feas[k] = v
            feas[k] = v
        elif k in redund_attn_feas2:
            logging.info("{} need remove".format(k))
        else:
            feas[k] = v
    return feas, attn_feas


def safe_log_sigmoid(logits):
    zeros = tf.zeros_like(logits, dtype=logits.dtype)
    cond = (logits >= zeros)
    relu_logits = tf.where(cond, logits, zeros)
    neg_abs_logits = tf.where(cond, -logits, logits)
    return tf.negative(relu_logits - logits + tf.math.log1p(tf.exp(neg_abs_logits)))


def get_sample_logits(logits, sample_rate, sample_bias=0.0):
    return tf.cond(tf.less(sample_bias, 1e-6),
                   lambda: tf.add(logits, tf.negative(tf.math.log(sample_rate))),
                   lambda: tf.add(safe_log_sigmoid(logits), tf.negative(tf.math.log(sample_rate))),
                   )

def get_sample_logits_v2(logits, sample_rate, sample_bias=0.0):
    return tf.add(logits, tf.negative(tf.math.log(sample_rate)))

################## 每次训练完都按照特征来定义variable和恢复variable ##############
def _op_name(tensor_name):
    return tensor_name.split(':')[0]


class SaveVariableHook(tf.estimator.SessionRunHook):

    def __init__(self, var_split_map, sparse_24_map, sparse_12_map, sparse_seq_map, _mlp_nums, _l2_reg,
                 kernel_initializer):
        self._var_split_map = var_split_map
        self._sparse_24_map = sparse_24_map
        self._sparse_12_map = sparse_12_map
        self._sparse_seq_map = sparse_seq_map
        self._feat_weight = {}
        self._mlp_nums = _mlp_nums
        self._l2_reg = _l2_reg
        self._kernel_initializer = kernel_initializer

    def begin(self):

        # 遍历特征目前所有使用的24、12、24特征
        for feat_name, (begin, end) in self._sparse_24_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name] = feature_weight

        for feat_name, (begin, end) in self._sparse_12_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name] = feature_weight

        for feat_name, (begin, end) in self._sparse_seq_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name] = feature_weight

        # 找到所有特征对应的variable
        #     self._feat_weight = {_op_name(var.name).split('FeWeight_')[-1]:var for var in tf.compat.v1.global_variables() if _op_name(var.name).split('_')[0]=='FeWeight'}

        # 找到mlp大矩阵
        self._var_list = [
            var for var in tf.compat.v1.global_variables()
            if _op_name(var.name) in self._var_split_map]

        self._assign_dict = {}

        self._sync_var = ts.init_variables(list(self._feat_weight.values()), overwrite=True)

        # 遍历feature_list，将placeholder、特征对应的variable、assign op、feature的beigin和end记录到map中
        for var in self._var_list:
            for feat_name, (begin, end) in self._sparse_24_map.items():
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)

                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))

            for feat_name, (begin, end) in self._sparse_12_map.items():
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)
                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))

            for feat_name, (begin, end) in self._sparse_seq_map.items():
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)
                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))

    def end(self, session):
        #   def after_create_session(self, session, coord):
        for var in self._var_list:
            # with tf.compat.v1.Session() as sess:
            _var_value = session.run(var)
            count = 0
            for k, v in self._assign_dict.items():
                count += 1
                placeholder = v[0]
                #   var = v[1]
                assign_op = v[2]
                begin, end = v[3]
                # `w` 必须是一个 2 维张量
                assert len(var.shape.as_list()) == 2

                # 这是抽取的检测权重是否一致的特征
                if k == 'sparse_601':
                    logging.info("debug >>>>>> save: the sparse_601 is {} ".format(_var_value[begin:end, :]))
                if count % 20 == 0:
                    logging.info("assign variable ............, count:{}".format(count))
                session.run(assign_op, feed_dict={placeholder: _var_value[begin:end, :]})

        session.run(self._sync_var)


###################这里是针对的wamup模型中已经有variable变量了，对于存在的variable，就restore############################

class RestoreVariableHookFromVariable(tf.estimator.SessionRunHook):

    def __init__(self, var_split_map, sparse_24_map, sparse_12_map, sparse_seq_map, _mlp_nums, _l2_reg,
                 kernel_initializer):
        #  self._warm_start_var_split_map = warm_start_var_split_map
        self._var_split_map = var_split_map
        self._sparse_24_map = sparse_24_map
        self._sparse_12_map = sparse_12_map
        self._sparse_seq_map = sparse_seq_map
        self._feat_weight = []
        self._mlp_weight = None
        self._mlp_nums = _mlp_nums
        self._l2_reg = _l2_reg
        self._test_weight = None
        self._print_op = None
        self._kernel_initializer = kernel_initializer

    def begin(self):

        # 遍历特征目前所有使用的24、12、24特征
        for feat_name, (begin, end) in self._sparse_24_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight.append(feature_weight)

        for feat_name, (begin, end) in self._sparse_12_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)
            self._feat_weight.append(feature_weight)

            # if feat_name == 'sparse_601':
            #     self._test_weight = feature_weight
            #   self._print_op = tf.compat.v1.Print(self._test_weight, [self._test_weight])

        for feat_name, (begin, end) in self._sparse_seq_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)
            self._feat_weight.append(feature_weight)

        self._all_fe_map = {}

        self._all_fe_map.update(self._sparse_24_map)
        self._all_fe_map.update(self._sparse_12_map)
        self._all_fe_map.update(self._sparse_seq_map)

        var_to_restore = [
            var for var in tf.compat.v1.global_variables()
            if _op_name(var.name).split('FeWeight_')[-1] in self._all_fe_map
        ]

        logging.info("debug >>>>> the feature weight is {}".format(var_to_restore))

        # 将所有weight concat起来
        self._mlp_weight = tf.concat(self._feat_weight, axis=0)

        logging.info("debug >>>> the self._feat_weight is {}".format(self._feat_weight))
        logging.info("debug >>> the concat shape is {}".format(self._mlp_weight))

        # mlp权重
        var_list = [
            var for var in tf.compat.v1.global_variables()
            if _op_name(var.name) in self._var_split_map
        ]

        # 将修改后的参数同步到 PS
        self._sync_var = ts.init_variables(var_list, overwrite=True)
        #     self._sync_var_mlp = ts.init_variables(self._mlp_weight, overwrite=True)
        # 对 variable 赋值
        self._assign_dict = {}
        for v in var_list:
            placeholder = tf.compat.v1.placeholder(shape=v.shape, dtype=v.dtype)
            self._assign_dict[_op_name(v.name)] = (placeholder, v,
                                                   v.assign(placeholder))

    def after_create_session(self, session, coord):
        with coord.stop_on_exception():
            for k, v in self._assign_dict.items():
                placeholder = v[0]
                var = v[1]
                assign_op = v[2]
                # `w` 必须是一个 2 维张量
                assert len(var.shape.as_list()) == 2

                _mlp_weight_value = session.run(self._mlp_weight)

                # a = session.run(self._print_op)
                #    b = session.run(self._test_weight)
                session.run(assign_op, feed_dict={placeholder: _mlp_weight_value})

        #   logging.info("restore sample: the sparse_601 feature weight is {}".format(b[:,:]))

        # 同步 variable 到 PS 上
        session.run(self._sync_var)
#     session.run(self._sync_var)


class SaveVariableHook_v2(tf.estimator.SessionRunHook):

    def __init__(self, var_split_map, sparse_24_map, sparse_12_map, sparse_seq_map,upsert_feat_map,upsert_seq_feat_p2_map,upsert_seq_feat_p3_map,_mlp_nums, _l2_reg,
                 kernel_initializer):
        self._var_split_map = var_split_map
        self._sparse_24_map = sparse_24_map
        self._sparse_12_map = sparse_12_map
        self._sparse_seq_map = sparse_seq_map
        self._upsert_feat_map = upsert_feat_map
        self._upsert_seq_feat_p2_map = upsert_seq_feat_p2_map
        self._upsert_seq_feat_p3_map = upsert_seq_feat_p3_map
        self._feat_weight = {}
        self._mlp_nums = _mlp_nums
        self._l2_reg = _l2_reg
        self._kernel_initializer = kernel_initializer

    def begin(self):

        # 遍历特征目前所有使用的24、12、24特征
        for feat_name, (begin, end) in self._sparse_24_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name] = feature_weight

        for feat_name, (begin, end) in self._sparse_12_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name] = feature_weight

        for feat_name, (begin, end) in self._sparse_seq_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name] = feature_weight

        for feat_name, (begin, end) in self._upsert_feat_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}_llm".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}_llm".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name+"_llm"] = feature_weight

        for feat_name, (begin, end) in self._upsert_seq_feat_p2_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}_llm_p2".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}_llm_p2".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name+"_llm_p2"] = feature_weight

        for feat_name, (begin, end) in self._upsert_seq_feat_p3_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}_llm_p3".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}_llm_p3".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight[feat_name+"_llm_p3"] = feature_weight

        # 找到所有特征对应的variable
        #     self._feat_weight = {_op_name(var.name).split('FeWeight_')[-1]:var for var in tf.compat.v1.global_variables() if _op_name(var.name).split('_')[0]=='FeWeight'}

        # 找到mlp大矩阵

        self._var_list = [
            var for var in tf.compat.v1.global_variables()
            if _op_name(var.name) in self._var_split_map]
        
        #[DEBUG]看看大矩阵里面是什么
        logging.info("Debug >>>>>>>>>>>> self._var_list begin")
        logging.info("{}".format(self._var_list))
        logging.info("Debug >>>>>>>>>>>> self._var_list end")

        self._assign_dict = {}

        self._sync_var = ts.init_variables(list(self._feat_weight.values()), overwrite=True)

        # 遍历feature_list，将placeholder、特征对应的variable、assign op、feature的beigin和end记录到map中
        for var in self._var_list:
            for feat_name, (begin, end) in self._sparse_24_map.items():
                #[DEBUG]看看每一个
                logging.info("Debug >>>>>>>>>>>> self._var_list begin")
                logging.info("{}".format(self._var_list))
                logging.info("Debug >>>>>>>>>>>> self._var_list end")
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)

                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))

            for feat_name, (begin, end) in self._sparse_12_map.items():
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)
                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))

            for feat_name, (begin, end) in self._sparse_seq_map.items():
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)
                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))
                
            for feat_name, (begin, end) in self._upsert_feat_map.items():
                feat_name += "_llm"
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)
                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))

            for feat_name, (begin, end) in self._upsert_seq_feat_p2_map.items():
                feat_name += "_llm_p2"
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)
                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))

            for feat_name, (begin, end) in self._upsert_seq_feat_p3_map.items():
                feat_name += "_llm_p3"
                placeholder = tf.compat.v1.placeholder(shape=self._feat_weight[feat_name].shape,
                                                       dtype=self._feat_weight[feat_name].dtype)
                self._assign_dict[feat_name] = (
                    placeholder, self._feat_weight[feat_name], self._feat_weight[feat_name].assign(placeholder),
                    (begin, end))


    def end(self, session):
        #   def after_create_session(self, session, coord):
        for var in self._var_list:
            # with tf.compat.v1.Session() as sess:
            _var_value = session.run(var)
            count = 0
            # logging.info("debug >>>>>> [debug] self._assign_dict is {} ".format(self._assign_dict))
            for k, v in self._assign_dict.items():
                count += 1
                # logging.info("debug >>>>>> [debug] k is {} ".format(k))
                placeholder = v[0]
                #   var = v[1]
                assign_op = v[2]
                begin, end = v[3]
                # `w` 必须是一个 2 维张量
                assert len(var.shape.as_list()) == 2

                # 这是抽取的检测权重是否一致的特征
                if k == 'sparse_602_llm':
                    logging.info("debug >>>>>> save: the sparse_602_llm is {} ".format(_var_value[begin:end, :]))
                if count % 20 == 0:
                    logging.info("assign variable ............, count:{}".format(count))
                session.run(assign_op, feed_dict={placeholder: _var_value[begin:end, :]})

        session.run(self._sync_var)


###################这里是针对的wamup模型中已经有variable变量了，对于存在的variable，就restore############################

class RestoreVariableHookFromVariable_v2(tf.estimator.SessionRunHook):

    def __init__(self, var_split_map, sparse_24_map, sparse_12_map, sparse_seq_map,upsert_feat_map,upsert_seq_feat_p2_map,upsert_seq_feat_p3_map,_mlp_nums, _l2_reg,
                 kernel_initializer):
        #  self._warm_start_var_split_map = warm_start_var_split_map
        self._var_split_map = var_split_map
        self._sparse_24_map = sparse_24_map
        self._sparse_12_map = sparse_12_map
        self._sparse_seq_map = sparse_seq_map
        self._upsert_feat_map = upsert_feat_map
        self._upsert_seq_feat_p2_map = upsert_seq_feat_p2_map
        self._upsert_seq_feat_p3_map = upsert_seq_feat_p3_map
        self._feat_weight = []
        self._mlp_weight = None
        self._mlp_nums = _mlp_nums
        self._l2_reg = _l2_reg
        self._test_weight = None
        self._print_op = None
        self._kernel_initializer = kernel_initializer

    def begin(self):

        # 遍历特征目前所有使用的24、12、24特征
        for feat_name, (begin, end) in self._sparse_24_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight.append(feature_weight)

        for feat_name, (begin, end) in self._sparse_12_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)
            self._feat_weight.append(feature_weight)

            # if feat_name == 'sparse_601':
            #     self._test_weight = feature_weight
                # self._print_op = tf.compat.v1.Print(self._test_weight, [self._test_weight])

        for feat_name, (begin, end) in self._sparse_seq_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)
            self._feat_weight.append(feature_weight)

        for feat_name, (begin, end) in self._upsert_feat_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}_llm".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}_llm".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)
            
            self._feat_weight.append(feature_weight)

            if feat_name == 'sparse_602':
                self._test_weight = feature_weight

        for feat_name, (begin, end) in self._upsert_seq_feat_p2_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}_llm_p2".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}_llm_p2".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)
            
            self._feat_weight.append(feature_weight)

        for feat_name, (begin, end) in self._upsert_seq_feat_p3_map.items():
            with tf.compat.v1.variable_scope("FeWeight_{}_llm_p3".format(feat_name), reuse=tf.compat.v1.AUTO_REUSE):
                feature_weight = tf.compat.v1.get_variable(
                    name="FeWeight_{}_llm_p3".format(feat_name),
                    shape=[end - begin, self._mlp_nums],
                    dtype=tf.float32,
                    regularizer=tf.keras.regularizers.l2(self._l2_reg) if self._l2_reg else None,
                    initializer=tf.compat.v1.keras.initializers.get(
                        self._kernel_initializer) if self._kernel_initializer else None)

            self._feat_weight.append(feature_weight)

        self._all_fe_map = {}

        self._all_fe_map.update(self._sparse_24_map)
        self._all_fe_map.update(self._sparse_12_map)
        self._all_fe_map.update(self._sparse_seq_map)
        self._all_fe_map.update(self._upsert_feat_map)
        self._all_fe_map.update(self._upsert_seq_feat_p2_map)
        self._all_fe_map.update(self._upsert_seq_feat_p3_map)

        var_to_restore = [
            var for var in tf.compat.v1.global_variables()
            if _op_name(var.name).split('FeWeight_')[-1] in self._all_fe_map
        ]

        logging.info("debug >>>>> the feature weight is {}".format(var_to_restore))

        # 将所有weight concat起来
        self._mlp_weight = tf.concat(self._feat_weight, axis=0)

        logging.info("debug >>>> the self._feat_weight is {}".format(self._feat_weight))
        logging.info("debug >>> the concat shape is {}".format(self._mlp_weight))

        # mlp权重
        var_list = [
            var for var in tf.compat.v1.global_variables()
            if _op_name(var.name) in self._var_split_map
        ]

        # 将修改后的参数同步到 PS
        self._sync_var = ts.init_variables(var_list, overwrite=True)
        #     self._sync_var_mlp = ts.init_variables(self._mlp_weight, overwrite=True)
        # 对 variable 赋值
        self._assign_dict = {}
        for v in var_list:
            placeholder = tf.compat.v1.placeholder(shape=v.shape, dtype=v.dtype)
            self._assign_dict[_op_name(v.name)] = (placeholder, v,
                                                   v.assign(placeholder))

    def after_create_session(self, session, coord):
        with coord.stop_on_exception():
            for k, v in self._assign_dict.items():
                placeholder = v[0]
                var = v[1]
                assign_op = v[2]
                # `w` 必须是一个 2 维张量
                assert len(var.shape.as_list()) == 2

                _mlp_weight_value = session.run(self._mlp_weight)

                # a = session.run(self._print_op)
                #    b = session.run(self._test_weight)
                session.run(assign_op, feed_dict={placeholder: _mlp_weight_value})

        # logging.info("restore sample: the sparse_602_llm feature weight is {}".format(b[:,:]))

        # 同步 variable 到 PS 上
        session.run(self._sync_var)
#     session.run(self._sync_var)
