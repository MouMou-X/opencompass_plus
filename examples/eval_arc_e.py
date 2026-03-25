"""ARC-e 评测示例 — 使用 opencompass_plus 评估器 + qwen3-30b-a3b-thinking 模型。

用法：
    opencompass opencompass_plus/examples/eval_arc_e.py --debug
    opencompass opencompass_plus/examples/eval_arc_e.py -m eval -w <work_dir> -r <timestamp> --debug
"""
from mmengine.config import read_base

with read_base():
    from opencompass_plus.configs.datasets.ARC_e.ARC_e_gen_d4e5f6 import \
        ARC_e_datasets
    from opencompass_plus.configs.models.qwen.qwen_flash import \
        models as flash
ARC_e_datasets[0]['reader_cfg']['test_range'] = '[0:8]'

datasets = ARC_e_datasets
models = flash
