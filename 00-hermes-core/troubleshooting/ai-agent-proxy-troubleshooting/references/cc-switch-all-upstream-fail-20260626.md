# CC Switch 全上游连接失败排查记录 (2026-06-26)

## 症状

- Codex 使用 CC Switch 连接 DeepSeek（deepseek-v4-flash）时报错
- CC Switch 日志显示 `[FWD-003] Provider DeepSeek 请求失败: 请求转发失败: 连接失败: error sending request for url (https://api.deepseek.com/v1/chat/completions)`
- CC Switch 更新检查也失败：`tauri_plugin_updater::updater] failed to check for updates: error sending request for url (https://github.com/farion1231/cc-switch/releases/latest/download/latest.json)`
- **从 WSL 测试 DeepSeek 正常**（返回 HTTP 401，说明请求到达了服务器）
- **从 WSL 测试 GitHub 正常**（返回 HTTP 200）

## 关键线索

WSL 能连 → Windows 端的 CC Switch 不能连 → 不是网络/运营商问题，是 Windows 端的限制。

## 排查过程

### 1. 读取 CC Switch 日志
```
~/.cc-switch/logs/cc-switch.log
```
日志显示连续的 `FWD-003` 错误，同时 `tauri_plugin_updater` 也报错 → 不是 DeepSeek 单点问题。

### 2. 读取 CC Switch 数据库确认配置
```
~/.cc-switch/cc-switch.db
```
查询到：
- 当前 Codex 选中 provider: `064aa165-e12f-49cf-98ca-1b1bb632ee12` (DeepSeek)
- DeepSeek provider 配置: `base_url = "https://api.deepseek.com"`（直连，不经过其他代理）
- 本地代理端口: `15721`
- `proxy_enabled = 1`, `enabled = 1`

### 3. 读取 CC Switch 设置
```
~/.cc-switch/settings.json
```
- `enableLocalProxy: true` — 本地代理模式
- `enableFailoverToggle: false` — 无故障转移

### 4. 检查 Windows 系统代理
```powershell
Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings'
```
- `ProxyEnable = 0`（已关闭）
- `ProxyServer = 127.0.0.1:7897`（旧的 Clash 代理地址残留）

## 可能根因（按概率排序）

1. **Windows Defender 实时防护拦截了 CC Switch 的出站 HTTPS** — Tauri 打包的应用无数字签名时可能被静默限制
2. **CC Switch 内部网络栈继承了 ProxyServer 字段** — 即使 ProxyEnable=0，Rust 的 reqwest 库读取到 ProxyServer 后仍尝试走该代理
3. **Windows 网络环境（校园网/企业网）对非浏览器 HTTPS 请求做了限制**

## 建议措施

1. 关掉 Windows Defender 实时防护 → 重启 CC Switch → 测试
2. 如果恢复，将 CC Switch exe 加进 Defender 排除项
3. 如果未恢复，检查 CC Switch 设置中是否有代理配置，改为直连
4. 重置网络栈：
   ```
   netsh winsock reset
   netsh int ip reset
   ipconfig /flushdns
   ```
   然后重启

## 关键诊断技巧

- **"tauri_plugin_updater 报错"是一个隐蔽的系统级信号** — CC Switch（Tauri 框架）同时连不上 GitHub 和 DeepSeek，说明问题不在供应商，在 Windows 系统网络层面
- **WSL vs Windows 对比是快速判断工具** — WSL 能连 = 网络本身正常，问题在 Windows 侧的某个限制
- **DB 直接查询比 GUI 翻设置更快** — `providers` 表含所有供应商配置（含隐藏的 API key 前缀），`proxy_config` 表确认代理端口和开关状态
