# Windows Audio — VB-Audio Virtual Cable Hijack Diagnosis

## 场景

用户麦克风突然不工作，语音输入无响应，但系统录制选项卡中能看到真实麦克风（Realtek）有信号波动。

## 根因

**VB-Audio Virtual Cable** 虚拟音频驱动占用/劫持了音频通道。该驱动通常由以下软件安装：
- OBS Studio（虚拟音频输出功能）
- Voicemeeter（Banana / Potato）
- 音频路由工具
- 声卡机架效果器

## 实际排障记录（2026.6.23）

### 初始发现

检查系统中音频端点设备：

```
Get-PnpDevice -Class AudioEndpoint | Format-Table FriendlyName, Status -AutoSize
```

发现以下设备状态均为 `OK`：

| 设备 | 状态 | 说明 |
|------|------|------|
| CABLE Output (VB-Audio Virtual Cable) | OK | 问题设备 — 虚拟输出 |
| CABLE Input (VB-Audio Virtual Cable) | OK | 问题设备 — 虚拟输入 |
| CABLE In 16ch (VB-Audio Virtual Cable) | OK | 问题设备 — 16通道扩展 |
| 麦克风 (Realtek(R) Audio) | OK | 真实设备 — 被劫持 |

### 修复

以管理员身份运行：

```powershell
Get-PnpDevice -FriendlyName "*CABLE*" | Where Status -eq OK | Disable-PnpDevice -Confirm:$false
```

### 验证

```powershell
Get-PnpDevice -FriendlyName "*CABLE*" | Format-Table FriendlyName, Status -AutoSize
```

输出应显示所有 CABLE 设备状态为 `Error` 或 `Unknown`（已禁用）。

## 注意事项

1. **管理员权限**：`Disable-PnpDevice` 需要管理员权限。无权限时用 UAC 提权：
   ```powershell
   Start-Process powershell -Verb RunAs -ArgumentList '-NoExit -Command "Get-PnpDevice -FriendlyName ''*CABLE*'' | Where Status -eq OK | Disable-PnpDevice -Confirm:$false"'
   ```
   注意 UAC 弹窗需要用户手动确认。

2. **无需重启**：禁用后即时生效，Realtek 麦克风自动成为默认录制设备。如果仍不正常，可重启音频服务或重启系统。

3. **恢复方法**：OBS 等软件需要虚拟音频时重新启用：
   ```powershell
   Get-PnpDevice -FriendlyName "*CABLE*" | Where Status -ne OK | Enable-PnpDevice -Confirm:$false
   ```

4. **CABLE In 16ch**：并非所有版本都有此设备，没有就跳过。

## 非管理员替代方案

如果无法获取管理员权限，只能通过 GUI 手动操作：
1. `Win+R` → `mmsys.cpl` → 录制选项卡
2. 右键 CABLE 设备 → 禁用
3. 右键 Realtek 麦克风 → 设为默认设备
