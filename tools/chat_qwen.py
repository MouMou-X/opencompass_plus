from opencompass_plus.configs.models.qwen.qwen3_30b_a3b_thinking_2507 import models

model_cfg = dict(models[0])
model_type = model_cfg.pop('type')
print(model_cfg)
# 过滤掉框架运行时参数
for key in ('abbr', 'batch_size', 'max_out_len', 'run_cfg','query_per_second'):
    model_cfg.pop(key, None)

model = model_type(**model_cfg)
print('generation_kwargs actually passed:', model.generation_kwargs)

prompt = '写一首关于春天的诗'
response = model.generate([prompt], max_out_len=5)
print(response[0])