# 技能加载机制与限制（2026-06-27 查证）

> 本文件记录 Hermes Agent 技能系统的加载机制，以及"规则不生效"问题的根因分析。
> 来源：Hermes 官方文档 https://hermes-agent.nousresearch.com/docs/user-guide/features/skills

## 渐进式披露（Progressive Disclosure）

Hermes 技能系统采用三级加载：

| 级别 | 内容 | 何时在上下文中 | Token 成本 |
|------|------|---------------|-----------|
| Level 0 | 技能名 + 描述（YAML frontmatter） | **每次会话自动** | ~3k tokens（全部技能） |
| Level 1 | 完整 SKILL.md + metadata | **仅当 agent 调用 skill_view(name)** | 视内容而定 |
| Level 2 | references/templates/scripts 目录内文件 | **仅当 agent 调用 skill_view(name, path)** | 视内容而定 |

**关键结论：skill 的完整正文内容不是系统提示的一部分。** 只有 YAML frontmatter 的 `name` 和 `description` 字段自动出现在系统提示的技能索引中。

## 为什么"每次回复前加载"不可靠

用户在记忆（memory）中记录"每次回复前加载 guard-rules"是一个*自指依赖*：
- Agent 需要遵守规则来正确行为
- 但 Agent 必须先"想起来"加载规则才能看到它
- "想起来"这个动作本身应受规则约束——形成循环

加上 LLM 的 "Lost in the Middle" 效应（Liu et al., 2023）：
- 长上下文场景下，中间位置内容注意力权重显著降低
- 记忆（memory）注入在对话早期有效，但随着轮次增加，记忆文本从"开头"滑向"中间"
- DeepSeek V4 Flash 等性价比模型上注意力衰减更明显

## 正确的方案：上下文文件（Context Files）

Hermes 提供另一种机制让规则自动、永久地注入每个会话：

| 文件 | 位置 | 注入方式 |
|------|------|---------|
| SOUL.md | `~/.hermes/SOUL.md` | 每次会话自动注入 system prompt |
| AGENTS.md | 项目根目录 | 启动时自动发现并注入 |
| .hermes.md | 项目根目录 | 最高优先级项目上下文 |

Context Files 会经过安全扫描和截断后，直接追加到系统提示中。**这才是"每次会话自动注入"的正确实现。**

## SOUL.md 配置建议

```yaml
# 在 ~/.hermes/SOUL.md 中添加以下内容即可让 guard-rules 永久生效

## 响应格式规则

所有输出必须按以下分类标注：

- [FACT] — 来自已验证的 tool_result，status=success
- [INFER] — 多工具交叉推理，无直接验证
- [UNKNOWN] — 无可用工具 / 工具失败 / 冲突

### 禁止行为

- 永不编造（FACTUALITY RULE）
- 不假设系统状态（NO HALLUCINATION）
- 失败/缺失的工具结果不可用（TOOL RELIABILITY）
- 冲突证据降级为 INFER，无一致降级为 UNKNOWN
- 不跨轮次携带未验证状态（STATE PERSISTENCE）
- 不用假设填充缺失（NO AUTO-FILL）
```

## 本文件历史

- 2026-06-27: 初始创建。来源：用户发现 guard-rules 不生效，经查证为技能渐进式披露机制导致。
