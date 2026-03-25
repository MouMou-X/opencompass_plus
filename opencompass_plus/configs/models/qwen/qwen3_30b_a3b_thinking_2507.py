from opencompass_plus.models import Qwen

api_meta_template = dict(
    round=[
        dict(role='HUMAN', api_role='HUMAN'),
        dict(role='BOT', api_role='BOT', generate=True),
    ],
)

generation_kwargs = dict(
    max_tokens=32768,
    temperature=0.0,
    thinking_budget=32768,
)

models = [
    dict(
        abbr='qwen3-30b-a3b-thinking-2507-api',
        type=Qwen,
        path='qwen3-30b-a3b-thinking-2507',
        key='ENV',
        meta_template=api_meta_template,
        query_per_second=1,
        max_out_len=2048,
        batch_size=8,
        generation_kwargs=generation_kwargs,
    ),
]
