# 重构embedding_look_up，支持severing、csr、padding_cols、ts、fea_ids、reduce_combine等功能的接口定向
import tensorflow as tf
import tensorps_tf as tensorps
from absl import logging

def sparse_embedding_lookup(
        params,
        ids,
        name,
        batch_size,
        mode,
        is_level0):
    if mode == "serving":
        ids = tf.reshape(ids, shape=[-1, 1])
    embedding = tensorps.embedding_lookup_ops.embedding_lookup(
        params=params,
        ids=ids,
        name=name)
    if mode == "serving" and is_level0:
        embedding = tf.tile(embedding, [batch_size, 1, 1], name='tile_{}'.format(name))
    return embedding


def sparse_seq_embedding_lookup(
        params,
        ids,
        name,
        ts,
        batch_size,
        mode,
        seq_len,
        is_level0,
        emb_dim,
        reduce_combiner,
        sample_type='csr',
        is_reduce=False):
    """
    函数sparse_seq_emb_lookup功能:
    用于指定序列特征使用ids作为key去检索params(embedding_table)这个字典。

    通常来说ids应该是形如[batch_size,seq_len]的格式,实际上是ids_list,含有seq_len个ids
    对于csr样本(仅保留非0元素以节省存储)来说,ids有真实值和索引值,
    形如真实值[batch_size,real_seq_len],索引值[batch_size,1]其中1维是真实长度信息。

    返回值是一个tensor,是ids对应的value,一般称为embdedding。

    参数说明:
    params: 被检索的embedding table
    ids: 检索的key,有csr格式和非csr格式,默认支持csr格式
    name: embedding的命名,不建议重复命名,但是系统会支持重复命名并自动化添加后缀
    ts: 时间戳,每次检索的时候,都会更新params中ids-embbeding的时间戳,用于特征淘汰
    batch_size:用于指定embdedding的第一个维度,常用于severing中做reshape
    mode:指模型服务的模式,传参来自estimator的mode,例如调用estimator的train则会启用'train'模式
            train:模型训练
            predict:模型预测
            severing:模型服务,线上真实服务
    seq_len:用于padding的序列特征长度
    is_level0: 判断该特征是否只有user信息,Ture的时候会tile batch_size次用于和item信息做广播
    emb_dim:单个ids对应的emb_dim的维度
    reduce_combiner:pooling方式
            'mean':mean_pooling,会除以非0元素个数,仅仅支持csr样本
            'padding_mean':padding_mean_pooling,统一除以seq_len
            'sum':sum_pooling
            'none':不做pooling
    sample_type:样本类型
            'csr':csr格式样本
            'normal':普通样本
    is_reduce:是否缩减特征维度
    """

    """
    ct2_list_emb = sparse_seq_embedding_lookup(attn_seq_emb_variable_8,ct2_list,'attn_seq_emb_lookup_ct2_list_emb',0, batch_size, mode,task_yaml['sparse_seq_behavior_len'],1,8,None,'normal',False)
    """

    logging.info("ids : {}".format(ids))
    logging.info("seq_len : {}".format(seq_len))
    logging.info("reduce_combiner : {}".format(reduce_combiner))
    logging.info("is_reduce : {}".format(is_reduce))

    # severing模式,severing默认是csr格式,识别lv0特征做tile
    # 自动做pooling
    if mode == "serving" and is_reduce:
        logging.info("it is {},,{}".format(mode,is_reduce))
        embedding = tensorps.embedding_lookup_ops.embedding_lookup(
            params=params,
            ids=ids,
            name=name,
            padding_cols=seq_len,
            reduce_combiner=reduce_combiner)
        embedding = tf.reshape(embedding, [-1, 1, emb_dim])
        if is_level0:
            embedding = tf.tile(embedding, [batch_size, 1, 1], name='tile_{}'.format(name))

    # severing模式,severing默认是csr格式,自动识别lv0特征做tile
    # 不自动做pooling
    elif mode == "serving" and not is_reduce:
        logging.info("it is {},,{}".format(mode,is_reduce))
        embedding = tensorps.embedding_lookup_ops.embedding_lookup(
            params=params,
            ids=ids,
            name=name,
            padding_cols=seq_len)
        if is_level0:
            embedding = tf.tile(embedding, [batch_size, 1, 1], name='tile_{}'.format(name))

    # 非severing模式,样本以tfrecord格式组织，无需tile lv0特征
    # csr格式样本和normal样本逻辑合并，csr样本需要做padding，否则获取的embeding不会是同一份shape而会是csr样本里面的key的shape
    # 自动做pooling
    elif mode != "serving" and is_reduce:
        logging.info("it is {},,{}".format(mode,is_reduce))
        # 非csr情况下，不支持padding_mean,需要转换成mean
        if sample_type != 'csr' and reduce_combiner == 'padding_mean':
            reduce_combiner = 'mean'
        embedding = tensorps.embedding_lookup_ops.embedding_lookup(
            params=params,
            ids=ids,
            name=name,
            reduce_axis=1,
            reduce_combiner=reduce_combiner,
            reduce_keep_dims=True,
            padding_cols=seq_len if sample_type == 'csr' else None)
        if reduce_combiner == 'padding_mean' or reduce_combiner == 'mean':
            embedding = tf.reshape(embedding, [-1, 1, emb_dim])
    # 非severing模式,样本以tfrecord格式组织，无需tile lv0特征
    # csr格式样本和normal样本逻辑合并，csr样本需要做padding，否则获取的embeding不会是同一份shape而会是csr样本里面的key的shape
    # 不自动做pooling
    elif mode != "serving" and not is_reduce:
        logging.info("it is {},,{}".format(mode,is_reduce))
        # embedding = tensorps.embedding_lookup_ops.embedding_lookup(params=params,ids=ids,name=name,padding_cols=seq_len if sample_type == 'csr' else None)
        embedding = tensorps.embedding_lookup_ops.embedding_lookup(params=params,ids=ids,name=name,padding_cols=seq_len)

    return embedding
