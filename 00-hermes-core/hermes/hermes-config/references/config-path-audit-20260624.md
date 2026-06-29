# 配置路径审计记录（2026-06-24）

> 用户要求对 config.yaml 备份版本做全面对比，检查路径一致性和配置差异。

## 审计范围

- 8 个 config.yaml 备份文件（Jun 10 ~ Jun 22）
- 技能目录路径
- MCP 服务器路径
- 环境文件路径
- 记忆文件中提到的路径

## Skills 4 处分立问题

| 位置 | 内容 | 状态 |
|------|------|------|
| `AppData\Local\hermes\skills\` | skill_list() 读取位置 | ✅ |
| `~\.hermes\skills\` | 32 个用户技能实际所在地 | ❌ 原不可见，已修复 |
| `~\.hermes\skills\.hermes\skills\` | superpowers-zh 框架 20 个内置技能 | ❌ 原不可见 |
| `AppData\...\optional-skills\creative\hyperframes\` | external_dirs 配置 | ✅ |

### 修复
在 `config.yaml` 的 `skills.external_dirs` 中添加：
```yaml
- 'C:\Users\Amos\.hermes\skills'
```

## 配置演变时间线

| 时间 | 默认模型 | base_url | memory_char_limit | user_char_limit | persistent_shell |
|------|---------|----------|------------------|----------------|-----------------|
| Jun 10 (4个备份) | deepseek-v4-flash | 有 | 2200 | — | true |
| Jun 14 | deepseek-v4-pro | 移除 | 2200 | — | true |
| Jun 17 | deepseek-v4-pro | 无 | 2200 | — | true |
| Jun 18 | deepseek-v4-pro | 无 | 2200 | — | **false** (异常) |
| Jun 22 (zai) | deepseek-v4-pro | 无 | 2200 | — | true (恢复) |
| 当前 | deepseek-v4-flash ✅ | 无 | **8000** ✅ | **4000** ✅ | true ✅ |

## 新增配置段（旧版没有，新版自动加的）

- `openrouter.response_cache` — 缓存以省钱
- `xai` TTS 配置（voice_id, language, sample_rate, bit_rate）
- `mcp_servers` — filesystem + puppeteer
- `session_reset` — 每天 4:00 自动重置
- `model_catalog.providers` — deepseek + dashscope
- `tool_progress: all`

## 环境文件变量

`.env` 中配置了：
- DEEPSEEK_API_KEY
- DASHSCOPE_API_KEY
- AGNES_API_KEY
- FEISHU_* (多行，含 APP_ID/APP_SECRET/DOMAIN/CONNECTION_MODE)
- GATEWAY_ALLOW_ALL_USERS=true

## 其他路径检查结果

| 路径 | 状态 |
|------|------|
| `C:\.agents\skills` | ✅ 存在 |
| `C:\Users\Amos\gbrain` | ✅ 存在 |
| `C:\Users\Amos\gbrain-repo` | ✅ 存在 |
| `C:\Users\Amos\.codex\AGENTS.md` | ⚠️ 空文件 0 字节 |
| `C:\Users\Amos\Videos\bilibili` | ✅ 存在 |
| `C:\Users\Amos\Videos\references` | ✅ 存在 |
| `C:\Users\Amos\bili_cookies.txt` | ✅ 存在 |
| `C:\Users\Amos\v2rayN\v2rayN-windows-64\guiConfig.json` | ✅ 存在 |
| `C:\Users\Amos\Videos\record-ref.ps1` | ✅ 存在 |

## 双 Agent 复核确认（2026-06-24）

子 Agent 独立审查结论：全部通过 ✅
- 模型改 Flash 正确
- memory_limit 8000 / user_limit 4000 正确
- external_dirs 新增正确
- 备份文件完好
- 无意外字段变更
- YAML 格式有效
