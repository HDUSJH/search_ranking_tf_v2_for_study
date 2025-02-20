from fepie.frontend.api.op import loop, cond, sparse
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.repeated import I32List, UI32List, F32List
from fepie.frontend.ast.primitive import UI32,UI64,F32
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
        "query_process_result":{'confident_brandsns':[],'cat3':[372,2,33,44],'ner_main_product_words':[],'ner_property_words':[]},
        # "query_process_result": {'confident_brandsns': [34001, 34002], 'cat3': [372, 2, 33, 44],
        #                        'ner_main_product_words': ["快感增强液"],
        #                        'ner_property_words': ["水溶", "夫妻", "用", "免洗"]},
        "query_seg_lst": ["da","li"]

    }
)
# qp_cat1_uint32 =cast(qp_cat1_uint32,UI64)
# b = cast(qp_cat1_uint32,UI64)
# float_2 = a.get(qp_cat1_uint32)
# float_2 = a.get(msg3.query_proc_intent.cate1)
# qp_cat1_uint32 = msg3.query_proc_intent.cate1
# qp_cat3_max=msg3.query_proc_intent.cate3[0]
# query_cat1_30_quantile = msg1.query_cat1_30_quantile
# cat3_level_map = DefaultDict[UI32, F32List].variable()
# cat3_level_map = cat3_level_map.insert(314,[38.30,46.00,53.00,60.00,68.00,79.00,93.61,114.00,164.00])
# price_bucket = cat3_level_map.get(qp_cat3_max, [47.61, 74.00, 99.00, 129.00, 161.00, 208.00, 279.00, 379.00, 592.20])
# seg_list = cat3_price_list_map_14.get(qp_cat3_max,[47.61, 74.00, 99.00, 129.00, 161.00, 208.00, 279.00, 379.00, 592.20])
# user_list_1 = msg2.price_list_14[0]
# index = segment(user_list_1, query_cat1_30_quantile, start=-1)


a = msg3.query_process_result.ner_main_product_words.size()
b = msg3.query_process_result.ner_property_words.size()
c = msg3.query_process_result.confident_brandsns.size()

tmp1 = logical_and(a>0,b>0)
res = logical_and(tmp1,c>0)

fe = FeatureExtract(fe_name="fe")
fe.save('a1',a)
fe.save('a2',tmp1)
fe.save('a2',res)



# fe.save('a2',price_bucket)
# fe.save('a3',user_list_1)
# fe.save('a4',index)




# fe.save('a',aa)
# fe.save("cc", cc)
# fe.save("list_4", list_4)
# fe.save("sparse_list_4", sparse_seq(list_4[:50],col_id=2,  fixed_length=50))
# fe.save("sparse_list_4_", sparse_seq(list_4,col_id=2,  fixed_length=50))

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


