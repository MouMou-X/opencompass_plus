from mmengine.config import read_base

with read_base():
    from .qwen_flash import models as qwen_flash # noqa: F401, F403
    from .qwen_plus import models as qwen_plus # noqa: F401, F403
