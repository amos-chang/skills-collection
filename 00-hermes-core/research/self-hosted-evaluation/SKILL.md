---
name: self-hosted-evaluation
description: Evaluate whether a self-hosted service is worth the setup effort. Covers feasibility assessment, automation potential, maintenance burden, and platform compatibility (Windows/WSL). Triggered when user asks "这个搭的工程难度大不大" / "能不能自动化" / "值不值得自己搭" about any service.
allowed-tools: Bash(*), Python(*), read_file(*), write_file(*), patch(*), search_files(*)
---

# Self-Hosted Service Evaluation

评估一个自建服务是否值得花时间去搭。

## 触发条件

用户问以下任何问题：
- "这个搭的工程难度大不大？"
- "能不能自动化？"
- "自己搭值不值得？"
- "有现成的/免费的替代吗？"
- "过程好不好搞？"

## 评估框架（五维评分）

### 1. 部署方式
- `Docker compose` → 最简单，通常一条命令
- `Docker + config` → 中等，需要写配置
- `裸机编译` → 最难，依赖多，容易踩坑
- 评分：1（简单）→ 5（难）

### 2. 网络要求
- 是否需要海外网络（GitHub Docker 镜像）
- 国内是否有镜像源替代
- 是否需要代理

### 3. Windows/WSL 兼容性
- 是否依赖 systemd（WSL 默认没有）
- 端口映射是否复杂
- 文件系统性能问题（跨 /mnt/c 读写）

### 4. 自动化程度
- 是否有官方安装脚本
- 是否有 Ansible/Shell 自动化方案
- 社区维护的 Dockerfile 质量
- 后续升级是否顺手

### 5. 维护成本
- 配置复杂度
- 是否需要定期手动干预
- 资源消耗（内存/CPU/磁盘）

## 用户偏好（硬约束）

- **零风险优先**：不接受需要装系统证书、改 hosts、root 权限的方案
- **不依赖第三方不稳定工具**：不要推荐那种"装完就废"的方案
- **双 AI 验证**：拿不准的出文档，让 Codex/Kimi 交叉评估

## 输出格式

给用户的结论应该包含：
1. **一句话结论** — 值不值得搞
2. **难度评分**（1-5）
3. **自动化可行性** — 能不能一键部署
4. **推荐路径** — Docker / 公共实例 / 放弃
5. **白嫖替代方案** — 有没有即开即用的免费替代

## 引用文件

本 skill 附带以下参考文件：

| 文件 | 用途 |
|------|------|
| `references/searxng-setup-research.md` | SearXNG 搭建评估的详细调研清单和待办项 |

## 常见 Pitfalls

- **WSL 里 127.0.0.1 不等于 Windows 宿主机** — 需要走网关 IP 或用 `host.docker.internal`
- **国内 Docker Hub 镜像经常挂** — 提前准备好镜像加速源
- **Systemd 缺失** — WSL 没有 systemd，很多安装脚本直接跪
- **端口冲突** — Windows 上常见 80/443/3000 被占用
