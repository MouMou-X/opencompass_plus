import os
import shutil
import time

from datasets import Dataset, DatasetDict, load_dataset, load_from_disk
from opencompass.registry import LOAD_DATASET
from opencompass_plus.datasets.base import BaseDataset


@LOAD_DATASET.register_module()
class HLEDataset(BaseDataset):

    @staticmethod
    def load(path: str, category: str | None = None):
        dataset = load_dataset(path)

        # 为每个进程创建独立的带时间戳临时目录，避免并行时 cache 文件名冲突
        hf_cache_dir = os.path.dirname(dataset['test'].cache_files[0]['filename'])
        ts = f'{time.time_ns()}_{os.getpid()}'
        tmp_dir = os.path.join(hf_cache_dir, f'_tmp_{ts}')
        os.makedirs(tmp_dir, exist_ok=True)

        try:
            ds = dataset['test'].filter(
                lambda x: x['image'] == '',
                cache_file_name=os.path.join(tmp_dir, 'filter_image.arrow'),
            )
            if category:
                ds = ds.filter(
                    lambda x: x['category'] == category,
                    cache_file_name=os.path.join(tmp_dir, 'filter_category.arrow'),
                )
            ds = ds.rename_column('question', 'problem')
            # 转为纯内存对象，切断与 tmp_dir 中 cache 文件的关联，
            # 确保后续 base.py 的 map() 不会将 cache 写回 hf_cache_dir
            ds = ds.map(lambda x: x, keep_in_memory=True, load_from_cache_file=False)
        finally:
            # tmp_dir 中的中间 cache 文件已不再被 ds 引用，安全删除
            shutil.rmtree(tmp_dir, ignore_errors=True)

        dataset['train'] = ds.select([])
        dataset['test'] = ds
        return dataset



