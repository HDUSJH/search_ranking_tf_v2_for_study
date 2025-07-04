import tensorflow as tf
from absl import logging
from layers.layer_utils import get_incoming_shape, build_fc_nets


def build_senet(inputs, is_training, squeeze_ratio=8, senet_op='mean', kernel_initializer=None, scope=None):
    """
    shape of inputs: [batch_size, feat_num, embedding_size]
    """
    input_shape = get_incoming_shape(inputs)
    assert len(input_shape) == 3, "Incoming Tensor shape must be 3-D, not %d-D" % len(input_shape)
    if senet_op == 'max':
        inputs_avg = tf.reduce_max(inputs, axis=-1)
    elif senet_op == 'min':
        inputs_avg = tf.reduce_min(inputs, axis=-1)
    elif senet_op == 'mean':
        inputs_avg = tf.reduce_mean(inputs, axis=-1)
    else:
        raise ValueError("Unknown senet_op: %s" % senet_op)

    feat_num = input_shape[1]
    scale = build_fc_nets(inputs_avg,
                          [max(1, feat_num // squeeze_ratio), feat_num],
                          l2_reg=None,
                          is_training=is_training,
                          activates=[tf.nn.relu, tf.nn.sigmoid],
                          scope=scope,
                          use_bn=False,
                          kernel_initializer=kernel_initializer
                          )
    tf.compat.v1.summary.histogram(scope + '_scale', scale)
    embs = tf.multiply(inputs, tf.expand_dims(scale, axis=-1))
    return embs

def build_senet_v2(inputs, is_training, batch_size, squeeze_ratio=8, senet_op='mean', kernel_initializer=None, scope=None):

    input_lst=[]
    feat_lst=[]
    for i in inputs:
        logging.info("in loop inputs : {}".format(i))
        """
        shape of i: [batch_size, feat_num, embedding_size]
        """
        if senet_op == 'max':
            inputs_avg = tf.reduce_max(i, axis=-1)
        elif senet_op == 'min':
            inputs_avg = tf.reduce_min(i, axis=-1)
        elif senet_op == 'mean':
            inputs_avg = tf.reduce_mean(i, axis=-1)
        else:
            raise ValueError("Unknown senet_op: %s" % senet_op)
        logging.info("in loop inputs_avg : {}".format(inputs_avg))
        input_lst.append(inputs_avg)
        logging.info("in loop input_lst : {}".format(input_lst))
        feat_lst.extend([get_incoming_shape(i)[2]] * get_incoming_shape(i)[1])
        logging.info("in loop feat_lst : {}".format(feat_lst))
    flat_inputs=tf.concat(input_lst,axis=1)
    logging.info("after loop flat_inputs : {}".format(flat_inputs))#Tensor("concat_97:0", shape=(None, 266), dtype=float32)
    #input_shape = get_incoming_shape(flat_inputs)
    #assert len(input_shape) == 3, "Incoming Tensor shape must be 3-D, not %d-D" % len(input_shape)
    feat_num = len(feat_lst)
    logging.info("after loop feat_num : {}".format(feat_num))#266
    scale = build_fc_nets(flat_inputs,[max(1, feat_num // squeeze_ratio), feat_num],
                          l2_reg=None,is_training=is_training,activates=[tf.nn.relu, tf.nn.sigmoid],scope=scope,use_bn=False,kernel_initializer=kernel_initializer)
    tf.compat.v1.summary.histogram(scope + '_scale', scale)
    logging.info("before,scale: {}".format(scale))#Tensor("mlp_senet_sparse_1/Sigmoid:0", shape=(None, 266), dtype=float32)
    scale2=tf.repeat(scale,feat_lst,axis=-1)
    logging.info("after,scale2: {}".format(scale2))#Tensor("Repeat/GatherV2:0", shape=(None, 3869), dtype=float32)
    embs = tf.multiply(tf.concat([tf.reshape(i,[batch_size,-1]) for i in inputs],axis=-1), scale2)
    #embs=tf.compat.v1.Print(embs,[tf.shape(scale),tf.shape(scale2),tf.shape(embs)],message="se:")

    return embs
