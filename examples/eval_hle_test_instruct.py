from mmengine import read_base

with read_base():
    from opencompass_plus.configs.datasets.HLE.hle_gen import hle_datasets
    from opencompass_plus.configs.models.qwen.qwen3_30b_a3b_instruct_2507 import models as qwen3_instruct

# 设置 test_range 只取前 8 条数据
test_range = '[0:8]'
hle_datasets[0]['reader_cfg']['test_range'] = test_range
# 同时设置 eval_cfg 中的 dataset_cfg 的 test_range，确保评估时数据行数一致
if 'dataset_cfg' in hle_datasets[0]['eval_cfg']['evaluator']:
    hle_datasets[0]['eval_cfg']['evaluator']['dataset_cfg']['reader_cfg']['test_range'] = test_range
datasets = hle_datasets
models = qwen3_instruct
