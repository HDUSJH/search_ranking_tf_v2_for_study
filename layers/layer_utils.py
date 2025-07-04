import numpy as np
import tensorflow as tf
from absl import logging


def get_incoming_shape(incoming):
    """ Returns the incoming data shape """
    if isinstance(incoming, tf.Tensor):
        return incoming.get_shape().as_list()
    elif type(incoming) in [np.array, np.ndarray, list, tuple]:
        return np.shape(incoming)
    else:
        raise Exception("Invalid incoming layer.")


def fully_connected_with_bn_ahead(inputs, num_outputs, l2_reg=None, scope=None, activation_fn=tf.nn.relu,
                                  train_phase=True, kernel_initializer=None, use_bn=False,
                                  use_bias=True):
    if use_bn:
        inputs = tf.compat.v1.layers.batch_normalization(inputs, training=train_phase)
    net = tf.compat.v1.layers.dense(inputs=inputs,
                                    units=num_outputs,
                                    activation=activation_fn,
                                    use_bias=use_bias,
                                    kernel_initializer=kernel_initializer,
                                    kernel_regularizer=tf.keras.regularizers.l2(l2_reg) if l2_reg else None,
                                    name="mlp_{}".format(scope),
                                    trainable=train_phase,
                                    reuse=tf.compat.v1.AUTO_REUSE
                                    )
    return net


def fully_connected_with_bn_ahead(inputs, num_outputs, l2_reg=None, scope=None, activation_fn=tf.nn.relu, train_phase=True, kernel_initializer=None, regularizer=None, use_bn=False, use_ln=False, use_bias=True, use_name=False):
    if use_bn:
        if use_name:
            inputs = tf.compat.v1.layers.batch_normalization(inputs, training=train_phase, name=f"batch_normalization_{scope}")
        else:
            inputs = tf.compat.v1.layers.batch_normalization(inputs, training=train_phase)

    # if use_bn:
    #     inputs = tf.compat.v1.layers.batch_normalization(inputs, training=train_phase)
    if use_ln:
        inputs = tf.keras.layers.LayerNormalization(axis=-1, trainable=train_phase)(inputs)
    net = tf.compat.v1.layers.dense(inputs=inputs,
                                    units=num_outputs,
                                    activation=activation_fn,
                                    use_bias=use_bias,
                                    kernel_initializer=kernel_initializer,
                                    kernel_regularizer=tf.keras.regularizers.l2(l2_reg) if l2_reg else None,
                                    name="mlp_{}".format(scope),
                                    trainable=train_phase,
                                    reuse=tf.compat.v1.AUTO_REUSE
                                    )
    return net


def fully_connected_layer(inputs, units, activation, is_train, use_bias=True, use_bn=False, l2_reg=None, scope=None):
    if not isinstance(units, (list, tuple)):
        units = [units]

    if not isinstance(activation, (list, tuple)):
        activation = [activation] * len(units)

    assert len(units) == len(activation)
    for idx, unit in enumerate(units):
        if use_bn:
            inputs = tf.compat.v1.layers.batch_normalization(inputs,
                                                             training=is_train)
        inputs = tf.compat.v1.layers.dense(inputs,
                                           units=unit,
                                           activation=activation[idx],
                                           use_bias=use_bias,
                                           trainable=is_train,
                                           kernel_initializer=None,
                                           kernel_regularizer=tf.keras.regularizers.l2(l2_reg) if l2_reg else None,
                                           name='{}_{}'.format(scope, idx),
                                           reuse=tf.compat.v1.AUTO_REUSE)
    return inputs


def experts_layer_with_dice(shared_bottom, is_training,
                            expert_layers,
                            expert_dim,
                            l2_reg=None,
                            scope=None,
                            use_bn=False,
                            use_bias=True,
                            kernel_initializer=None):
    logging.info("start experts_layer_with_dice")
    expert_embs = []
    E = expert_dim
    logging.info("expert_layers is  : {}".format(expert_layers))#[[512, 256], [256, 128], [128, 64], [64, 32], [32, 16]]
    for i, layer in enumerate(expert_layers):
        logging.info("in loop layer is : {}".format(layer))
        logging.info("start build_fc_net")
        expert_emb = build_fc_net(shared_bottom,
                                  layer,
                                  l2_reg=l2_reg,
                                  is_training=is_training,
                                  scope='expert_{}'.format(i),
                                  use_bn=use_bn,
                                  kernel_initializer=kernel_initializer)
        expert_embs.append(expert_emb)  # [-1,E]

    experts = tf.concat(expert_embs, axis=1)  # (B, E)

    if use_bn:
        experts = tf.compat.v1.layers.batch_normalization(experts, training=is_training)
    gate = tf.compat.v1.layers.dense(inputs=shared_bottom,
                                     units=E,
                                     activation=None,  # tf.nn.softmax,
                                     use_bias=use_bias,
                                     kernel_initializer=None,
                                     kernel_regularizer=tf.keras.regularizers.l2(l2_reg) if l2_reg else None,
                                     name="gate_{}".format(scope),
                                     trainable=is_training
                                     )  # (B, E)
    gate = dice(gate, name='dice_1_{}'.format(scope), training=is_training)
    tf.compat.v1.summary.histogram("bn/gate_{}".format(scope), gate)
    expert_out = tf.multiply(gate, experts)  # (B, E)
    return expert_out


