# agency-agents → Codex 安装备忘

## 仓库信息
- GitHub: `msitarzewski/agency-agents` (116K ⭐, MIT)
- 本地: `C:\Users\Amos\agency-agents\`
- 结构: 275 个 .md agent 文件，18 个部门目录
- 支持工具: Claude Code, Codex, Cursor, Aider, OpenCode, OpenClaw 等

## GitHub 下载（git clone 被墙时）

用 GitHub API zipball 绕过 git clone（Python execute_code 走 Windows 原生网络，直连 api.github.com）:

```python
import urllib.request, json, io, zipfile, os, shutil
url = "https://api.github.com/repos/msitarzewski/agency-agents/zipball/main"
req = urllib.request.Request(url, headers={"User-Agent": "Hermes-Agent"})
resp = urllib.request.urlopen(req, timeout=120)
data = resp.read()
target = r"C:\Users\Amos\agency-agents"
if os.path.exists(target): shutil.rmtree(target)
os.makedirs(target, exist_ok=True)
z = zipfile.ZipFile(io.BytesIO(data))
root_dir = next(n for n in z.namelist() if n.endswith("/"))
for name in z.namelist():
    if name == root_dir: continue
    rel = name[len(root_dir):]
    out = os.path.join(target, rel)
    if name.endswith("/"): os.makedirs(out, exist_ok=True)
    else:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f: f.write(z.read(name))
```

## 安装到 Codex

### 方案 A: 用项目自带的 convert.sh + install.sh（需要 WSL 代理）

```bash
export http_proxy=http://172.27.224.1:7897
export https_proxy=http://172.27.224.1:7897
cd /mnt/c/Users/Amos/agency-agents

# 先转换（只转 Codex 格式，--parallel 加速）
./scripts/convert.sh --tool codex --parallel
# ⚠️ 超时风险: 275 个 agent 转换可能超过 60s，建议设 timeout=120

# 再安装到 ~/.codex/agents/
./scripts/install.sh --tool codex

# 只装特定部门
./scripts/install.sh --tool codex --division marketing,product,engineering
```

### 方案 B: 手动 Python 脚本（convert.sh 超时时用）

当 convert.sh 超时时，直接写 Python 脚本把 .md 转成 Codex TOML：

```python
import os, re

src_dir = r"C:\Users\Amos\agency-agents\marketing"
out_dir = os.path.expanduser(r"~/.codex/agents")
os.makedirs(out_dir, exist_ok=True)

converted = 0
for fname in sorted(os.listdir(src_dir)):
    if not fname.endswith(".md"):
        continue
    with open(os.path.join(src_dir, fname), "r", encoding="utf-8") as f:
        content = f.read()
    # 解析 name
    name = fname.replace(".md", "").replace("-", " ").title()
    description = ""
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            frontmatter = parts[1]
            body = parts[2].strip()
            for line in frontmatter.split("\n"):
                if line.startswith("name:"):
                    name = line.split(":", 1)[1].strip().strip('"')
                elif line.startswith("description:"):
                    description = line.split(":", 1)[1].strip().strip('"')
    if not description:
        h1 = re.search(r'^# (.+)$', body, re.MULTILINE)
        if h1: name = h1.group(1).strip()
    # 写 TOML
    toml_path = os.path.join(out_dir, fname.replace(".md", ".toml"))
    with open(toml_path, "w", encoding="utf-8") as f:
        f.write(f'name = "{name}"\n')
        f.write(f'description = "{description[:200]}"\n')
        f.write(f'developer_instructions = """\n{body}\n"""\n')
    converted += 1
print(f"转换完成: {converted} 个 → {out_dir}")
```

### Codex 里使用

装好后在 Codex 会话中直接引用 agent 名字：

```
"激活 marketing-xiaohongshu-specialist，帮我分析这篇笔记"
"Use the marketing-douyin-strategist to plan a Douyin script"
"激活 marketing-content-creator，写一条炸鸡摊文案"
```

## Marketing 部门（对自媒体用户最有用）

36 个 agent，包括:
- 抖音策略师、小红书专家、B站内容策略、快手策略师、知乎策略师
- 公众号运营、微博策略师、短视频剪辑教练
- 内容创作者、增长黑客、社交媒体策略师
- 中国电商运营、私域流量运营、直播带货教练
- SEO 专家、百度 SEO 专家、ASO 优化师
- 跨境/国内电商运营、多平台分发

## 注意

- convert.sh 在 WSL 下通过代理跑时注意超时（60s 默认可能不够）
- Codex 的 ~/.codex/agents/ 目录如果不存在，先手动建或跑一次 `codex --help`
- 安装后重启 Codex 会话才能看到新 agent
