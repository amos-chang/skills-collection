# 复杂中文 PDF 生成模式（手写 Python 脚本）

## 适用场景

当配方卡需要包含以下任意一项时，Markdown→PDF 的通用转换器不够用：
- 多列对比表（3列+，如苹果vs梨vs罐头梨）
- 高亮框/强调色块
- 四象限决策矩阵
- 封面含版本号+论文引用
- 多页面布局复杂

## 推荐做法：手写 Python 生成 PDF

## 前置条件

```bash
# Windows Python 环境安装 fpdf2
pip install fpdf2
```

## 字体

使用 Windows 系统自带的微软雅黑：
```python
FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"  # 微软雅黑
# 或者
FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"  # 黑体（更细的笔画）
```

注册字体：
```python
p.add_font('YH', '', FONT_PATH)
# 注意：fpdf2 v2.5.1+ 已废弃 uni=True 参数
```

## 核心类结构

```python
from fpdf import FPDF

class P(FPDF):
    def header(self):
        # 从第2页开始标注页眉
        if self.page_no() > 1:
            self.set_font('YH', '', 8)
            self.set_text_color(140,140,140)
            self.cell(0, 7, '文档标题', align='C')
            self.ln(10)
    def footer(self):
        self.set_y(-15)
        self.set_font('YH', '', 8)
        self.set_text_color(150,150,150)
        self.cell(0, 10, str(self.page_no()), align='C')
    def st(self, t):  # section title (large, red)
        self.set_font('YH', '', 16)
        self.set_text_color(200, 50, 50)
        self.cell(0, 12, t, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(200, 50, 50)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(6)
    def sb(self, t):  # sub heading
        self.set_font('YH', '', 13)
        self.set_text_color(60, 60, 60)
        self.cell(0, 10, t, new_x="LMARGIN", new_y="NEXT"); self.ln(2)
    def bd(self, txt):  # body text
        self.set_font('YH', '', 11)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 7, txt); self.ln(2)
    def tb2(self, rows):  # 2-column table
        cw = (self.w - self.l_margin - self.r_margin) / 2.5
        for a, b in rows:
            self.set_font('YH', '', 11)
            self.set_text_color(80, 50, 30)
            self.cell(cw, 7, a)
            self.set_font('YH', '', 11)
            self.set_text_color(30, 30, 30)
            self.multi_cell(0, 7, b); self.ln(1)
    def hl(self, txt):  # highlight box
        self.set_fill_color(220, 240, 220)
        self.set_font('YH', '', 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6.5, txt, fill=True); self.ln(3)
```

## 典型输出流程

```python
p = P()
p.set_auto_page_break(auto=True, margin=20)
p.add_font('YH', '', FONT_PATH)

# 封面
p.add_page()
p.set_font('YH', '', 28)
p.set_text_color(200, 50, 50)
p.cell(0, 15, '标题', align='C', new_x="LMARGIN", new_y="NEXT")
p.set_font('YH', '', 10)
p.set_text_color(150, 150, 150)
p.cell(0, 7, 'Created by Hermes Agent (Nous Research)', align='C', new_x="LMARGIN", new_y="NEXT")

# 内容页
p.add_page()
p.st('章节标题')
p.sb('小标题')
p.tb2([('原料','用量'),('A','100g')])
p.bd('操作说明...')
p.hl('⚠️ 注意事项')

p.output(output_path)
```

## 已知问题

1. **字体不适用于所有操作系统：** msyh.ttc 是 Windows 独占。macOS 上需用 PingFang.ttc，Linux 上需用 NotoSansCJK
2. **多列表格的 cell 换行：** fpdf2 的 cell() 不支持自动换行，多列文本需用 multi_cell() 手动控制 xy 坐标
3. **页面底部内容超出：** 使用 set_auto_page_break(auto=True, margin=20) 自动分页
4. **写入后验证：** 用 os.path.getsize() 确认文件非 0 字节
