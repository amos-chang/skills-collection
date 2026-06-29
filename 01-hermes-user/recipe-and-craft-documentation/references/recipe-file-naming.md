# 配方卡文件命名规范

## 问题

WSL (Linux) 和 Windows (NTFS) 之间的中文文件名编码不兼容，导致：
- 通过 WSL terminal 写入的中文文件名会被 Windows 显示为乱码
- 通过 `hermes_tools.write_file()` 写入的中文文件在 WSL 侧不可见
- `cat`, `ls`, `head` 等工具对中文文件名行为不一致

## 规范

**所有配方卡文件一律使用纯英文/ASCII 文件名，中文含义写在文件第一行 Markdown 标题中。**

### 命名模式

```
recipe-<字母编号>-<英文关键词>.md
```

### 规则

| 元素 | 规则 | 示例 |
|------|------|------|
| 前缀 | `recipe-` | recipe- |
| 编号 | 单个大写英文字母 | A, B, C, D |
| 分隔符 | 连字符 `-` | - |
| 关键词 | 英文，小写，连字符连接 | fresh-pear, canned-pear, apple |
| 后缀 | `.md` | .md |
| 完整 | | recipe-A-fresh-pear.md |

### 文件首行

```markdown
# A. 韩式炸鸡 · 鲜梨正统路线
```

编号必须与文件名中的字母一致，方便交叉引用。

### 交叉引用

在对话/技能中引用配方卡时，使用**字母编号**而非文件名：

- ✅ "切方案B"、"方案A的细节"
- ❌ "切 recipe-B-canned-pear"（太难记）
