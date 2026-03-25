from opencompass.openicl.icl_evaluator import BaseEvaluator


class PlusHardGCPEvaluator(BaseEvaluator):
    """hard_GCP 评估器存根。"""

    def score(self, predictions, references):
        return {}
