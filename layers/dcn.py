import tensorflow as tf

from layers.layer_utils import get_incoming_shape


def build_cross_net_v2(inputs, is_train, num_layer=3):
    """
    vec: params: input_dim, time complexity: O(input_dim*num_layer)
    mat: params: input_dim*input_dim, time complexity: O(input_dim*input_dim*num_layer)
    mix: params: num_experts*(2*input_dim*low_rank+low_rank*low_rank), time complexity: O(input_dim*low_rank*num_layer*num_experts)
    """
    input_shape = get_incoming_shape(inputs)
    assert len(input_shape) == 2, "Incoming Tensor shape must be 2-D, not %d-D" % len(input_shape)

    dim = input_shape[-1]
    x0 = inputs  # (b, dim)
    xl = inputs

    kernel_type = [dim, dim]
    for i in range(num_layer):
        bias = tf.compat.v1.get_variable(
            "cross_bias_" + str(i),
            trainable=is_train,
            initializer=tf.zeros(shape=dim)
        )
        kernel = tf.compat.v1.get_variable(
            'cross_kernel_' + str(i),
            shape=tf.TensorShape(kernel_type),
            initializer=tf.compat.v1.keras.initializers.get('glorot_normal'),
            trainable=is_train,
            dtype=tf.float32
        )
        y = tf.matmul(xl, kernel, name='dcn_matmul_' + str(i)) + bias  # (b, dim)
        xl = tf.multiply(x0, y, name='dcn_mul_' + str(i)) + xl  # (b, dim)
        tf.compat.v1.summary.histogram('dcn/kernel_' + str(i), kernel)
        tf.compat.v1.summary.histogram('dcn/bias_' + str(i), bias)
    # logging.info('build_cross_net x0: %s, xl: %s' % (x0, xl))
    return xl

def build_cross_net_m(inputs, is_train, num_layer=3,mdim=512):
    """
    vec: params: input_dim, time complexity: O(input_dim*num_layer)
    mat: params: input_dim*input_dim, time complexity: O(input_dim*input_dim*num_layer)
    mix: params: num_experts*(2*input_dim*low_rank+low_rank*low_rank), time complexity: O(input_dim*low_rank*num_layer*num_experts)
    """
    input_shape = get_incoming_shape(inputs)
    assert len(input_shape) == 2, "Incoming Tensor shape must be 2-D, not %d-D" % len(input_shape)
    dim = input_shape[-1]
    x0 = inputs  # (b, dim)
    xl = inputs

    for i in range(num_layer):
        bias = tf.compat.v1.get_variable(
            "cross_bias_" + str(i),
            trainable=is_train,
            initializer=tf.zeros(shape=dim)
        )
        print(dim)
        kernel_u_type = [dim, mdim]
        kernel_v_type = [mdim, dim]
        u_kernel = tf.compat.v1.get_variable(
            'cross_kernel_u_' + str(i),
            shape=tf.TensorShape(kernel_u_type),
            initializer=tf.compat.v1.keras.initializers.get('glorot_normal'),
            trainable=is_train,
            dtype=tf.float32
          )

        v_kernel = tf.compat.v1.get_variable(
            'cross_kernel_v_' + str(i),
            shape=tf.TensorShape(kernel_v_type),
            initializer=tf.compat.v1.keras.initializers.get('glorot_normal'),
            trainable=is_train,
            dtype=tf.float32
          )
        y = tf.math.tanh(tf.matmul(tf.math.tanh(tf.matmul(xl,u_kernel)), v_kernel, name='dcn_matmul_' + str(i))) + bias
        xl = tf.multiply(x0, y, name='dcn_mul_' + str(i)) + xl  # (b, dim)
        tf.compat.v1.summary.histogram('dcn/bias_' + str(i), bias)
    # logging.info('build_cross_net x0: %s, xl: %s' % (x0, xl))
    return xl
