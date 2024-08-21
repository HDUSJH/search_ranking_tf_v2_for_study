from fepie.frontend.api.op import loop, cond, sparse
from fepie.frontend.ast.repeated import I32List, UI32List
from fepie.frontend.ast.primitive import UI32
from fepie.frontend.ast.save import FeatureExtract
from schema.msg2 import Msg2Schema

msg = Msg2Schema.entity_of(1, 0)
# 如果 op 有使用 msg 字段，需提供测试数据
# 方式一：按需提供字典数据，key 需要与 proto 字段名一致
msg.feed(
    {
        "i1": 1,
        "i2": 2,
        "ui1": 3,
        "ui2": 4,
        "f1": 1.0,
        "f2": 2.0,
        "b": True,
        "s": "a",
        "i1s": [1, 2],
        "i2s": [3, 4],
        "ui1s": [5, 6],
        "ui2s": [7, 8],
        "f1s": [1.0, 2.0],
        "f2s": [3.0, 4.0],
        "bs": [True],
        "ss": ["a", "b"],
        "f1map": {1: 2.0},
        "msg1": {"ui1": 10, "ui2": 11, "f1s": [11.0, 12.0]},
        "msg1s": [{"ui1": 20, "ui2": 21, "f1s": [21.0, 22.0]}],
        "msg1map": {1: {"ui1": 30, "ui2": 31, "f1s": [31.0, 32.0]}},
        "msg2": {"ui1": 41, "ui2": 42, "f1": 43.0, "s": "msg2_1", "ui2s": [44, 45]},
        "msg2s": [{"ui1": 51, "ui2": 52, "f1": 53.0, "s": "msg2_2", "ui2s": [54, 55]}],
        "msg2map": {1: {"ui1": 61, "ui2": 62, "f1": 63.0, "s": "msg2_3", "ui2s": [64, 65]}},
    }
)

# 方式二：提供 pb 反序列化数据
from schema.msg2_pb2 import Msg2
pb_msg2 = Msg2()
pb_msg2.ParseFromString(data)
msg.feed(pb_msg2)

# 运行结果
msg.i1.run()       # 结果为 1
msg.i1s.run()      # 结果为 [1, 2]
msg.f1map.run()    # 结果为 {1: 2.0}
msg.msg1.run()     # 结果为 {"ui1": 10, "ui2": 11, "f1s": [11.0, 12.0]}
msg.msg1map.run()  # 结果为 {1: {"ui1": 30, "ui2": 31, "f1s": [31.0, 32.0]}}

# 给 fepie 类型节点 feed 数据
ui32 = UI32.variable()
seq = UI32List.variable()
ui32.feed(2)
seq.feed([1, 3, 5])
ui32.run()  # 结果为 2
seq.run()   # 结果为 [1, 3, 5]

# fepie 类型变量，feed 数据不是必须的，会使用初始值或默认值进行计算
ui32 = UI32.variable()
seq = UI32List.variable([1, 2, 3])
ui32.run()  # 结果为 0
seq.run()   # 结果为 [1, 2, 3]

# 以下操作是在 msg 已经 feed 数据的前提下进行
# sparse
res = sparse(msg.i1, col_id=1)
res.run()   # 结果为 5856214752970347

# loop
l1 = I32List.variable()
res = loop(
    msg.i1s,
    lambda i: i < msg.i1s.size(),
    lambda i: l1.append(msg.i1s[i]),
)
res.run()  # 结果为 [1, 2]

# cond
ui1 = UI32.variable()
res = cond(msg.i1 == 1, cond_true=lambda: ui1.set(1))
res.run()  # 结果为 1

# fe
fe = FeatureExtract(fe_name="fe")
fe.save("sparse_1", sparse(msg.i1, col_id=1))
fe.save("sparse_2", sparse(msg.i2, col_id=1))
fe.run()  # 结果为 {'sparse_1': 5856214752970347, 'sparse_2': 4508606821257774}
