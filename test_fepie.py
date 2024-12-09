from fepie.frontend.api.op import loop, cond, sparse
from fepie.frontend.api import *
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
    }
)
msg2.feed(
    {   #map<int,struct<price_list:array<float>>>
        "main_price_list_map_14": {  "da":{'price_list':[111,1111]},
                                  "li":{'price_list':[222,2222]},
                                },
    }
)
msg3.feed(
    {
        "query_seq_id_lst": [101,102],
        "query_proc_intent": {'cate1':101,'cate3':[1,2,33,44]},
        "query_seg_lst": ["da","li"]

    }
)


# qp_cat1_uint32 =cast(qp_cat1_uint32,UI64)
# b = cast(qp_cat1_uint32,UI64)
# float_2 = a.get(qp_cat1_uint32)
# float_2 = a.get(msg3.query_proc_intent.cate1)

a = msg1.query_cat1_price_14
qp_cat1_uint32 = msg3.query_proc_intent.cate1


float_2 = a.get(qp_cat1_uint32)

a = F32List.variable([1.0,2.0,3.0])
b = F32List.variable([1.0,2.0,3.0,4.0,5.0])

a1=a.padding(F32.constant(0.0),4)
b1=b.padding(F32.constant(0.0),4)


aa=msg3.query_proc_intent.cate3[0]
bb=type(msg3.query_proc_intent.cate3[0])

fe = FeatureExtract(fe_name="fe")
fe.save('a1',aa)
fe.save('a2',bb)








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



