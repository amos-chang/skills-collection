# External Truth Gate 架构

> 用户 2026-06-25 提出的 5 步落地路线图

## 核心原则

**tool output ≠ FACT**
**verified tool output = FACT**

## 5 步落地路线图

| Step | 内容 | 状态 |
|------|------|------|
| 1 | RULE_LAYER.md 文件 | ✅ `rules/guard.md` + `core/guard-rules` skill |
| 1b | 注入 system_prompt | ⏳ 待确认方式 |
| 2 | Tool wrapper 统一状态标签 | ❌ 需改 agent 源码 |
| 3 | Reconciliation layer | ❌ 需改 agent pipeline |
| 4 | 模型不直接可信 tool output | ✅ 已执行（loop-workflow skill 强制） |
| 5 | Debug mode 输出结构 | ✅ 已定义，关键决策时使用 |

## 实现方式

- `rules/guard.md` — 完整规则文件（C:\Users\Amos\AppData\Local\hermes\hermes-agent\rules\guard.md）
- `core/guard-rules` skill — 可注入 system prompt 的版本
- `loop-workflow` skill — 日常工作流程中强制规则落地
