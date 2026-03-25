"""NPHardEval 评测配置 — 使用 opencompass_plus 的评估器。

数据集、推理器等仍从 opencompass 引用，仅评估器替换为 opencompass_plus 版本。
"""

from opencompass.openicl.icl_prompt_template import PromptTemplate
from opencompass.openicl.icl_retriever import ZeroRetriever
from opencompass.openicl.icl_inferencer import GenInferencer
from opencompass.datasets.NPHardEval import (
    HardGCPDataset,
    Hard_TSP_Dataset,
    Hard_MSP_Dataset,
    CMP_GCP_D_Dataset,
    CMP_TSP_D_Dataset,
    CMP_KSP_Dataset,
    P_BSP_Dataset,
    P_EDP_Dataset,
    P_SPP_Dataset,
)

# ---- 评估器从 opencompass_plus.datasets 引用 ----
from opencompass_plus.datasets.NPHardEval import (
    PlusHardGCPEvaluator,
    PlusHardTSPEvaluator,
    PlusHardMSPEvaluator,
    PlusCmpGCPDEvaluator,
    PlusCmpTSPDEvaluator,
    PlusCmpKSPEvaluator,
    PlusBSPEvaluator,
    PlusEDPEvaluator,
    PlusSPPEvaluator,
)

NPHardEval_tasks = [
    ['hard_GCP', 'GCP', HardGCPDataset, PlusHardGCPEvaluator],
    ['hard_TSP', 'TSP', Hard_TSP_Dataset, PlusHardTSPEvaluator],
    ['hard_MSP', 'MSP', Hard_MSP_Dataset, PlusHardMSPEvaluator],
    ['cmp_GCP_D', 'GCP_Decision', CMP_GCP_D_Dataset, PlusCmpGCPDEvaluator],
    ['cmp_TSP_D', 'TSP_Decision', CMP_TSP_D_Dataset, PlusCmpTSPDEvaluator],
    ['cmp_KSP', 'KSP', CMP_KSP_Dataset, PlusCmpKSPEvaluator],
    ['p_BSP', 'BSP', P_BSP_Dataset, PlusBSPEvaluator],
    ['p_EDP', 'EDP', P_EDP_Dataset, PlusEDPEvaluator],
    ['p_SPP', 'SPP', P_SPP_Dataset, PlusSPPEvaluator],
]

NPHardEval_datasets = []
for name, path_name, dataset, evaluator in NPHardEval_tasks:
    NPHardEval_reader_cfg = dict(input_columns=['prompt', 'level'], output_column='q')

    NPHardEval_infer_cfg = dict(
        ice_template=dict(
            type=PromptTemplate,
            template=dict(
                begin='</E>',
                round=[
                    dict(role='HUMAN', prompt='</E>{prompt}'),
                    dict(role='BOT', prompt=''),
                ],
            ),
            ice_token='</E>',
        ),
        retriever=dict(type=ZeroRetriever),
        inferencer=dict(type=GenInferencer),
    )

    NPHardEval_eval_cfg = dict(evaluator=dict(type=evaluator), pred_role='BOT')

    NPHardEval_datasets.append(
        dict(
            type=dataset,
            abbr=name,
            path=f'./data/NPHardEval/{path_name}/',
            reader_cfg=NPHardEval_reader_cfg,
            infer_cfg=NPHardEval_infer_cfg,
            eval_cfg=NPHardEval_eval_cfg,
        )
    )
