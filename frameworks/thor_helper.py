from dataclasses import dataclass, field
import struct
# from ai_platform.idls.thor.service_pb2 import InferenceRequest
from ai_platform.idls.thor.thor_pb2 import InferenceRequest
from ai_platform.idls.thor.tensor_pb2 import (
    Example,
    DType,
    DTYPE_FLOAT32,
    DTYPE_INT32,
    DTYPE_INT64,
    DTYPE_UINT64,
    DTYPE_STRING,
)
from tensorflow.python.saved_model import signature_constants


@dataclass
class ThorFeature:
  data: list
  type: DType


@dataclass
class ThorData:
  logid: str = field(default=None)
  sparse_feature: dict = field(default_factory=dict)
  dense_feature: dict = field(default_factory=dict)
  label: dict = field(default_factory=dict)
  outputs: list = field(default_factory=list)


class ThorHelper:

  @classmethod
  def __data2tensor(cls, data, tensor):
    if isinstance(data, str):
      tensor.string_data.append(bytes(data, encoding="utf-8"))
      tensor.dtype = DTYPE_STRING
      tensor.shape.dims.append(1)
    elif isinstance(data, ThorFeature):
      if data.type == DTYPE_INT32:
        tensor.data = struct.pack(f'<{len(data.data)}i', *data.data)
      elif data.type == DTYPE_INT64:
        tensor.data = struct.pack(f'<{len(data.data)}q', *data.data)
      elif data.type == DTYPE_UINT64:
        tensor.data = struct.pack(f'<{len(data.data)}Q', *data.data)
      elif data.type == DTYPE_FLOAT32:
        tensor.data = struct.pack(f'<{len(data.data)}f', *data.data)
      tensor.dtype = data.type
      tensor.shape.dims.append(len(data.data))
    return tensor

  @classmethod
  def __new(cls, example, data: ThorData):
    if data.logid:
      cls.__data2tensor(data.logid, example.inputs["logid"])
    for f, v in {
        **data.sparse_feature,
        **data.dense_feature,
        **data.label
    }.items():
      cls.__data2tensor(v, example.inputs[f])
    return example

  @classmethod
  def new_example(cls, data: ThorData, serialize=False) -> Example:
    example = Example()
    res = cls.__new(example, data)
    return res.SerializeToString() if serialize else res

  @classmethod
  def new_request(cls, data: ThorData, serialize=False) -> InferenceRequest:
    request = InferenceRequest()
    request.outputs.extend(data.outputs)
    request.signature_name = signature_constants.DEFAULT_SERVING_SIGNATURE_DEF_KEY
    res = cls.__new(request, data)
    return res.SerializeToString() if serialize else res

  @classmethod
  def __parse(cls, example) -> ThorData:
    res = ThorData()

    for key in example.inputs:
      tensor = example.inputs[key]
      if key == "logid":
        res.logid = struct.unpack(
            f'<{len(tensor.string_data[0])}s',
            tensor.string_data[0])[0].decode(encoding='utf-8')
      else:
        if tensor.dtype == DTYPE_FLOAT32:
          res.dense_feature[key] = ThorFeature(
              struct.unpack(f'<{len(tensor.data) // 4}f', tensor.data),
              tensor.dtype)
        elif tensor.dtype in [DTYPE_UINT64, DTYPE_INT64]:
          res.sparse_feature[key] = ThorFeature(
              struct.unpack(f'<{len(tensor.data) // 8}Q', tensor.data),
              tensor.dtype)
        elif tensor.dtype == DTYPE_INT32:
          res.sparse_feature[key] = ThorFeature(
              struct.unpack(f'<{len(tensor.data) // 4}i', tensor.data),
              tensor.dtype)
        else:
          pass
    return res

  @classmethod
  def parse_example(cls, data) -> ThorData:
    example = Example()
    example.ParseFromString(data)
    return cls.__parse(example)

  @classmethod
  def parse_request(cls, data) -> ThorData:
    request = InferenceRequest()
    request.ParseFromString(data)
    res = cls.__parse(request)
    res.outputs.extend(request.outputs)
    return res
