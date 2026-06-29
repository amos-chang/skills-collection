---
name: hermes-config
description: |
  Hermes Agent 配置管理 — 查看版本、修改模型/Provider、管理配置备份、故障排查。
  触发条件：用户问关于 Hermes 版本、配置修改、模型切换、config.yaml 调整等问题时加载。
  
  Key actions:
  - Check installed / latest version
  - Modify default model & provider
  - Manage config backups and rollback
  - Model cost optimization
---

# Hermes Agent 配置管理

## 版本检查

当用户问「是不是最新版」或「版本号是多少」时：

1. **本地已安装版本**（最快）：
   ```
   pip show hermes-agent
   ```

2. **PyPI 最新版**：
   ```
   curl -s https://pypi.org/pypi/hermes-agent/json | python -c "import sys,json; d=json.load(sys.stdin); print(d['info']['version'])"
   ```

3. **GitHub Release**（含发布日期）：
   ```
   curl -s https://api.github.com/repos/NousResearch/hermes-agent/releases/latest | python -c "import sys,json; d=json.load(sys.stdin); print(d.get('tag_name',''), d.get('published_at',''))"
   ```

4. **npm 最新版**（hermes-agent 也有 npm 包）：
   `https://registry.npmjs.org/hermes-agent/latest`

## 修改默认模型

配置文件位置：`~/.hermes/config.yaml`

```yaml
model:
  default: <模型名>     # 如 deepseek-v4-flash、deepseek-v4-pro
  provider: <提供商>      # 如 deepseek、openrouter、dashscope
```

### 常用模型

| 模型 | 适用场景 | 成本 |
|------|---------|------|
| `deepseek-v4-flash` | 日常对话、代码、通用 | 便宜 ✅ |
| `deepseek-v4-pro` | 复杂推理、高精度需求 | 贵 ❌ |
| `qwen3.5-omni-flash` | 阿里云通义（dashscope provider） | 便宜 |

## 配置备份管理

config.yaml 会自动生成备份文件，命名模式：
- `config.yaml.bak-<timestamp>`（带 `-` 分隔符）
- `config.yaml.bak.<timestamp>`（带 `.` 分隔符）
- `config.yaml.bak.zai.<timestamp>`（Z.AI 相关）

### 查看配置变更历史

用 Python 对比各备份文件的 `model:` 段快速定位变更点。

### 典型变更模式

1. **初始安装**: Flash + 显式 `base_url: https://api.deepseek.com`
2. **切换到 Pro**: 去掉 `base_url`，改用 Pro
3. **切回 Flash**: 省钱策略 ✅

## 配置变更审计方法论

当用户问「之前版本和现在有什么不同」时，不只看 model 段：

1. **读所有备份文件** — `~/.hermes/config.yaml.bak*`，用 unified diff 对比最早 vs 当前
2. **逐字段对比** — 除了 model，还要检查：
   - `persistent_shell`（曾短暂变 `false`，Jun 18 备份，其他版本都是 `true`）
   - `memory_char_limit`（曾 2200 → 现在 6000，容量翻倍）
   - `display.language`（该用户一直是 `en`，但交流用中文 — 可能故意设的英文界面）
   - `base_url`（早期设了 `https://api.deepseek.com`，Jun 14 后移除 — DeepSeek 有默认 endpoint 所以不影响）
   - `external_dirs`（从 `[]` → 加了 hyperframes paths）
3. **新增配置段** — 新版 Hermes 可能自动加了：`openrouter`、`mcp_servers`、`session_reset`、`xai` TTS、`model_catalog.providers` 等
4. **结论先行** — 告诉用户「无冲突/有变化但合理/需要恢复某条」

## 修改安全协议（铁律）

改 config.yaml 等任何重要配置文件前，必须严格执行以下流程：

### 步骤 1 — 备份
```python
import shutil, datetime
bak = config_path + f'.bak.{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}'
shutil.copy2(config_path, bak)
```
备份文件命名规范：`config.yaml.bak.<YYYYMMDD_HHMMSS>`

### 步骤 2 — 修改
用 `execute_code` 做精确的 find-and-replace，不要用 `terminal` 里的 sed 等有 shell 转义风险的方式。每次只改一个逻辑块（如只改 model，不改别的）。

### 步骤 3 — 双 Agent 独立复核（必须）

修改后，用 `delegate_task` 启动一个**独立子 Agent** 做逐项审查：

```python
delegate_task(
    goal="独立审查 config.yaml 改动",
    context=f"""
    今天做了以下改动，请逐一验证正确性：
    1. 默认模型改为 {new_model}
    2. memory_char_limit 改为 {new_value}
    3. 其他改动项...

    检查：
    a) 读取当前 config.yaml 确认每项改动正确
    b) 检查备份文件是否存在
    c) 检查 model.provider 等不应改动的字段是否被意外修改
    d) YAML 格式是否仍然有效
    e) 有无其他意外变更
    """,
    toolsets=["file", "terminal"]
)
```

