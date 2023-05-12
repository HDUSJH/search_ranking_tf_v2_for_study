import logging
import os

import pyarrow as pa


def remove_invalid_dir(paths):
    res_paths = [p for p in paths if hdfs_exist(os.path.dirname(p))]
    return res_paths


def hdfs_exist(hdfs_dir):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    return pa.hdfs.connect(hdfs_fs).exists(hdfs_dir)


def hdfs_ls(hdfs_dir, exclude_files=[]):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    ret_dirs = pa.hdfs.connect(hdfs_fs).ls(os.path.dirname(hdfs_dir))
    exclude_files = set(exclude_files)
    ret_dirs_filtered = []
    for ret_dir in ret_dirs:
        (path, filename) = os.path.split(ret_dir)
        if filename not in exclude_files:
            ret_dirs_filtered.append(ret_dir)
    return ret_dirs_filtered


def hdfs_rm(hdfs_dir):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    ret_dirs = pa.hdfs.connect(hdfs_fs).rm(hdfs_dir, recursive=True)
    return ret_dirs


def hdfs_mkdir(hdfs_dir):
    hdfs_fs = hdfs_dir.split('//')[-1].split('/')[0]
    pa.hdfs.connect(hdfs_fs).mkdir(hdfs_dir)


def hdfs_put(hdfs_dir, local_path):
    run_cmd("hadoop fs -put -f {} {}/{}".format(local_path, hdfs_dir, local_path))


def run_cmd(cmd, verbose=True, raise_except=True):
    import subprocess
    if verbose:
        logging.info('Command >>> {}'.format(cmd))
    process = subprocess.Popen(cmd, shell=True,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT)
    info = []
    i = 0
    while True:
        line = process.stdout.readline()
        if not line:
            break
        msg = 'Out[{}]: {}'.format(i, line.strip())
        info.append(msg)
        if verbose:
            print(msg)

    info = '\n'.join(info)
    process.communicate()
    if raise_except:
        if info.find("Streaming Command Failed") != -1 or process.returncode != 0:
            raise RuntimeError('Cmd [{}] failed !'.format(cmd))
    return process.returncode
