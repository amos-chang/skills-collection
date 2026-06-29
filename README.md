# Skills Collection 汇总仓库

一键式 Hermes Agent 技能收藏夹——把散落在各处的 120+ 个 skill 集中到一个仓库。

## 来源一览

| 目录 | 来源 | Skill 数 | 大小 |
|------|------|----------|------|
| `00-hermes-core/` | Hermes Agent 官方核心技能 | 8 | ~195 KB |
| `01-hermes-user/` | 本地安装的用户级技能 (gstack/creative 等) | 40 | ~47 MB |
| `02-dbs-skills/` | dontbesilent 商业工具箱 (23 个诊断工具) | 23 | ~472 KB |
| `03-awesome-claude/` | ComposioHQ/awesome-claude-skills 社区技能 | 31 | ~11 MB |
| `04-agency-agents/` | agency-agents 多 Agent 系统 (20 领域) | 20 | ~5.5 MB |

**总计: 122+ 个 skill，~64 MB**

## 安装方式

### 方法 1：添加到 Hermes external_dirs

在 `config.yaml` 的 `skills.external_dirs` 中加入:

```yaml
skills:
  external_dirs:
    - <本仓库克隆路径>
```

### 方法 2：手动复制

```bash
# 复制需要的 skill 到 Hermes 主目录
cp -r <repo>/00-hermes-core/* ~/AppData/Local/hermes/skills/
```

## 目录结构

```
skills-collection/
├── 00-hermes-core/         # Hermes 内置基础技能
│   ├── core/               # guard-rules 等核心规则
│   ├── hermes/             # Hermes 配置管理
│   ├── loop-workflow/      # AI 反馈闭环工作法
│   ├── research/           # 学术搜索工具链
│   └── ...
├── 01-hermes-user/         # 本地技能安装目录
│   ├── gstack/             # gstack 全套 QA/部署/设计工具
│   ├── creative/           # 创意生成 (ASCII/Manim/p5.js/Excalidraw)
│   ├── content-growth-system/  # 内容传播全流程
│   ├── research/           # 论文检索、博客监控
│   ├── productivity/       # Airtable/Google/Notion/Linear
│   └── ...
├── 02-dbs-skills/          # dontbesilent 商业工具箱
│   ├── dbs/                # 主入口（自动路由）
│   ├── dbs-diagnosis/      # 商业模式诊断
│   ├── dbs-content/        # 内容创作诊断
│   ├── dbs-decision/       # 个人决策系统
│   └── ...
├── 03-awesome-claude/      # 社区技能合集
│   ├── mcp-builder/        # MCP 服务器构建
│   ├── video-downloader/   # 视频下载
│   ├── content-research-writer/  # 内容调研写作
│   └── ...
└── 04-agency-agents/       # 多 Agent 工作流
    ├── marketing/          # 营销 Agent
    ├── engineering/        # 工程 Agent
    ├── security/           # 安全 Agent
    └── ...
```

## 许可

各技能保留原始许可。来源：
- `00-core` + `01-user`: Hermes Agent (Nous Research)
- `02-dbs`: dontbesilent2025/dbs
- `03-awesome-claude`: ComposioHQ/awesome-claude-skills
- `04-agency-agents`: agency-agents 项目
