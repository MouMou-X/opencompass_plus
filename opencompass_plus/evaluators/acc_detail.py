"""PlusAccDetailEvaluator — 带逐题详情的 Accuracy 评估器。

复制自 opencompass AccwithDetailsEvaluator，用于验证：
在不修改 OpenCompass 注册表的前提下，外部包的评估器能否
被 mmengine Registry.get() 的 get_object_from_string fallback 正确解析。
"""

from opencompass.openicl.icl_evaluator import BaseEvaluator


class PlusAccDetailEvaluator(BaseEvaluator):
    """计算 accuracy 并输出每道题的判定详情。"""

    def score(self, predictions, references, origin_prompt) -> dict:

        if len(predictions) != len(references):
            return {'error': 'preds and refrs have different length.'}

        details = {}
        correct, total = 0, 0
        for index, (pred, ref) in enumerate(zip(predictions, references)):
            is_correct = pred == ref
            correct += is_correct
            details[str(index)] = {
                'prompt': origin_prompt[index],
                'pred': pred,
                'refr': ref,
                'is_correct': is_correct,
            }
            total += 1

        results = {'accuracy': correct / total * 100, 'details': details}
        return results
