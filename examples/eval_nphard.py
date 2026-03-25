"""NPHardEval 评测示例 — 使用 opencompass_plus 评估器 + qwen3-30b-a3b-thinking 模型。

用法：
    opencompass opencompass_plus/examples/eval_nphard.py --debug
    opencompass opencompass_plus/examples/eval_nphard.py -m eval -w <work_dir> -r <timestamp> --debug
"""
from mmengine.config import read_base

with read_base():
    from opencompass_plus.configs.datasets.NPHardEval.NPHardEval_gen_a1b2c3 import \
        NPHardEval_datasets
    from opencompass_plus.configs.models.qwen.qwen_flash import \
        models as flash

datasets = NPHardEval_datasets
models = flash
