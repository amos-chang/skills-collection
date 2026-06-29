# SearXNG 搭建评估 — 待调研

> 用户要求：下次简报汇报搭建难度和自动化可行性

## 已知信息

- **类型**：元搜索引擎，聚合 70+ 引擎结果
- **运行方式**：Python + Redis（或直接 Docker）
- **依赖**：需要运行中的 SearXNG 实例
- **替代方案**：使用公共实例（无需搭建，即开即用）
- **当前状态**：Hermes 的 searxng-search skill 已安装但标记 "unsupported on this platform"

## 调研清单（简报前完成）

### 1. 部署难度
- [ ] Docker 部署一条命令能搞定吗？
- [ ] 国内拉取镜像是否有替代源？
- [ ] WSL 上能不能直接跑（systemd？）
- [ ] 配置修改复杂吗（搜索引擎选择、UI 定制）？

### 2. 自动化
- [ ] 有没有 docker-compose.yml 一键部署方案？
- [ ] 有没有 Ansible/脚本自动化方案？
- [ ] 升级维护频率如何？

### 3. 公共实例替代
- [ ] 有哪些稳定的公共 SearXNG 实例？
- [ ] 公共实例的可用性和速度如何？
- [ ] 有没有隐私风险？

### 4. 网络环境
- [ ] 海外不通的情况下能不能跑通？
- [ ] 需要配置上游搜索引擎 API Key 吗？
- [ ] 能不能只接国内能直达的引擎？

## 参考链接（待补充）

- 官方文档：https://docs.searxng.org/
- Docker 部署：https://github.com/searxng/searxng-docker
- 公共实例列表：https://searx.space/
