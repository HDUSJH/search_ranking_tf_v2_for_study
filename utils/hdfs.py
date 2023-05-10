import os

import pyarrow as pa
import tensorflow as tf


def remove_invalid_dir(paths):
    res_paths = [p for p in paths if tf.io.gfile.exists(os.path.dirname(p))]
    return res_paths


def hdfs_exist(hdfs_dir):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    return pa.hdfs.connect(hdfs_fs).exists(hdfs_dir)


def hdfs_ls(hdfs_dir):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    ret_dirs = pa.hdfs.connect(hdfs_fs).ls(hdfs_dir)
    return ret_dirs


def hdfs_rm(hdfs_dir):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    ret_dirs = pa.hdfs.connect(hdfs_fs).rm(hdfs_dir, recursive=True)
    return ret_dirs


def hdfs_put(hdfs_dir, remote_path, local_path):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    with open(local_path) as f:
        pa.hdfs.connect(hdfs_fs).upload(remote_path, f)
