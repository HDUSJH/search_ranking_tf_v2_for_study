from typing import List
import numpy as np
import tensorflow as tf
# from ai_platform.idls.thor import service_pb2, tensor_pb2
from ai_platform.idls.thor import thor_pb2, tensor_pb2

from frameworks.data_generator import ExampleGenerator
from frameworks.feature_config import FeatureConfig


class WarmupHandle:
  """

  Warmup 数据生成器，该过程只需要加在 export 阶段。

  Examples:
  ```python
  # Prepare warmup requests
  warmup_requests_file = "warmup_requests.tfrd"
  assets_extra = {warmup_requests_file: warmup_requests_file}
  WarmupHandle(
    FLAGS.tfrecord_data,
    parse_fn,
    level0_feature_names,
    outputs,
    out_path=warmup_requests_file,
    max_batch_size = 300).generate()

  ...
  tariner = ts.estimator.Estimator(model_fn=model_lib.model_fn)
  trainer.export_saved_model(
            serving_input_fn,
            export_dir=export_path,
            restore_dir=save_path,
            params=params,
            assets_extra=assets_extra,  // 加上 assets_extra 参数
            use_local_ps=False) 

  ```

  """

  def __init__(self,
               tfrecord_dir,
               parse_fn,
               level0_feature_names,
               outputs,
               compression_type=None,
               buffer_size=None,
               out_path="warmup_requests.tfrd",
               max_batch_size=300) -> None:
    """
    Args:
      tfrecord_dir: 训练数据路径
      parse_fn: 数据解析函数
      level0_feature_names: level 0 特征名列表
      outputs: 模型输出列表
      compression_type: 训练数据压缩格式
      buffer_size: 读缓冲区大小
      out_path: warmup 数据路径，默认 "warmup_requests.tfrd"，不需要特别指定
      max_batch_size: 最大 batch_size, 默认 300，不需要特别指定

    Returns:
      `ts.distribute.PSServer` 对象
    """
    self._tfrecord_dir = tfrecord_dir
    self._out_path = out_path
    self._parse_fn = parse_fn
    self._level0_feature_names = level0_feature_names
    self._compression_type = compression_type
    self._buffer_size = buffer_size
    self._outputs = outputs
    self._max_batch_size = max_batch_size

  def generate(self):
    with tf.Graph().as_default():
      batch = self.__input_fn()
      with tf.compat.v1.Session() as sess:
        sample = sess.run(batch)

    with tf.io.TFRecordWriter(self._out_path) as io:
      for batch_size in range(1, self._max_batch_size + 1):
        batch_res = {}
        for k, v in sample.items():
          if k in self._level0_feature_names:
            batch_res[k] = v
          else:
            batch_res[k] = np.tile(np.reshape(v, [1, -1]), [batch_size, 1])
        request = self.__gen_thor_request(batch_res, self._outputs)
        io.write(request.SerializeToString())

  @classmethod
  def generate_by_conf(cls,
                       feature_conf: FeatureConfig,
                       outputs: List[str],
                       out_file: str = "warmup_requests.tfrd",
                       max_batch_size: int = 300):
    io = tf.io.TFRecordWriter(out_file)
    for item_num in range(1, max_batch_size + 1):
      sparse_tensors, dense_tensors, csr_tensors, _ = ExampleGenerator.gen_all_data(
          feature_conf, item_num=item_num)
      io.write(
          ExampleGenerator.ThorRequest(sparse_tensors,
                                       dense_tensors,
                                       csr_tensors,
                                       outputs,
                                       serialize=True))
    io.close()

  def __input_fn(self):
    dataset = tf.data.Dataset.list_files(self._tfrecord_dir)
    dataset = dataset.flat_map(lambda filename: tf.data.TFRecordDataset(
        filename,
        compression_type=self._compression_type,
        buffer_size=self._buffer_size))
    dataset = dataset.map(self._parse_fn)
    iterator = tf.compat.v1.data.make_one_shot_iterator(dataset)
    batch = iterator.get_next()

    return batch

  def __gen_thor_request(self, inputs, outputs):

    def gen_tensor(tensor, dtype):
      tensor_proto = tensor_pb2.Tensor()
      if dtype == np.uint64:
        tensor_proto.dtype = tensor_pb2.DType.DTYPE_UINT64
      elif dtype == np.int64:
        tensor_proto.dtype = tensor_pb2.DType.DTYPE_INT64
      elif dtype == np.float32:
        tensor_proto.dtype = tensor_pb2.DType.DTYPE_FLOAT32
      elif dtype == np.int32:
        tensor_proto.dtype = tensor_pb2.DType.DTYPE_INT32
      else:
        assert 0, "Invalid dtype {}".format(tensor.dtype)
      for dim in tensor.shape:
        tensor_proto.shape.dims.append(dim)
      tensor_proto.data = tensor.tobytes()
      return tensor_proto

    # request = service_pb2.InferenceRequest()
    request = thor_pb2.InferenceRequest()
    for name, fea in inputs.items():
      request.inputs[name].CopyFrom(gen_tensor(fea.flatten(), fea.dtype))
    request.outputs.extend(outputs)
    return request
