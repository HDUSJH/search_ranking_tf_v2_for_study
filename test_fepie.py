from fepie.frontend.api.op import loop, cond, sparse
from fepie.frontend.api import *
from fepie.frontend.ast.repeated import I32List, UI32List, F32List
from fepie.frontend.ast.primitive import UI32
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryPrice import QueryPriceSchema
from schema.UserPrice import UserPriceSchema
from schema.query_process_info import QueryProcessInfoSchema



msg1 = QueryPriceSchema.entity_of(1, 0)
msg2 = UserPriceSchema.entity_of(1, 0)
msg3 = QueryProcessInfoSchema.entity_of(1, 0)


# 如果 op 有使用 msg 字段，需提供测试数据
# 方式一：按需提供字典数据，key 需要与 proto 字段名一致。字段可以少不能错
msg1.feed(
    {
        "processed_query": 'dadada',
        "query_cat3_price_14":{101:1.0,102:2.0},
        "query_prop_price_14":{"aaa":1.0,"bbb":2.0},

    }
)
msg2.feed(
    {
        "price_list_14": [11,22],

    }
)
msg3.feed(
    {
        "query_seq_id_lst": [101,102],

    }
)

tmp_list_4 = F32List.variable()
#UI32
bb = msg3.query_seq_id_lst[1]
#F32
aa = msg1.query_cat3_price_14.get(bb)
#UI32
cc = msg3.query_seq_id_lst.size()
# tmp_list_4=tmp_list_4.append(aa)
list_4 = loop(msg3.query_seq_id_lst, lambda i: logical_and(i < 50, i < msg3.query_seq_id_lst.size()),
              lambda i: tmp_list_4.append(
                  msg1.query_cat3_price_14.get(msg3.query_seq_id_lst[i])
              ))
fe = FeatureExtract(fe_name="fe")
fe.save('b',bb)
fe.save('a',aa)
fe.save("cc", cc)
fe.save("list_4", list_4)
fe.save("sparse_list_4", sparse_seq(list_4[:50],col_id=2,  fixed_length=50))
fe.save("sparse_list_4_", sparse_seq(list_4,col_id=2,  fixed_length=50))


# list_4_ = loop(qp_cat3_uint32_list, lambda i: logical_and(i < 50, i < qp_cat3_uint32_list.size()),
#                lambda i: tmp_list_4_.append(
#                    segment(query_price.query_cat3_price_14.get(qp_cat3_uint32_list[i]), query_cat3_price_14_bucket,
#                            start=-1)
#                ))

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



