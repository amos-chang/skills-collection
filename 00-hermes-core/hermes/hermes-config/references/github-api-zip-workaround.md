# GitHub API ZIP 下载方案（当 git clone 被墙时）

> 适用于 GitHub 主站被网络拦截，但 API 仍可访问的环境（如中国大陆）。
> 已验证：2026-06-24 dbskill 更新 v2.9.1 → v2.14.2

## 症状

```
git clone 报错：
  fatal: unable to access 'https://github.com/xxx/xxx.git/':
    schannel: server closed abruptly (missing close_notify)
  — 或 —
    schannel: failed to receive handshake, SSL/TLS connection failed

curl github.com → HTTP 000（超时/连接失败）
curl api.github.com → HTTP 200（正常）
curl registry.npmjs.org → HTTP 200（正常）
```

## 解决方案：走 API 下载 zip

```python
import urllib.request, zipfile, io, os, shutil

target_dir = r'C:\Users\Amos\.hermes\skills'
repo = 'dontbesilent2025/dbskill'  # 换成目标仓库
tag = 'v2.14.2'                     # 换成目标版本

url = f'https://api.github.com/repos/{repo}/zipball/{tag}'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=60)
data = resp.read()

# 解压
z = zipfile.ZipFile(io.BytesIO(data))
# 自动识别 zip 内的根目录名（格式：user-repo-commitHash）
root_dirs = set()
for name in z.namelist():
    root = name.split('/')[0]
    root_dirs.add(root)
zip_root = list(root_dirs)[0]

# 提取
z.extractall(target_dir)

# 重命名为目标目录名
extracted = os.path.join(target_dir, zip_root)
final = os.path.join(target_dir, 'dbskill-main')  # 换成目标目录名
if os.path.isdir(final):
    shutil.rmtree(final)
os.rename(extracted, final)
```

## 优点

- 不需要 git 协议，纯 HTTPS，API 不易被墙
- 可精确指定版本 tag 或 branch
- 不依赖 `npx` / `skills` CLI 等中间工具，直接落地

## 验证

```python
# 检查 VERSION 文件
version_file = os.path.join(target_dir, 'dbskill-main', 'VERSION')
if os.path.isfile(version_file):
    with open(version_file) as f:
        print(f"Version: {f.read().strip()}")

# 或检查 skills 目录
skills_dir = os.path.join(target_dir, 'dbskill-main', 'skills')
if os.path.isdir(skills_dir):
    skills = [d for d in os.listdir(skills_dir) 
              if os.path.isdir(os.path.join(skills_dir, d))]
    print(f"{len(skills)} skills")
```

## 注意

- API 下载的是这个 tag 对应的代码快照，**不是 git 仓库**（没有 .git 目录，不能 git pull 更新）
- 下次更新需要重新下载新版本 zip 覆盖
- GitHub API 未经认证有 60 次/小时的速率限制，对本场景足够用
