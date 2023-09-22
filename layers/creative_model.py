import tensorflow as tf

from layers.layer_utils import get_incoming_shape, build_fc_nets, fully_connected_with_bn_ahead, experts_layer_with_dice
from absl import logging
import tensorps_tf as ts
from layers.senet import build_senet
def build_creative_task(features, emb_variables, mode, main_tower_expert_out_dict, main_tower_logit_dict, conf_parser):
    
    logging.info("the emb_variables is {}".format(emb_variables))
    
    """
    shape of inputs: [batch_size, feat_num, embedding_size]
    """

    feature_conf = conf_parser.feature_conf
    level0_feats = conf_parser.feature_conf.feature_type_dict['level0_feats']
    goods_id_sparse_id = feature_conf.feature_type_dict['goods_id'][0]
    task_yaml = conf_parser.task_yaml
    batch_size = tf.shape(features[goods_id_sparse_id])[0]
    is_train = (mode == "train")
    if task_yaml['kernel_initializer'] != '':
        kernel_initializer = tf.compat.v1.keras.initializers.get(task_yaml['kernel_initializer'])
    else:
        kernel_initializer = None
    ###############################################################################################
    # 分离level 1中的图片特征
    IMG_FEATURE_LIST = ["sparse_2001", "sparse_2002", "sparse_2003", "sparse_2004", "sparse_2005", "sparse_2006",
                        "sparse_2007", "sparse_2008", "sparse_2009", "sparse_2010", "sparse_2011", "sparse_2012",
                        "sparse_2013", "sparse_2014", "sparse_2015",
                        #     "dense_seq_2017",
                        "sparse_2101", "sparse_2103", "sparse_2104", "sparse_2106", "sparse_2107", "sparse_2109",
                        "sparse_2110",
                        "sparse_2112", "sparse_2113", "sparse_2115", "sparse_2116", "sparse_2118", "sparse_2119",
                        "sparse_2201", "sparse_2202", "sparse_2203", "sparse_2204", "sparse_2205", "sparse_2206",
                        "sparse_2207", "sparse_2208", "sparse_2211"]
    IMG_L0_FEATURE_LIST_BOTH = ["sparse_1", "sparse_2", "sparse_3", "sparse_6", "sparse_8", "sparse_12", "sparse_14",
                                "sparse_101"]  # img user info
    IMG_L1_FEATURE_LIST_BOTH = ["sparse_305", "sparse_601", "sparse_602", "sparse_609", "sparse_611", "sparse_612",
                                "sparse_614", "sparse_861", "sparse_866", "sparse_1035"]  # img item info

    IMG_SEQ = ["sparse_seq_size", "sparse_seq_color"]

    img_pretrain_emb_specs = ['dense_seq_2017']

    ### 因为遍历会导致和base的顺序不一致，因此在这里直接写死了
    img_sparse_fea_specs = ['sparse_2001', 'sparse_2002', 'sparse_2003', 'sparse_2004', 'sparse_2005', 'sparse_2006',
                            'sparse_2007', 'sparse_2008', 'sparse_2009', 'sparse_2010', 'sparse_2011', 'sparse_2012',
                            'sparse_2013', 'sparse_2014', 'sparse_2015', 'sparse_2101', 'sparse_2103', 'sparse_2104',
                            'sparse_2106', 'sparse_2107', 'sparse_2109', 'sparse_2110', 'sparse_2112', 'sparse_2113',
                            'sparse_2115', 'sparse_2116', 'sparse_2118', 'sparse_2119', 'sparse_2201', 'sparse_2202',
                            'sparse_2203', 'sparse_2204', 'sparse_2205', 'sparse_2206', 'sparse_2207', 'sparse_2208',
                            'sparse_2211']

    img_user_goods_fea_sparse = ['sparse_1', 'sparse_2', 'sparse_3', 'sparse_6', 'sparse_8', 'sparse_12', 'sparse_14',
                                 'sparse_101', 'sparse_601', 'sparse_602', 'sparse_609', 'sparse_611', 'sparse_612',
                                 'sparse_614', 'sparse_305', 'sparse_1035', 'sparse_861', 'sparse_866']

    logging.info(f"using image pretrain embedding={img_pretrain_emb_specs}")
    logging.info(f"using img sparse feature={img_sparse_fea_specs}")
    logging.info(f"using img user feature={img_user_goods_fea_sparse}")

    img_sparse_seq_fea = ['sparse_seq_color', 'sparse_seq_size']

    logging.info(f"using img sparse seq feature={img_sparse_seq_fea}")

    tower2logit = {}
    img_pretrain_emb_specs = ['dense_seq_2017']
    img_sparse_fea_specs = ['sparse_2001', 'sparse_2002', 'sparse_2003', 'sparse_2004', 'sparse_2005', 'sparse_2006',
                            'sparse_2007', 'sparse_2008', 'sparse_2009', 'sparse_2010', 'sparse_2011', 'sparse_2012',
                            'sparse_2013', 'sparse_2014', 'sparse_2015', 'sparse_2101', 'sparse_2103', 'sparse_2104',
                            'sparse_2106', 'sparse_2107', 'sparse_2109', 'sparse_2110', 'sparse_2112', 'sparse_2113',
                            'sparse_2115', 'sparse_2116', 'sparse_2118', 'sparse_2119', 'sparse_2201', 'sparse_2202',
                            'sparse_2203', 'sparse_2204', 'sparse_2205', 'sparse_2206', 'sparse_2207', 'sparse_2208',
                            'sparse_2211']
    img_user_goods_fea_sparse = ['sparse_1', 'sparse_2', 'sparse_3', 'sparse_6', 'sparse_8', 'sparse_12', 'sparse_14',
                                 'sparse_101', 'sparse_601', 'sparse_602', 'sparse_609', 'sparse_611', 'sparse_612',
                                 'sparse_614', 'sparse_305', 'sparse_1035', 'sparse_861', 'sparse_866']
    logging.info(f"using image pretrain embedding={img_pretrain_emb_specs}")
    logging.info(f"using img sparse feature={img_sparse_fea_specs}")
    logging.info(f"using img user feature={img_user_goods_fea_sparse}")

    # for feature in level1_feats:
    #     if feature in IMG_SEQ:
    #         img_sparse_seq_fea.append(feature)

    img_sparse_seq_fea = ['sparse_seq_color', 'sparse_seq_size']

    logging.info(f"using img sparse seq feature={img_sparse_seq_fea}")

    # split image sparse feature by feature importance
    img_deep_user_goods_sparse_fea_specs_parts = []

    feat_list_24 = feature_conf.sparse_feat[task_yaml['afm_emb_size'][0]]
    feat_list_12 = feature_conf.sparse_feat[task_yaml['afm_emb_size'][1]]


    afm_feat_parts = [feat_list_24, feat_list_12]


    for feat_part in afm_feat_parts:
        feat_specs = sorted([x for x in feat_part if x in IMG_L0_FEATURE_LIST_BOTH + IMG_L1_FEATURE_LIST_BOTH])

        img_deep_user_goods_sparse_fea_specs_parts.append(feat_specs)

    IMG_LARGE_EMB = ["sparse_2001", "sparse_2101"]
    img_deep_sparse_fea_specs_parts = [
        [x for x in img_sparse_fea_specs if x in set(IMG_LARGE_EMB)],
        [x for x in img_sparse_fea_specs if x not in set(IMG_LARGE_EMB)]
    ]

    logging.info(
        f"using {[len(x) for x in img_deep_user_goods_sparse_fea_specs_parts]} feats: img_deep_user_goods_sparse_fea_specs_parts={img_deep_user_goods_sparse_fea_specs_parts}")
    logging.info(
        f"using {[len(x) for x in img_deep_sparse_fea_specs_parts]} img_deep_sparse_fea_specs_parts={img_deep_sparse_fea_specs_parts}")

    # 图片特征处理流程
    # image model
    # img emb table

    # pretrain embedding feature
    img_pretrain_embeddings = {}
    img_pretrain_embedding_dims = []
    for feat in img_pretrain_emb_specs:
        # [batch_size, 1, dim]
        embedding = features[feat]
        # embedding = tf.compat.v1.get_variable("image_pretrain_%s" % feat.name, initializer=features[feat.name])
        # stop_grad_embedding = tf.stop_gradient(
        #     input = tf.compat.v1.get_variable("image_pretrain_stop_gradient_%s" % feat.name, initializer=features[feat.name]),
        #     name="image_pretrain_stop_grad_%s" % feat.name)
        if mode == "serving" and (feat in level0_feats):
            embedding = tf.tile(embedding, [batch_size, 1, 1])
        img_pretrain_embeddings[feat] = embedding
        # img_pretrain_embeddings[feat.name + "stop_grad"] = stop_grad_embedding
        if feat == 'dense_seq_2017':
            img_pretrain_embedding_dims.append(64)
        else:
            img_pretrain_embedding_dims.append(1)

    logging.info(f"img_pretrain_embeddings: {img_pretrain_embeddings}")
    img_pretrain_embeddings_lst = [img_pretrain_embeddings[feat] for feat in img_pretrain_emb_specs]

    img_pretrain_senet_embeds = []
    for idx, emb_input in enumerate(img_pretrain_embeddings_lst):
        emb_input_senet = build_senet(tf.reshape(emb_input, [batch_size, 1, img_pretrain_embedding_dims[idx]]), is_train,
                                squeeze_ratio=8, scope=f'senet_img_pretrain_{idx}')

        img_pretrain_senet_embeds.append(emb_input_senet)
    img_pretrain_senet_embeds_flatten = [tf.compat.v1.layers.flatten(emb_senet_inputs) for emb_senet_inputs in
                                         img_pretrain_senet_embeds]
    img_pretrain_embeddings_fc_inputs = tf.concat(img_pretrain_senet_embeds_flatten, axis=1,
                                                  name="img_pretrain_embeddings_fc_inputs")

    # img_pretrain_embeddings_fc_inputs = tf.reshape(
    #     img_pretrain_embeddings_fc_inputs, [batch_size, n_dims_all_img_pretrain_embeddings])
    logging.info(f"img_pretrain_embeddings_fc_inputs_reshape:{img_pretrain_embeddings_fc_inputs}")

    # img sparse feature

    img_sparse_inputs = []

    for idx, emb_size in enumerate(task_yaml['afm_emb_size']):
        goods_sparse_fea_specs = img_deep_user_goods_sparse_fea_specs_parts[idx]
        img_sparse_fea_specs = img_deep_sparse_fea_specs_parts[idx]

        img_goods_sparse_dim_feat_embeddings = {}
        img_sparse_dim_feat_embeddings = {}

        for feat in goods_sparse_fea_specs:
            fea_ids = features[feat]
            fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[emb_size],
                ids=fea_ids,
                name="image_sparse_emb_lookup_%s" % feat)

            if mode == "serving" and (feat in level0_feats):
                embedding = tf.tile(embedding, [batch_size, 1, 1])

            img_goods_sparse_dim_feat_embeddings[feat] = embedding

        for feat in img_sparse_fea_specs:
            fea_ids = features[feat]
            fea_ids = tf.reshape(fea_ids, shape=[-1, 1])
            embedding = ts.embedding_lookup_ops.embedding_lookup(
                params=emb_variables[emb_size],
                ids=fea_ids,
                name="image_sparse_emb_lookup_%s" % feat)
            img_sparse_dim_feat_embeddings[feat] = embedding

        logging.info(
            f"img_goods_sparse_dim_feat_embeddings_{emb_size}: {img_goods_sparse_dim_feat_embeddings}")
        logging.info(
            f"img_sparse_dim_feat_embeddings_{emb_size}: {img_sparse_dim_feat_embeddings}")

        # goods embedding not update
        part_img_goods_emb_input = tf.stop_gradient(tf.concat(list(img_goods_sparse_dim_feat_embeddings.values()), 1,
                                                              name=f"img_goods_sparse_dim_{emb_size}_fc_inputs"))
        part_img_emb_input = tf.concat(list(img_sparse_dim_feat_embeddings.values()), 1,
                                       name=f"img_sparse_part_dim_{emb_size}_fc_inputs")
        part_img_emb_concat = tf.concat([part_img_goods_emb_input, part_img_emb_input], 1,
                                        name=f"img_sparse_concat_{emb_size}_fc_input")
        img_sparse_inputs.append(part_img_emb_concat)

    all_img_senet_emb_inputs = []
    for idx, emb_input in enumerate(img_sparse_inputs):
        img_emb_input_senet = build_senet(emb_input, is_train, squeeze_ratio=8, scope=f'img_senet_sparse_{idx}')
        all_img_senet_emb_inputs.append(img_emb_input_senet)
    all_img_inputs_flatten = [tf.compat.v1.layers.flatten(emb_senet_inputs) for emb_senet_inputs in
                              all_img_senet_emb_inputs]
    img_sparse_dim_fc_inputs = tf.concat(all_img_inputs_flatten, axis=1, name="image_sparse_fc_inputs")

    logging.info(f"img_sparse_dim_fc_inputs_after_senet: {img_sparse_dim_fc_inputs}")

    # collect all emb (img)
    img_deep_embeddings = [img_sparse_dim_fc_inputs, img_pretrain_embeddings_fc_inputs]
    img_fc_inputs = tf.concat(img_deep_embeddings, axis=1, name="img_fc_inputs")
    logging.info(f"img_fc_inputs: {img_fc_inputs}")
    img_deep_emb = img_fc_inputs

    # image tower model
    img_units = task_yaml["image_layers"]
    for idx, units in enumerate(img_units):
        img_deep_emb = fully_connected_with_bn_ahead(inputs=img_deep_emb,
                                                     num_outputs=units,
                                                     l2_reg=task_yaml['l2_reg'],
                                                     scope="image_mlp_{}".format(idx),
                                                     activation_fn=tf.nn.relu,
                                                     kernel_initializer=kernel_initializer,
                                                     train_phase=is_train,
                                                     use_bn=task_yaml['use_bn'],
                                                     use_ln=False,
                                                     use_name=True)

    logging.info(f"img_deep_emb: {img_deep_emb}")

    stop_expert_out = {}
    task_logit_feat = []
    tower2y_deep_img = {}
    for main_tower, img_tower in zip(task_yaml['valid_towers'], task_yaml['img_task_names']):
                
        ############### 创意 ######################
        stop_expert_out[main_tower] = tf.stop_gradient(main_tower_expert_out_dict[main_tower])

        task_logit_feat.append(tf.stop_gradient(main_tower_logit_dict[main_tower]))
        ##############################################
        logging.info("debug >>>>>>>>>>>>>>>>>>>>> stop_expert_out[task_name] is {}".format(stop_expert_out[main_tower]))
        logging.info("debug >>>>>>>>>>>>>>>>>>>>> img_deep_emb is {}".format(img_deep_emb))
        logging.info("debug >>>>>>>>>>>>>>>>>>>>> task_logit_feat is {}".format(task_logit_feat))
    
    
    
    for main_tower, img_tower in zip(task_yaml['valid_towers'], task_yaml['img_task_names']):
        expert_out_with_image = tf.concat([stop_expert_out[main_tower], img_deep_emb] + task_logit_feat, axis=1)
        tower2y_deep_img[img_tower] = build_fc_nets(expert_out_with_image,
                                               task_yaml['image_task_layers'],
                                               l2_reg=task_yaml['l2_reg'],
                                               is_training=is_train,
                                               activates=[tf.nn.relu]*(len(task_yaml['image_task_layers'])-1)+[None],
                                               scope=f'{img_tower}_head',
                                               use_bn=task_yaml['use_bn'],
                                               use_name=True
                                               )


    return tower2y_deep_img
    ##################################################