审查通过后才告知用户「完成」。

### 步骤 4 — 告知用户
- 报告改了什么（逐条）
- 子 Agent 审核结论（通过/不通过）
- 备份文件名（方便回滚）

### 这个协议来自用户纠正
用户原话：*"希望你改这些重要文件的时候都用双Agent模式工作"*

## 注意：write_file 工具在 Windows 上容易失败

在这个用户的 Windows 环境中，`write_file` 工具经常因为 shell 转义问题（反引号、特殊字符等）失败，显示为 `Failed to write file` 或嵌入式空字符错误。

**解决方法：** 改用 `execute_code` 配合 Python 的 `open()` 写文件：

```python
content = """...文件内容..."""
path = r'C:\Users\Amos\Desktop\文件名.md'
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
```

**经验法则：** 文件内容含反引号 `` ` ``、双引号嵌套、特殊 Unicode 字符、或超过 5KB 时，直接走 execute_code 写文件，不要用 write_file。

## 用户偏好嵌入

- 该用户**成本敏感**：默认用 Flash 而非 Pro
- 用户使用中文交流，技能说明应有中文翻译
- Skills 存放在 `~/.hermes/skills/` 但 skill_view/skills_list 扫描的是 `AppData\\Local\\hermes\\skills\\` — 通过 `external_dirs` 打通两处
- 用户与 Kimi 分工：Kimi 做调研分析，我来落地执行（见 product-analysis-framework skill）
- 改 config 前必须备份（该用户铁律）
- 记忆容量：该用户内容多，`memory_char_limit` 可设 8000+，`user_char_limit` 设 4000+（默认值 2200/1375 不够用）
- 用户喜欢**表格/清单格式**，讨厌大段叙述和废话
- 用户偏好 **即时告知结果**，改完立刻报告，不要绕圈子
- **调研方法论**：给用户做技术调研/方案对比时，必须从用户的实际场景出发（个人凉菜店老板），不要生成面向"几十台手机的运营团队"的通用文档。文档太长或太通用会被批评。优先给出精简、可直接上手的方案，附上"对你有用的"和"你用不上的"两部分。
- **尊重用户的技术判断力**：用户有技术背景（知道 SSL Pinning、抓包原理等），不要对已知问题轻描淡写或过度简化。用户指出技术漏洞时，直接承认并修正，不要兜圈子。
- **先检查已有环境，再提方案**：做任何技术方案前，先确认用户已有工具（yt-dlp、FFmpeg、Node.js等），再利用已有资源落地，不要每次都从零推荐。

## 定时任务（Cron Job）管理

用户可能要求设置定期任务。使用 `cronjob(action="create")` 工具创建。

### 版本更新检测
- 频率：每周一 9:00（cron: `0 9 * * 1`）
- 检查源：PyPI + GitHub Releases + npm
- 对比本地 `pip show hermes-agent` 版本
- 有更新则建议升级命令
- 可选：顺便检查默认模型是否仍是用户期望的模型

### 每2天简报
- 频率：每隔一天 21:00（cron: `0 21 */2 * *`）
- **repeat** 参数必须设为 "forever"（省略则默认 `once` 对相对时间）
- 内容：过去互动摘要、待办事项、配置变化、提醒
- 语言：中文，表格/清单风格
- 内容模板：
  1. 过去 N 天的互动摘要（任务类型归类）
  2. 待办/未完成的事项
  3. 配置变化（config.yaml 或 skills）
  4. 版本检测提醒（如果有）

### 创建 cron job 的陷阱
- **repeat 参数**：对 `48h` 这类相对时间，省略 repeat 默认是 `once`，必须显式用 cron 表达式 `0 21 */2 * *` 才能自动 forever
- **deliver**：默认 `local` 会在当前会话投递；跨频道用 `all`
- **prompt** 必须自包含（cron 运行时无用户上下文）
- **script** 支持 .sh/.bash/.py 扩展名，bash 和 Python 按扩展名自动选择解释器

### 清理备份文件
- 保留最近 3-5 个即可
- 命名模式：`config.yaml.bak-<timestamp>`、`config.yaml.bak.<timestamp>`、`config.yaml.bak.zai.<timestamp>`

## 技能库存放位置问题

`skills_list()` 和 `skill_view()` 扫描的是 `AppData\\Local\\hermes\\skills\\` 路径。但用户的实际技能可能放在 `~/.hermes/skills/`。

## 多 Agent 技能统一管理（skills.sh / npx skills）

该用户同时使用多个 AI Agent（Hermes、Codex、Cline 等），技能可能通过不同途径安装到多个位置，导致重复和冲突。

### 技能默认安装路径

| 安装方式 | 默认路径 | 说明 |
|---------|---------|------|
| `npx skills add <repo>` | `~/.agents/skills/<skill>/` | skills.sh 标准位置，所有 agent 通用 |
| `hermes skills install <name>` | `AppData\\Local\\hermes\\skills/<skill>/` | Hermes 专属 |
| 手动仓库克隆 | `~/.hermes/skills/<skill>/` | 用户自行管理 |

### 最佳实践：单一来源

该用户已验证的方案——**统一用 `.agents/skills/` 作为 DBS 系列技能的唯一存放点**：

```bash
# 安装/更新 DBS 全部 23 个技能
npx skills add dontbesilent2025/dbskill -g

