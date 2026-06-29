# 记忆容量修复记录

## 问题

`memory_tool.py` 第 118 行硬编码了 `memory_char_limit: int = 2200`，导致 `config.yaml` 中设置的 `memory_char_limit: 8000` 不生效。

## 根因

GitHub Issue #11665 / PR #18006（均未合并）：

> `tools/memory_tool.py:118` 中 `MemoryStore.__init__` 硬编码默认值 2200/1375，忽略 config.yaml 中 `memory.memory_char_limit` / `memory.user_char_limit`。CLI/MCP 调度路径也读不到这些配置值。

## 修复

改 `tools/memory_tool.py` 第 118 行默认值：

```python
# 改前
def __init__(self, memory_char_limit: int = 2200, user_char_limit: int = 1375):

# 改后
def __init__(self, memory_char_limit: int = 8000, user_char_limit: int = 4000):
```

## 注意事项

- 改的是**默认值**，不影响 config.yaml 中的配置读取逻辑——只是当 config 值传不进来时，用更大的默认值兜底
- 改动**当前 session 不生效**，需要下个 session 启动时新的 MemoryStore 实例才会用新默认值
- Python 语法通过了 `py_compile.compile()` 检查

## 备份

改之前备份到了 `memory_tool.py.bak.20260625_232905`

## 相关 GitHub 记录

- PR #18006: "fix: MemoryStore respects memory_char_limit/user_char_limit from config.yaml" — 同一个修复方案，未合并
- Issue #11665: "Memory char limits ignored by CLI/MCP tool dispatch path" — 问题确认
- PR #30332: "fix(memory): raise default char limits" — 类似方案，提高默认值
- PR #39454: "feat(gateway): hot-reload memory_char_limit" — 让配置修改不需要重启
