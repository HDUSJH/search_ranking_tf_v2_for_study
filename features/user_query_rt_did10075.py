from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.save import FeatureExtract
from schema.UserQueryInfoV2 import UserQueryInfoSchema as UserQueryInfoV2Schema
from schema.query_process_info import QueryProcessInfoSchema
from schema.context import ContextSchema
from fepie.frontend.ast.primitive import F32,F64,I32,I64,UI32,UI64,Bool,PrimitiveVar,String,assert_number_type
from features.user_query_rt_function import get_intersection_features,filter_query_seq_by_mainwords_cate3_query,ngram_2,ngram_3,sparse_comb_seqs_cross_join

def create_user_query_rt(user_query_rt_v2: UserQueryInfoV2Schema, qp: QueryProcessInfoSchema, context: ContextSchema,fe: FeatureExtract):
    #1、query词序列
    (
        # 1、产品词+query_cat3有交集的3个返回序列（48h内）
        same_mainwords_cate3_click_seq_48h_query,
        same_mainwords_cate3_addcart_seq_48h_query,
        same_mainwords_cate3_exposure_seq_48h_query,
        # 2、cat3有交集的3个返回序列（48h内）
        same_cat3_click_seq_48h_query,
        same_cat3_addcart_seq_48h_query,
        same_cat3_exposure_seq_48h_query,
        # 3、mainword有交集的3个返回序列（48h内）
        same_mainword_click_seq_48h_query,
        same_mainword_addcart_seq_48h_query,
        same_mainword_exposure_seq_48h_query
    ) = filter_query_seq_by_mainwords_cate3_query(
        user_query_rt_v2,
        qp.query_process_result.ner_main_product_words,
        qp.query_process_result.cat3,
        qp.query,
        context.timestamp
    )

    # 2、上述词序列，减去当前query词，可以体现出来用户在当前词变化的“意向”（反过来也一样）
    qp_words = qp.query_process_result.words
    # 历史词序列 - 当前词
    same_mainwords_cate3_click_seq_48h_query_diff = difference(same_mainwords_cate3_click_seq_48h_query, qp_words).to_list()
    same_mainwords_cate3_addcart_seq_48h_query_diff = difference(same_mainwords_cate3_addcart_seq_48h_query, qp_words).to_list()
    same_mainwords_cate3_exposure_seq_48h_query_diff = difference(same_mainwords_cate3_exposure_seq_48h_query, qp_words).to_list()

    same_cat3_click_seq_48h_query_diff = difference(same_cat3_click_seq_48h_query, qp_words).to_list()
    same_cat3_addcart_seq_48h_query_diff = difference(same_cat3_addcart_seq_48h_query, qp_words).to_list()
    same_cat3_exposure_seq_48h_query_diff = difference(same_cat3_exposure_seq_48h_query, qp_words).to_list()

    same_mainword_click_seq_48h_query_diff = difference(same_mainword_click_seq_48h_query, qp_words).to_list()
    same_mainword_addcart_seq_48h_query_diff = difference(same_mainword_addcart_seq_48h_query, qp_words).to_list()
    same_mainword_exposure_seq_48h_query_diff = difference(same_mainword_exposure_seq_48h_query, qp_words).to_list()

    # 当前词 - 历史词
    same_mainwords_cate3_click_seq_48h_query_diff_v2 = difference(qp_words, same_mainwords_cate3_click_seq_48h_query).to_list()
    same_mainwords_cate3_addcart_seq_48h_query_diff_v2 = difference(qp_words, same_mainwords_cate3_addcart_seq_48h_query).to_list()
    same_mainwords_cate3_exposure_seq_48h_query_diff_v2 = difference(qp_words, same_mainwords_cate3_exposure_seq_48h_query).to_list()

    same_cat3_click_seq_48h_query_diff_v2 = difference(qp_words, same_cat3_click_seq_48h_query).to_list()
    same_cat3_addcart_seq_48h_query_diff_v2 = difference(qp_words, same_cat3_addcart_seq_48h_query).to_list()
    same_cat3_exposure_seq_48h_query_diff_v2 = difference(qp_words, same_cat3_exposure_seq_48h_query).to_list()

    same_mainword_click_seq_48h_query_diff_v2 = difference(qp_words, same_mainword_click_seq_48h_query).to_list()
    same_mainword_addcart_seq_48h_query_diff_v2 = difference(qp_words, same_mainword_addcart_seq_48h_query).to_list()
    same_mainword_exposure_seq_48h_query_diff_v2 = difference(qp_words, same_mainword_exposure_seq_48h_query).to_list()

    # 3、query分词(最好能用process_query，但是没有这个的分词。但是把process_query-query得到的结果，补进去就可以了)，和item title分词，做交集
    query = qp.query
    process_query = qp.query_process_result.processed_query
    process_query_list = process_query.split(query)# process_query_list大概率会有空字符串在里面，需要过滤掉
    # 定义一个新的stringlist变量qp_words_add_process_query，把前面的qp_words和processed_query中多的那部分词给放在一起
    qp_words_add_process_query = StringList.variable()
    qp_words_add_process_query = qp_words_add_process_query.extend(qp_words)
    qp_words_add_process_query = loop(
        process_query_list,
        lambda i: i < process_query_list.size(),
        lambda i: cond(
            process_query_list[i] != "",
            cond_true=lambda: qp_words_add_process_query.append(process_query_list[i])
        )
    )

    # 4、process_query-query、processed_query的分词特征
    process_query_sub_query = String.variable()
    process_query_sub_query = loop(
        process_query_list,
        lambda i: i < process_query_list.size(),
        lambda i: cond(
            process_query_list[i] != "",
            cond_true=lambda: process_query_sub_query.set(process_query_list[i])
        )
    )

    # 7、process_query的bigram（N=2）、trigram(N=3)
    process_query_bigram = ngram_2(qp_words_add_process_query)
    process_query_trigram = ngram_3(qp_words_add_process_query)

    query_seq_fea = {
        # # 1、query词序列
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_click_seq_48h_query": sparse_seq(same_mainwords_cate3_click_seq_48h_query[:50], 301, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_addcart_seq_48h_query": sparse_seq(same_mainwords_cate3_addcart_seq_48h_query[:50], 302, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_exposure_seq_48h_query": sparse_seq(same_mainwords_cate3_exposure_seq_48h_query[:50], 303, fixed_length=50),
        #
        # "uqrt_10075_sparse_seq_same_cat3_click_seq_48h_query": sparse_seq(same_cat3_click_seq_48h_query[:50], 304, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_cat3_addcart_seq_48h_query": sparse_seq(same_cat3_addcart_seq_48h_query[:50], 305, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_cat3_exposure_seq_48h_query": sparse_seq(same_cat3_exposure_seq_48h_query[:50], 306, fixed_length=50),
        #
        # "uqrt_10075_sparse_seq_same_mainword_click_seq_48h_query": sparse_seq(same_mainword_click_seq_48h_query[:50], 307, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainword_addcart_seq_48h_query": sparse_seq(same_mainword_addcart_seq_48h_query[:50], 308, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainword_exposure_seq_48h_query": sparse_seq(same_mainword_exposure_seq_48h_query[:50], 309, fixed_length=50),
        #
        # # 2、上述词序列，减去当前query词，可以体现出来用户在当前词变化的“意向”（反过来也一样）
        # # 差集序列 - v1
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_click_seq_48h_query_diff": sparse_seq(same_mainwords_cate3_click_seq_48h_query_diff[:50], 310, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_addcart_seq_48h_query_diff": sparse_seq(same_mainwords_cate3_addcart_seq_48h_query_diff[:50], 311, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_exposure_seq_48h_query_diff": sparse_seq(same_mainwords_cate3_exposure_seq_48h_query_diff[:50], 312, fixed_length=50),
        #
        # "uqrt_10075_sparse_seq_same_cat3_click_seq_48h_query_diff": sparse_seq(same_cat3_click_seq_48h_query_diff[:50], 313, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_cat3_addcart_seq_48h_query_diff": sparse_seq(same_cat3_addcart_seq_48h_query_diff[:50], 314, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_cat3_exposure_seq_48h_query_diff": sparse_seq(same_cat3_exposure_seq_48h_query_diff[:50], 315, fixed_length=50),
        #
        # "uqrt_10075_sparse_seq_same_mainword_click_seq_48h_query_diff": sparse_seq(same_mainword_click_seq_48h_query_diff[:50], 316, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainword_addcart_seq_48h_query_diff": sparse_seq(same_mainword_addcart_seq_48h_query_diff[:50], 317, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainword_exposure_seq_48h_query_diff": sparse_seq(same_mainword_exposure_seq_48h_query_diff[:50], 318, fixed_length=50),
        #
        # # 差集序列 - v2
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_click_seq_48h_query_diff_v2": sparse_seq(same_mainwords_cate3_click_seq_48h_query_diff_v2[:50], 319, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_addcart_seq_48h_query_diff_v2": sparse_seq(same_mainwords_cate3_addcart_seq_48h_query_diff_v2[:50], 320, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainwords_cate3_exposure_seq_48h_query_diff_v2": sparse_seq(same_mainwords_cate3_exposure_seq_48h_query_diff_v2[:50], 321, fixed_length=50),
        #
        # "uqrt_10075_sparse_seq_same_cat3_click_seq_48h_query_diff_v2": sparse_seq(same_cat3_click_seq_48h_query_diff_v2[:50], 322, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_cat3_addcart_seq_48h_query_diff_v2": sparse_seq(same_cat3_addcart_seq_48h_query_diff_v2[:50], 323, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_cat3_exposure_seq_48h_query_diff_v2": sparse_seq(same_cat3_exposure_seq_48h_query_diff_v2[:50], 324, fixed_length=50),
        #
        # "uqrt_10075_sparse_seq_same_mainword_click_seq_48h_query_diff_v2": sparse_seq(same_mainword_click_seq_48h_query_diff_v2[:50], 325, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainword_addcart_seq_48h_query_diff_v2": sparse_seq(same_mainword_addcart_seq_48h_query_diff_v2[:50], 326, fixed_length=50),
        # "uqrt_10075_sparse_seq_same_mainword_exposure_seq_48h_query_diff_v2": sparse_seq(same_mainword_exposure_seq_48h_query_diff_v2[:50], 327, fixed_length=50),
        #
        # # 4、process_query-query、processed_query的分词特征
        # "uqrt_10075_sparse_process_query_sub_query": sparse(process_query_sub_query, col_id=328),
        # "uqrt_10075_sparse_seq_process_query_seg_list": sparse_seq(qp_words_add_process_query[:50], 329, fixed_length=50),
        #
        # # 7、process_query的bigram（N=2）、trigram(N=3)
        # "uqrt_10075_sparse_seq_process_query_bigram": sparse_seq(process_query_bigram[:50], 330, fixed_length=50),
        # "uqrt_10075_sparse_seq_process_query_trigram": sparse_seq(process_query_trigram[:50], 331, fixed_length=50),
        # 以上是特征没有精简过的版本，20250224更改
        "uqrt_10075_sparse_process_query_sub_query": sparse(process_query_sub_query, col_id=328),
        "uqrt_10075_sparse_seq_process_query_bigram": sparse_seq(process_query_bigram[:50], 330, fixed_length=50),
        "uqrt_10075_sparse_seq_process_query_seg_list": sparse_seq(qp_words_add_process_query[:50], 329, fixed_length=50),
        "uqrt_10075_sparse_seq_process_query_trigram": sparse_seq(process_query_trigram[:50], 331, fixed_length=50),
        "uqrt_10075_sparse_seq_same_cat3_addcart_seq_48h_query_diff_v2": sparse_seq(same_cat3_addcart_seq_48h_query_diff_v2[:50], 323, fixed_length=50),
        "uqrt_10075_sparse_seq_same_cat3_click_seq_48h_query": sparse_seq(same_cat3_click_seq_48h_query[:50], 304, fixed_length=50),
        "uqrt_10075_sparse_seq_same_cat3_click_seq_48h_query_diff": sparse_seq(same_cat3_click_seq_48h_query_diff[:50], 313, fixed_length=50),
        "uqrt_10075_sparse_seq_same_cat3_click_seq_48h_query_diff_v2": sparse_seq(same_cat3_click_seq_48h_query_diff_v2[:50], 322, fixed_length=50),
        "uqrt_10075_sparse_seq_same_cat3_exposure_seq_48h_query": sparse_seq(same_cat3_exposure_seq_48h_query[:50], 306, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainword_addcart_seq_48h_query": sparse_seq(same_mainword_addcart_seq_48h_query[:50], 308, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainword_click_seq_48h_query": sparse_seq(same_mainword_click_seq_48h_query[:50], 307, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainword_click_seq_48h_query_diff_v2": sparse_seq(same_mainword_click_seq_48h_query_diff_v2[:50], 325, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainword_exposure_seq_48h_query": sparse_seq(same_mainword_exposure_seq_48h_query[:50], 309, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainwords_cate3_addcart_seq_48h_query": sparse_seq(same_mainwords_cate3_addcart_seq_48h_query[:50], 302, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainwords_cate3_click_seq_48h_query": sparse_seq(same_mainwords_cate3_click_seq_48h_query[:50], 301, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainwords_cate3_click_seq_48h_query_diff": sparse_seq(same_mainwords_cate3_click_seq_48h_query_diff[:50], 310, fixed_length=50),
        "uqrt_10075_sparse_seq_same_mainwords_cate3_click_seq_48h_query_diff_v2": sparse_seq(same_mainwords_cate3_click_seq_48h_query_diff_v2[:50], 319, fixed_length=50),

    }



    user_fe = {
        **query_seq_fea,
    }

    fe.save_by_dict(user_fe)

