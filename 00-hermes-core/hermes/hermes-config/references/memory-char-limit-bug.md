# memory_char_limit Bug: config.yaml 值被 tool 硬编码覆盖

## 问题

`config.yaml` 中设置 `memory_char_limit: 8000`，但 `memory()` tool 返回的 limit 仍是 2200。

## 根因

`tools/memory_tool.py:118` — `MemoryStore.__init__` 硬编码默认值：

```python
def __init__(self, memory_char_limit: int = 2200, user_char_limit: int = 1375):
```

config.yaml 中的 `memory_char_limit` 值没有通过工具调度链路传入 tool 实例。

## GitHub 关联

| 编号 | 内容 | 状态 |
|------|------|------|
| [#18006](https://github.com/NousResearch/hermes-agent/pull/18006) | MemoryStore 尊重 config.yaml 的 memory_char_limit | **PR 开放，未合并** |
| [#11665](https://github.com/NousResearch/hermes-agent/issues/11665) | CLI/MCP 调度路径读不到 config 值 | **Issue 开放，未修复** |
| [#39454](https://github.com/NousResearch/hermes-agent/pull/39454) | 让 memory_char_limit 热加载生效 | **PR 开放，未合并** |

## 临时方案

由于这是一个代码级别的 bug（不是配置问题），有三种绕过方式：

1. **接受 2200 限制** — 定期清理/合并旧条目（当前 ~80% 容量）
2. **手动改源码** — 修改 `tools/memory_tool.py` 第 118 行默认值（已由 PR #18006 验证方案）
3. **等官方修复** — 监控 PR #18006 合并状态

## 验证方法

调用 `memory()` tool 报告当前 limit：
```
"usage": "72% — 1,597/2,200 chars"
如果 limit 部分是 8000+ 说明已修复
```

## 2026-06-25 诊断过程

1. 用户报告记忆又满了，说之前扩到 6000 了
2. 检查 config.yaml → memory_char_limit: 8000 ✅ 已配置
3. 检查 memory_tool.py 源码 → 确认硬编码默认值 2200
4. 搜索 GitHub Issues → 找到 #18006、#11665、#39454 三个关联记录
5. 确认这是已知 bug，不是配置问题
6. 用户要求先搜已有方案再动手，不随便试验