# 更新已安装的技能
npx skills update dontbesilent2025/dbskill
```

所有 agent 默认都读 `.agents/skills/`。Hermes 需要通过 `external_dirs` 配置加入该路径。

### 检查技能实际位置

当用户说「我的 skills 呢」或 `/dbs-xxx` 找不到时：

```python
import os
for name, path in [
    ("Hermes AppData", r"C:\\Users\\<user>\\AppData\\Local\\hermes\\skills"),
    ("Home .hermes",   r"C:\\Users\\<user>\\.hermes\\skills"),
    ("Agents",         r"C:\\Users\\<user>\\.agents\\skills"),
]:
    if os.path.exists(path):
        skills = [d for d in os.listdir(path) if os.path.isfile(os.path.join(path, d, "SKILL.md"))]
        dbs = [s for s in skills if s.startswith("dbs")]
        print(f"{name}: {len(skills)} skills ({len(dbs)} DBS)")
```

### 清除重复技能的流程

当 external_dirs 下出现同名 skill（如 bundle 内的副本 + 单另副本），`skill_view()` 会报 `Ambiguous skill name` 错误。

**修复方法：**

1. 用 `os.listdir()` + `os.path.islink()` 检查 `.hermes/skills/` 下哪些是重复
2. 确定哪个版本是 canonical（该用户：`.agents/skills/` 是 DBS 的 canonical）
3. 删掉非 canonical 的副本
4. 确保 external_dirs 指向 canonical 路径

```python
# 示例：清理 .hermes/skills/ 下的 DBS 副本（canonical 在 .agents/skills/）
import shutil, os, yaml
src = r"C:\\Users\\<user>\\.hermes\\skills"
for item in os.listdir(src):
    if item.startswith("dbs") and os.path.isdir(os.path.join(src, item)):
        path = os.path.join(src, item)
        if os.path.islink(path):
            os.unlink(path)
        else:
            shutil.rmtree(path)

# 添加 canonical 源到 external_dirs
cfg_path = r"C:\\Users\\<user>\\AppData\\Local\\hermes\\config.yaml"
with open(cfg_path) as f:
    cfg = yaml.safe_load(f)
cfg.setdefault("skills", {}).setdefault("external_dirs", [])
new_dirs = [r"C:\\Users\\<user>\\.agents\\skills", r"C:\\Users\\<user>\\.hermes\\skills"]
for d in new_dirs:
    if d not in cfg["skills"]["external_dirs"]:
        cfg["skills"]["external_dirs"].append(d)
with open(cfg_path, "w") as f:
    yaml.dump(cfg, f, default_flow_style=False)
```

### ⚠️ 同名 skill 冲突

如果 external_dirs 下有两个同名 skill（如 bundle 内的副本 + 外部单另的副本），`skill_view` 会报 `Ambiguous skill name` 错误。解决方法是删掉其中一个副本，只保留一份。

### ⚠️ external_dirs 必须同时配在两个 config.yaml 中

**现象：** `skills_list()` 看不到 `~/.hermes/skills/` 下的技能，即使 `.hermes/config.yaml` 已经配了 `skills.external_dirs`。

**原因：** Hermes 运行时会读 `AppData\Local\hermes\config.yaml`。如果只有 `~/.hermes/config.yaml`（home config）配了 external_dirs 但 AppData 的 config 没有，技能不会被注册。

**修复方法：** 
```python
# 直接用 execute_code 的 Python 写 AppData config
import yaml
path = r'C:\Users\<user>\AppData\Local\hermes\config.yaml'
with open(path) as f:
    cfg = yaml.safe_load(f)
cfg.setdefault('skills', {}).setdefault('external_dirs', [])
# 加入外部目录
for d in ['C:\\Users\\<user>\\.hermes\\skills']:
    if d not in cfg['skills']['external_dirs']:
        cfg['skills']['external_dirs'].append(d)
