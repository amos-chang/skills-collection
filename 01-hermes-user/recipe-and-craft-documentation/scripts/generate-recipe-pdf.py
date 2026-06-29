#!/usr/bin/env python3
"""
Generate a print-friendly Chinese recipe PDF from a markdown recipe card.
Uses Microsoft YaHei (Windows system font) for CJK characters.
Output: C:\\Users\\<user>\\Desktop\\<recipe-name>.pdf

Usage:
  python generate-recipe-pdf.py <markdown_file>

Requirements:
  pip install fpdf2
  Windows (uses msyh.ttc from C:\\Windows\\Fonts)

Structure expected in markdown:
  # [title]          → PDF cover title
  ## 一/二/三        → sections become labelled pages
  | table |          → ingredient tables
  ## 五、迭代记录    → iteration log table
"""

import os, sys, re

DESKTOP = os.path.expandvars(r"C:\Users\%USERNAME%\Desktop")
FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
OUTPUT = None  # set after parsing input

def parse_markdown(path):
    """Extract title and sections from a recipe markdown."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    lines = content.split("\n")

    title = ""
    sections = []
    current_section = None
    current_body = []

    for line in lines:
        h1 = re.match(r"^# (.*)", line)
        h2 = re.match(r"^## (.*)", line)
        h3 = re.match(r"^### (.*)", line)

        if h1 and not h2:
            title = h1.group(1).strip()
            continue
        if h2 or h3:
            if current_section:
                sections.append({"heading": current_section, "body": "\n".join(current_body).strip()})
            current_section = (h2 or h3).group(1).strip()
            current_body = []
        else:
            current_body.append(line)

    if current_section:
        sections.append({"heading": current_section, "body": "\n".join(current_body).strip()})

    return title, sections


def generate_pdf(title, sections, output_path):
    """Render recipe markdown to PDF."""
    from fpdf import FPDF

    class RPDF(FPDF):
        def header(self):
            if self.page_no() > 1:
                self.set_font("YaHei", "", 9)
                self.set_text_color(120, 120, 120)
                self.cell(0, 8, "Hermes Agent (Nous Research)", align="C")
                self.ln(12)
        def footer(self):
            self.set_y(-15)
            self.set_font("YaHei", "", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, str(self.page_no()), align="C")
        def sec_title(self, t):
            self.set_font("YaHei", "", 16)
            self.set_text_color(200, 50, 50)
            self.cell(0, 12, t, new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(200, 50, 50)
            self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
            self.ln(6)
        def sub_t(self, t):
            self.set_font("YaHei", "", 13)
            self.set_text_color(60, 60, 60)
            self.cell(0, 10, t, new_x="LMARGIN", new_y="NEXT")
            self.ln(2)
        def body(self, txt):
            self.set_font("YaHei", "", 11)
            self.set_text_color(30, 30, 30)
            self.multi_cell(0, 7, txt)
            self.ln(2)
        def highlight_box(self, txt, r=220, g=240, b=220):
            self.set_fill_color(r, g, b)
            self.set_font("YaHei", "", 10)
            self.set_text_color(40, 40, 40)
            self.multi_cell(0, 6.5, txt, fill=True)
            self.ln(3)

    pdf = RPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_font("YaHei", "", FONT_PATH, uni=True)

    # Cover page
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("YaHei", "", 28)
    pdf.set_text_color(200, 50, 50)
    pdf.cell(0, 15, title, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("YaHei", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "配方优化 · 最终版", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_draw_color(200, 50, 50)
    pdf.line(60, pdf.get_y(), pdf.w - 60, pdf.get_y())
    pdf.ln(20)
    pdf.set_font("YaHei", "", 10)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 7, "Created by Hermes Agent (Nous Research)", align="C",
             new_x="LMARGIN", new_y="NEXT")

    # Content pages
    for sec in sections:
        if not sec["heading"] and not sec["body"]:
            continue
        pdf.add_page()
        pdf.sec_title(sec["heading"])
        pdf.body(sec["body"])

    pdf.output(output_path)
    return os.path.getsize(output_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate-recipe-pdf.py <recipe.md>")
        sys.exit(1)

    md_path = sys.argv[1]
    title, sections = parse_markdown(md_path)
    base = os.path.splitext(os.path.basename(md_path))[0]
    out_path = os.path.join(DESKTOP, f"{base}.pdf")

    print(f"Title: {title}")
    print(f"Sections: {len(sections)}")
    size = generate_pdf(title, sections, out_path)
    print(f"PDF: {out_path} ({size/1024:.1f} KB)")
