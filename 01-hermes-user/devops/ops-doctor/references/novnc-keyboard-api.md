# noVNC Keyboard API (SolusVM Console)

SolusVM 的 HTML5 VNC Client 使用 noVNC 的 canvas 渲染，需要通过 RFB 对象的 JavaScript API 发送键盘事件。

## VNC 连接流程

```
面板 → remote.php → 点击 "HTML5 VNC Client SSL" → nvnc.php?ssl=1
```

nvnc.php 页面会自动弹出新窗口。发现弹窗被禁时，直接导航到该 URL。

## RFB 对象

noVNC 加载后，`rfb` 全局变量可在控制台访问。

### 发送单个按键

```javascript
rfb.sendKey(keysym, down_flag);
// down_flag: 1 = press, 0 = release
```

常用 keysym 值：
| 按键 | Keysym (十六进制) | Keysym (十进制) |
|------|-------------------|-----------------|
| Enter | 0xFF0D | 65307 |
| Ctrl | 0xFE03 | 65027 |
| Shift | 0xFFE1 | 65505 |
| Insert | 0xFF63 | 65379 |
| Tab | 0xFF09 | 65289 |
| Backspace | 0xFF08 | 65288 |
| Escape | 0xFF1B | 65275 |
| Delete | 0xFFFF | 65535 |

ASCII 字符直接用 ASCII 码：
| 'r' | 0x0072 | 114 |
| 'o' | 0x006F | 111 |
| 't' | 0x0074 | 116 |

### 输入文本函数

```javascript
function typeCharacter(keySym) {
    rfb.sendKey(keySym, 1);  // press
    rfb.sendKey(keySym, 0);  // release
}

function typeString(str, charDelay) {
    charDelay = charDelay || 200;  // 毫秒，推荐 >= 200
    for (var i = 0; i < str.length; i++) {
        (function(idx, ch) {
            setTimeout(function() {
                rfb.sendKey(ch.charCodeAt(0), 1);
                setTimeout(function() {
                    rfb.sendKey(ch.charCodeAt(0), 0);
                }, 50);
            }, idx * charDelay);
        })(i, str[i]);
    }
    // Enter 键
    var totalTime = str.length * charDelay;
    setTimeout(function() {
        rfb.sendKey(0xFF0D, 1);
        setTimeout(function() { rfb.sendKey(0xFF0D, 0); }, 100);
    }, totalTime + 300);
}
```

### Ctrl+C (中断当前命令)

```javascript
rfb.sendKey(0xFE03, 1);  // Ctrl press
rfb.sendKey(0x0043, 1);  // C
rfb.sendKey(0x0043, 0);
rfb.sendKey(0xFE03, 0);  // Ctrl release
```

### 粘贴文本到终端

```javascript
// 1. 放入 VNC 剪贴板
rfb.clipboardPasteFrom("要粘贴的命令");

// 2. 在终端中粘贴 (Shift + Insert)
rfb.sendKey(0xFFE1, 1);  // Shift press
rfb.sendKey(0xFF63, 1);  // Insert press
rfb.sendKey(0xFF63, 0);  // Insert release
rfb.sendKey(0xFFE1, 0);  // Shift release
```

## 已知问题

### 1. Canvas 失焦问题

如果 canvas 失焦，键盘事件不会被 noVNC 捕获。修复：

```javascript
document.getElementById('noVNC_canvas').focus();
document.getElementById('noVNC_canvas').click();
```

### 2. 快速输入丢失

`sendKey()` 以 60ms 间隔连续调用时，约 30-50% 的按键会丢失。
- 推荐字符间隔 >= 200ms
- 整个命令的字符数越多，丢键风险越高
- 长命令（超过 20 个字符）不推荐逐键输入

### 3. 复杂命令不可靠

以下操作在 VNC canvas 中非常不可靠：
- heredoc 多行输入（cat > file << EOF）
- 管道链（bash <(curl ...)）
- 包含引号嵌套的命令
- 大量特殊字符的 JSON 内联

**推荐替代：clipboardPasteFrom + Shift+Insert，或通过 Rescue 模式 SSH 操作**

### 4. 无法读取输出

noVNC 渲染在 canvas 上，无法解析终端输出文本。以下模型无法读取输出：
- 纯文本模型（如 deepseek-v4-flash，不支持 vision）
- 即使有 vision，像素级 OCR 也不可靠

**因此 VNC 适合：** 简单的单行命令，你已知预期的结果。
**VNC 不适合：** 需要回读输出来决定下一步的场景。

## 最佳实践

1. 能用 Rescue SSH 就别用 VNC
2. 必须用 VNC 时：极慢速（>=300ms 字符间隔）+ 短命令（<=30个字符）
3. 长命令用 clipboardPasteFrom + Shift+Insert
4. 先发 Ctrl+C 清空缓冲区，再输新命令
