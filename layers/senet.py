import tensorflow as tf

from layers.layer_utils import get_incoming_shape, fully_connected_layer


def build_senet(inputs, feat_num, squeeze_ratio, is_train, scope):
    input_shape = get_incoming_shape(inputs)
    assert len(
        input_shape
    ) == 3, "Incoming Tensor shape must be 3-D, not %d-D" % len(input_shape)
    inputs_average = tf.reduce_mean(inputs, axis=-1)
    scale = fully_connected_layer(inputs_average,
                                  [max(1, feat_num // squeeze_ratio), feat_num],
                                  activation=[tf.nn.relu, tf.nn.sigmoid],
                                  is_train=is_train,
                                  use_bias=True,
                                  use_bn=False,
                                  scope=scope)
    return tf.multiply(inputs, tf.expand_dims(scale, axis=-1))
