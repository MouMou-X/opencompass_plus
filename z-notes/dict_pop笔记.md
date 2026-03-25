# dict.pop() 笔记

#python #字典 #基础语法

## 一句话定义
`dict.pop(key)` = **取值 + 删除键**，二合一。

## 与其他取值方式的区别

| 写法 | 取到值 | 字典会变吗 |
|------|--------|-----------|
| `d['key']` | ✅ | ❌ 不变 |
| `d.get('key')` | ✅ | ❌ 不变 |
| `d.pop('key')` | ✅ | ✅ **键被删除** |

## 安全写法

```python
d.pop('key')        # key 不存在 → KeyError 崩溃
d.pop('key', None)  # key 不存在 → 返回 None，不崩溃
```

## 实际场景（来自 chat_qwen.py）

```python
# 把 'type'（模型类）从配置字典里分离出来
model_type = model_cfg.pop('type')

# 清除框架内部参数，避免传给模型构造函数时报错
for key in ('abbr', 'batch_size', 'max_out_len', 'run_cfg'):
    model_cfg.pop(key, None)  # 用 None 兜底，字段不存在也不崩溃

# 用剩下的干净参数构造模型
model = model_type(**model_cfg)
```

> 不 pop 掉 `type` 的后果：`QwenModel(type=QwenModel, ...)` → `TypeError: unexpected keyword argument 'type'`

## 核心记忆点
- `pop` 的目的是**把某个键从字典里分离出去单独用**，同时保证字典剩余内容干净
- 可选字段用 `pop(key, None)` 保护，必须存在的字段用 `pop(key)`
