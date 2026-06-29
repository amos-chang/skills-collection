# Perplexity Comet 安装与使用

## 简介
Perplexity Comet 是 Perplexity AI 推出的 AI 浏览器，专为深度研究设计。
对接 arXiv、PubMed、Semantic Scholar 等学术源，支持跨论文对比分析。
自 2026 年中起全球免费开放，无需排队或 Max 订阅。

## 下载
- 官方介绍页：https://www.perplexity.ai/comet
- 官方下载页：https://www.perplexity.ai/download-comet
- 自动识别系统（Mac / Windows），点击 Get Comet 获取安装包

## Windows 安装
1. 挂好网络代理（Clash 等）
2. 打开下载页，下载安装包
3. 如安装卡在"等待网络连接"——代理未走系统通道，退出安装，用 cmd 执行：
   ```
   set http_proxy=http://127.0.0.1:7890
   set https_proxy=http://127.0.0.1:7890
   start "" ".\comet_installer_latest.exe"
   ```
4. 登录 Perplexity 账号（Google / Apple / 邮箱）
5. 首次启动按引导设置完成

## 学术使用
- 免费版每天 5 次 Pro Search
- Pro 订阅 $20/月：Deep Research 自动多轮检索生成报告（需海外卡）
- 工作流：搜到论文 → 粘贴链接 → Summarize → 侧边栏跨论文对比

## 与 Hermes 配合
Hermes 负责搜论文（OpenAlex 国内直连），Comet 负责深度研读。
Comet 是独立桌面应用，Hermes 无法直接调用。
