# Skills.sh 离线安装（受限网络 / GitHub 被墙）

当 GitHub HTTPS 不可用时（如大陆网络环境），`npx skills add <package> --skill <name> -g` 会失败，因为它底层执行 `git clone https://github.com/<org>/<repo>.git`。

## 替代方案：GitHub API zip 下载

GitHub 的 zipball API 通常可通（域名和连接方式不同），绕过直连限制。

### 步骤

```python
import urllib.request, ssl, io, zipfile, os

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

repo = "agentspace-so/runcomfy-agent-skills"
api_url = f"https://api.github.com/repos/{repo}/zipball/main"

req = urllib.request.Request(api_url, headers={"User-Agent": "Hermes"})
r = urllib.request.urlopen(req, timeout=60, context=ctx)
data = r.read()

z = zipfile.ZipFile(io.BytesIO(data))

# 找到 zip 根目录名
root_dir = next(name for name in z.namelist() if name.endswith('/'))

skill_name = "video-edit"
target_base = os.path.expanduser("~/.hermes/skills")
safe_name = repo.replace('/', '-')

skill_files = [f for f in z.namelist() if f"/{skill_name}/" in f]
for f in skill_files:
    rel = '/'.join(f.split('/')[2:])  # 去掉 root_dir + skill_name/
    if not rel:
        continue
    out_path = os.path.join(target_base, safe_name, skill_name, rel)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'wb') as out:
        out.write(z.read(f))
```

### 验证

```bash
ls ~/.hermes/skills/agentspace-so-runcomfy-agent-skills/video-edit/SKILL.md
```

## 已知可用的仓库

| skills.sh 链接 | GitHub 仓库 | 技能 |
|----------------|-------------|------|
| `agentspace-so/runcomfy-agent-skills/video-edit` | `agentspace-so/runcomfy-skills` | video-edit, kling-3-0 |
| `supabase/agent-skills/supabase-postgres-best-practices` | `supabase/agent-skills` | supabase-postgres-best-practices |

## 注意

- 手动安装的版本固定（下载时的版本），不会自动更新
- 放对目录（`~/.hermes/skills/<category>/<name>/SKILL.md`）即被 Hermes 自动发现
- 更新需要重新下载覆盖
