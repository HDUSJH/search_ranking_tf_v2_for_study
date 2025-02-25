from fepie.frontend.api.op import loop, cond, sparse
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.repeated import I32List, UI32List, F32List
from fepie.frontend.ast.primitive import UI32,UI64,F32,I32
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryPrice import QueryPriceSchema
from schema.UserPrice import UserPriceSchema
from schema.query_process_info import QueryProcessInfoSchema

msg1 = QueryPriceSchema.entity_of(1,0)
msg2 = UserPriceSchema.entity_of(2, 0)
msg3 = QueryProcessInfoSchema.entity_of(3, 0)
# 如果 op 有使用 msg 字段，需提供测试数据
# 方式一：按需提供字典数据，key 需要与 proto 字段名一致。字段可以少不能错
msg1.feed(
    {   #map<uint32,float> query_cat1_price_14 = 2;

        "processed_query": 'dadada',
        "query_cat1_price_14":{101:1.0,102:2.0},
        "query_prop_price_14":{"aaa":1.0,"bbb":2.0},
        "query_cat1_30_quantile":[10,20,30,40,50]
    }
)
msg2.feed(
    {   #map<int,struct<price_list:array<float>>>
        "main_price_list_map_14": {  "da":{'price_list':[111,1111]},
                                  "li":{'price_list':[222,2222]},
                                },
        "price_list_14":[59,20.0,30.0],
        #map<uint32,KeyPriceList> cat3_price_list_map_14 = 5;
        "cat3_price_list_map_14":{30890:{'price_list':[111,1111]},30899:{'price_list':[222,2222]}}
    }
)
msg3.feed(
    {
        "query_seq_id_lst": [101,102],
        "query_proc_intent": {'cate1':101,'cate3':[372,2,33,44]},
        "query_process_result":{'cat3':[372,2,33,44],
                                'confident_brandsns':[44],'ner_main_product_words':['dd'],'ner_property_words':['ddd']},
        # "query_process_result": {'confident_brandsns': [34001, 34002], 'cat3': [372, 2, 33, 44],
        #                        'ner_main_product_words': ["快感增强液"],
        #                        'ner_property_words': ["水溶", "夫妻", "用", "免洗"]},
        "query_seg_lst": ["da","li"]

    }
)

# a = msg3.query_process_result.ner_main_product_words.size()
# b = msg3.query_process_result.ner_property_words.size()
# c = msg3.query_process_result.confident_brandsns.size()
# tmp1 = logical_and(logical_and(a==0,b==0),c==0)
# tmp2 = logical_and(logical_and(a==0,b==0),c>0)
# tmp3 = logical_and(logical_and(a==0,b>0),c==0)
# tmp4 = logical_and(logical_and(a==0,b>0),c>0)
# tmp5 = logical_and(logical_and(a>0,b==0),c==0)
# tmp6 = logical_and(logical_and(a>0,b==0),c>0)
# tmp7 = logical_and(logical_and(a>0,b>0),c==0)
# tmp8 = logical_and(logical_and(a>0,b>0),c>0)

cnt_pinleici = msg3.query_process_result.ner_main_product_words.size()
cnt_shuxingci = msg3.query_process_result.ner_property_words.size()
cnt_pinpaici = msg3.query_process_result.confident_brandsns.size()
query_ppb_flag = UI64.variable(0)
query_ppb_flag = case_when(
        (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci == 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(1)),
              (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci == 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(2)),
              (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci > 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(3)),
              (logical_and(logical_and(cnt_pinleici == 0, cnt_shuxingci > 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(4)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci == 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(5)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci == 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(6)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci > 0), cnt_pinpaici == 0) == True, lambda: query_ppb_flag.set(7)),
              (logical_and(logical_and(cnt_pinleici > 0, cnt_shuxingci > 0), cnt_pinpaici > 0) == True, lambda: query_ppb_flag.set(8)),
        default=lambda: query_ppb_flag.set(-1),
    )


fe = FeatureExtract(fe_name="fe")

fe.save('a9',query_ppb_flag)




# 方式二：提供 pb 反序列化数据
# from schema.msg2_pb2 import Msg2
# pb_msg2 = Msg2()
# pb_msg2.ParseFromString(data)
# msg.feed(pb_msg2)

# 运行结果
# msg.i1.run()       # 结果为 1
# msg.i1s.run()      # 结果为 [1, 2]
# msg.f1map.run()    # 结果为 {1: 2.0}
# msg.msg1.run()     # 结果为 {"ui1": 10, "ui2": 11, "f1s": [11.0, 12.0]}
# msg.msg1map.run()  # 结果为 {1: {"ui1": 30, "ui2": 31, "f1s": [31.0, 32.0]}}

# fe.save("sparse_1", sparse(msg1.processed_query, col_id=1))
# # fe.save("sparse_2", msg1.query_prop_price_14)
# fe.save("sparse_seq_1", sparse_seq(tmp_list_4, col_id=2,  fixed_length=50))

# "sparse_seq_10063_lke_b": sparse_seq(user_price.price_list_14[:50], 401, fixed_length=50, ),

print(fe.run())


