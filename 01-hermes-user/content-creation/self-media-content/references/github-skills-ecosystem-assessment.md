# GitHub Skills 生态评估（2026年6月）

## 调研结论

### Skills 的本质

大部分 GitHub 上的 AI Agent "Skills" = 结构化 Prompt 模板，不是真正的插件或工具。

| 声称 | 实际 |
|------|------|
| "AI skill 市场" | Prompt 配方分享站 |
| "即插即用" | 需要加载到对应 Agent 的 skill 系统 |
| "插件架构" | 大部分是 YAML + Markdown 文本注入 |

### 四种技术模式

| 模式 | 代表 | 本质 |
|------|------|------|
| **Prompt 注入** | Claude Code Skills | 一段文本塞进系统提示词 |
| **脚本插件** | GenAIScript/ LangChain Tools | JS/Python 函数通过 tool calling 调用 |
| **MCP 协议** | Model Context Protocol | 外部服务器 JSON-RPC 通信（最有前景） |
| **依赖注入** | CrewAI Tools | Python 类注册到框架 |

### 社区共识

- "Skills are just system prompts with extra steps" — HN 高赞评论
- "I looked at 20 'agent skill' repos. Only 2 had actual utility." — Reddit
- "Skills are just a way to share prompt recipes. They're not a plugin system." — Anthropic 工程师
- 真正有价值的不是 skill 这个载体，而是 MCP 这样的标准化协议

### 对内容创作者的启示

1. **别迷信 GitHub Skills** — 大部分和你自己写 Prompt 没区别
2. **方法论比工具重要** — dbs-benchmark 的五重过滤法、模仿颗粒度检查表，这些是真正有价值的东西
3. **MCP 值得关注** — filesystem、brave-search、puppeteer 等 MCP server 能做真正的自动化
4. **先动手做** — 拍素材、写脚本、试 Prompt，比研究 skill 生态有用

### 来源

- https://github.com/claude-code/skills
- https://github.com/openai/codex-skills (已弃用)
- https://github.com/microsoft/genaiscript
- https://spec.modelcontextprotocol.io
- HN/Reddit 社区讨论（见会话 20260614）