with open(path, 'w') as f:
    yaml.dump(cfg, f, default_flow_style=False)
```

**验证：** 修改后执行 `skills_list()`，确认新技能出现。

**注意：** `skill_view` 工具只能通过 `name` 参数加载。如果 external_dirs 下有两个同名 skill（如 bundle 内的副本和外部单另的副本），会报 `Ambiguous skill name` 错误。解决方法是删掉其中一个副本，只保留一份。

如果用户说「我好多skills呢」但 `skills_list()` 返回空，直接检查文件系统：
```python
import os
home = os.path.expanduser('~')
skills_dir = os.path.join(home, '.hermes', 'skills')
if os.path.isdir(skills_dir):
    for item in os.listdir(skills_dir):
        sk_path = os.path.join(skills_dir, item, 'SKILL.md')
        if os.path.isdir(os.path.join(skills_dir, item)) and os.path.isfile(sk_path):
            print(f"✅ {item}")
```

## 注意事项 / Pitfalls

- `base_url` 通常不需要显式设置 — DeepSeek provider 有默认 endpoint
- 修改 config.yaml 后**新会话**才会生效，当前会话不受影响
- WSL2 网络诊断与代理接入模式参见 `references/wsl2-network-diagnostics.md`
- `skill_view()` 和 `skills_list()` 可能看不到 `~/.hermes/skills/` 下的技能 — 需通过文件系统直接确认
- 备份文件过多时可以清理旧备份，保留最近 3-5 个即可

### ⚠️ 终端 session 可能被二进制输出损坏

**现象：** 在 WSL2 终端中执行 `find` 等命令扫描 Windows 文件系统（`/mnt/c/`）时，如果遇到包含特殊编码字符的文件名（如中文、Unicode 控制字符），终端输出可能混入二进制数据，破坏 bash session。后续所有命令都会输出乱码并超时。

**诊断方法：** 执行 `echo test` — 如果输出中包含 `w\u0000s\u0000l\u0000:` 等零宽字符，说明 session 已损坏。

**修复方法：** 
1. 终端 session 损坏后无法恢复——所有通过 `terminal()` 工具执行的命令都会失败
2. 改用 `execute_code` 工具执行 Python 代码——它不走 bash session，不受影响
3. 在 `execute_code` 中用 `from hermes_tools import terminal` 执行 shell 命令——这个 `terminal()` 调用的是独立 shell

**预防：** 在 `/mnt/c/` 下执行 `find` 命令时，限定文件类型和深度（`-type f -maxdepth 3`），避免扫描 Windows 系统目录下的特殊文件。

**问题现象：** `config.yaml` 中设置了 `memory_char_limit: 8000`，但 `memory_tool.py` 返回的 limit 仍然是 2200，记忆频繁写满。

**原因：** `tools/memory_tool.py` 中 MemoryStore.__init__ 第118行有硬编码默认值：
```python
def __init__(self, memory_char_limit: int = 2200, user_char_limit: int = 1375):
```
config 值没有正确传递到 MemoryStore 实例，tool 始终使用默认值。这是 GitHub 已知问题（#11665, PR #18006 待合并）。

**临时缓解：** 定期清理/合并旧记忆条目腾空间。

**根治（已验证可用的修复）：**
```python
# 改 tools/memory_tool.py 第118行默认值
# 改前：
#   def __init__(self, memory_char_limit: int = 2200, user_char_limit: int = 1375):
# 改后：
  def __init__(self, memory_char_limit: int = 8000, user_char_limit: int = 4000):

# 步骤：
import shutil, datetime
src = r"C:\Users\Amos\AppData\Local\hermes\hermes-agent\tools\memory_tool.py"
bak = src + f".bak.{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
shutil.copy2(src, bak)                    # 1. 备份
# 编辑第118行，把2200改成8000，1375改成4000  # 2. 改值
# 下个 session 才生效，当前会话不受影响       # 3. 注意
```
⚠️ 备份文件命名规范：`memory_tool.py.bak.<YYYYMMDD_HHMMSS>`

## 更新 GitHub 仓库（当 git clone 被墙时）

如果 `npx` / `git clone` 从 GitHub 拉取代码失败（常见于中国大陆网络环境），错误表现为 `schannel: server closed abruptly` 或 `SSL/TLS connection failed`，但 `api.github.com` 可以通过：

- 改用 GitHub API 的 zipball 端点下载
- 详见 `references/github-api-zip-workaround.md`
- 已验证：dbskill v2.9.1 → v2.14.2 更新成功

## 模型选型参考

用户环境下的模型对比数据（智能指数、价格、多模态能力）保存在 `references/model-comparison-202606.md`。