def dice(_x, axis=-1, epsilon=0.000000001, name='dice', training=True):
    alphas = tf.compat.v1.get_variable('diceAlpha_' + name, _x.get_shape()[-1],
                                       initializer=tf.constant_initializer(0.0), dtype=tf.float32, trainable=training)
    inputs_normed = tf.compat.v1.layers.batch_normalization(
        inputs=_x,
        axis=axis,
        epsilon=epsilon,
        center=False,
        scale=False,
        training=training)
    x_p = tf.sigmoid(inputs_normed)
    return alphas * (1.0 - x_p) * _x + x_p * _x


def build_fc_net(inputs, hidden_units,
                 l2_reg=None,
                 is_training=True,
                 activate=tf.nn.relu,
                 scope=None,
                 use_bn=False,
                 use_bias=True,
                 kernel_initializer=None):
    logging.info("in build_fc_net hidden_units is : {}".format(hidden_units))
    for idx, units in enumerate(hidden_units):
        if use_bn:
            inputs = tf.compat.v1.layers.batch_normalization(inputs, training=is_training)
        inputs = tf.compat.v1.layers.dense(inputs=inputs,
                                           units=units,
                                           activation=activate,
                                           use_bias=use_bias,
                                           kernel_initializer=kernel_initializer,
                                           kernel_regularizer=tf.keras.regularizers.l2(l2_reg) if l2_reg else None,
                                           name="mlp_{}_{}".format(scope, idx),
                                           trainable=is_training,
                                           reuse=tf.compat.v1.AUTO_REUSE
                                           )
        logging.info("in loop inputs is : {}".format(inputs))
    return inputs


def build_fc_nets(inputs, hidden_units,
                  l2_reg=None,
                  is_training=True,
                  activates=[],
                  scope=None,
                  use_bn=False,
                  use_bias=True,
                  kernel_initializer=None, use_name=False):
    logging.info("in senet_build_fc_nets,inputs is : {}".format(inputs))
    logging.info("in senet_build_fc_nets,hidden_units is : {}".format(hidden_units))
    logging.info("in senet_build_fc_nets,scope is : {}".format(scope))
    logging.info("in senet_build_fc_nets,use_bn is : {}".format(use_bn))
    assert len(hidden_units) == len(activates)
    for idx, units in enumerate(hidden_units):
        if use_bn:
                if use_name:
                    inputs = tf.compat.v1.layers.batch_normalization(inputs, training=is_training, name=f"batch_normalization_{scope}_{idx}")
                else:
                    inputs = tf.compat.v1.layers.batch_normalization(inputs, training=is_training)
        inputs = tf.compat.v1.layers.dense(inputs=inputs,
                                           units=units,
                                           activation=activates[idx],
                                           use_bias=use_bias,
                                           kernel_initializer=kernel_initializer,
                                           kernel_regularizer=tf.keras.regularizers.l2(l2_reg) if l2_reg else None,
                                           name="mlp_{}_{}".format(scope, idx),
                                           trainable=is_training,
                                           reuse=tf.compat.v1.AUTO_REUSE
                                           )
        logging.info("in senet_build_fc_nets,in loop inputs : {}".format(inputs))
    logging.info("in senet_build_fc_nets,end loop inputs : {}".format(inputs))
    return inputs

def build_fc_net2(inputs, hidden_units,
                 l2_reg=None,
                 is_training=True,
                 activate=tf.nn.relu,
                 scope=None,
                 use_bn=False,
                 use_bias=True,
                 kernel_initializer=None):
    for idx, units in enumerate(hidden_units):
        if use_bn:
            inputs = tf.compat.v1.layers.batch_normalization(inputs, training=is_training,name="batch_normalization_{}_{}".format(scope,idx),
                reuse=tf.compat.v1.AUTO_REUSE)
        inputs = tf.compat.v1.layers.dense(inputs=inputs,
                                           units=units,
                                           activation=activate,
                                           use_bias=use_bias,
                                           kernel_initializer=kernel_initializer,
                                           kernel_regularizer=tf.keras.regularizers.l2(l2_reg) if l2_reg else None,
                                           name="mlp_{}_{}".format(scope, idx),
                                           trainable=is_training,
                                           reuse=tf.compat.v1.AUTO_REUSE
                                           )
    return inputs

def experts_layer_with_mmoe(fc_inputs, is_training,
                            expert_layers,
                            expert_dim,
                            l2_reg=None,
                            scope=None,
                            use_bn=False,
                            use_bias=True,
                            kernel_initializer=None):
    expert_embs = []
    shared_bottom=fc_inputs
    for i, layer in enumerate(expert_layers):
        expert_emb = build_fc_net2(shared_bottom,
                                  layer,
                                  l2_reg=l2_reg,
                                  is_training=is_training,
                                  scope='expert_{}'.format(i),
                                  use_bn=use_bn,
                                  kernel_initializer=kernel_initializer)
        expert_embs.append(expert_emb)  # [-1,E]
    gate = tf.compat.v1.layers.dense(inputs=shared_bottom,
                                     units=32,
                                     use_bias=use_bias,
                                     kernel_initializer=None,
                                     name="gate_{}_1".format(scope),
                                     trainable=is_training
                                     )
    if use_bn:
      gate = tf.compat.v1.layers.batch_normalization(gate, training=is_training,name='batch_normalization_{}_gate'.format(scope))
    gate = tf.compat.v1.layers.dense(inputs=gate,
                                     units=len(expert_embs),
                                     use_bias=use_bias,
                                     kernel_initializer=None,
                                     name="gate_{}_2".format(scope),
                                     trainable=is_training
                                     )
    gate = tf.nn.softmax(gate, axis=1)
    experts_fea = tf.stack(expert_embs, axis=1)
    gate = tf.expand_dims(gate, -1)
    expert_out = tf.multiply(experts_fea, gate)
    expert_out = tf.reduce_sum(expert_out, axis=1)
    return expert_out
