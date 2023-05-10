import tensorflow as tf
import tensorps_tf as ts


def get_optimizer(optimizer, lr):
    optimizer_type = optimizer
    if optimizer_type == 'Adam':
        optimizer = ts.optimizer.Adam(learning_rate=lr)
    elif optimizer_type == 'Sgd':
        optimizer = ts.optimizer.SGD(learning_rate=lr)
    else:
        optimizer = ts.optimizer.Adam(learning_rate=lr)
    return optimizer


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
