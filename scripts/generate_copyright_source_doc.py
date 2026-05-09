from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT = Path("/Users/lh/code/tongpingguidaojiqiren")
TXT_OUT = ROOT / "软著源码整理版_UTF8.txt"
DOCX_OUT = ROOT / "瞳骋轨道机器人远程诊断与维护管理系统_软著源码整理版.docx"


@dataclass
class SourceEntry:
    path: str
    lines: list[str]
    note: str = ""


CORE_FILES = [
    ".dockerignore",
    ".gitignore",
    "docker-compose.yml",
    "backend/.dockerignore",
    "backend/Dockerfile",
    "backend/requirements.txt",
    "backend/app/__init__.py",
    "backend/app/main.py",
    "backend/app/core/config.py",
    "backend/app/core/db.py",
    "backend/app/core/security.py",
    "backend/app/api/deps.py",
    "backend/app/api/auth.py",
    "backend/app/api/overview.py",
    "backend/app/api/robots.py",
    "backend/app/api/alerts.py",
    "backend/app/api/commands.py",
    "backend/app/api/maintenance.py",
    "backend/app/api/router.py",
    "backend/app/models/__init__.py",
    "backend/app/models/user.py",
    "backend/app/models/robot.py",
    "backend/app/models/status_log.py",
    "backend/app/models/alert.py",
    "backend/app/models/command.py",
    "backend/app/models/maintenance.py",
    "backend/app/schemas/common.py",
    "backend/app/services/seed.py",
    "frontend/.dockerignore",
    "frontend/Dockerfile",
    "frontend/index.html",
    "frontend/nginx/default.conf",
    "frontend/package.json",
    "frontend/src/main.tsx",
    "frontend/src/App.tsx",
    "frontend/src/components/ErrorBoundary.tsx",
    "frontend/src/pages/LoginPage.tsx",
    "frontend/src/pages/DashboardPage.tsx",
    "frontend/src/pages/RobotsPage.tsx",
    "frontend/src/pages/AlertsPage.tsx",
    "frontend/src/pages/CommandsPage.tsx",
    "frontend/src/pages/MaintenancePage.tsx",
    "frontend/src/services/api.ts",
    "frontend/src/store/auth.ts",
    "frontend/src/utils/validators.ts",
    "frontend/src/styles.css",
    "frontend/tsconfig.json",
    "frontend/tsconfig.node.json",
    "frontend/vite.config.d.ts",
    "frontend/vite.config.js",
    "frontend/vite.config.ts",
]


SUPPLEMENTAL_PARTIALS = [
    ("frontend/package-lock.json", 1300, "前端构建依赖锁定清单节选"),
]


def add_page_number(section) -> None:
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def load_entries() -> list[SourceEntry]:
    entries: list[SourceEntry] = []

    for rel in CORE_FILES:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        entries.append(SourceEntry(path=rel, lines=text.splitlines()))

    for rel, limit, note in SUPPLEMENTAL_PARTIALS:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8").splitlines()[:limit]
        entries.append(SourceEntry(path=rel, lines=text, note=note))

    return entries


def build_txt(entries: list[SourceEntry]) -> int:
    parts: list[str] = []
    total_code_lines = 0

    parts.append("瞳骋轨道机器人远程诊断与维护管理系统 软著源码整理版")
    parts.append("说明：本文件为 UTF-8 编码源码汇编版本，不含代码行号。")
    parts.append("")

    for index, entry in enumerate(entries, start=1):
        total_code_lines += len(entry.lines)
        parts.append(f"第 {index} 个文件：{entry.path}")
        if entry.note:
            parts.append(f"附注：{entry.note}")
        parts.append("文件开始")
        parts.extend(entry.lines)
        parts.append("文件结束")
        parts.append("")

    TXT_OUT.write_text("\n".join(parts), encoding="utf-8")
    return total_code_lines


def set_run_font(run, name: str, size: int, bold: bool = False) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold


def build_docx(entries: list[SourceEntry], total_code_lines: int) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.1)
    section.right_margin = Cm(2.1)
    add_page_number(section)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(10.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("瞳骋轨道机器人远程诊断与维护管理系统\n软著源码整理版")
    set_run_font(run, "黑体", 18, bold=True)
    title.paragraph_format.space_after = Pt(18)

    intro = [
        "版本说明：根据当前项目源码整理生成。",
        "排版说明：不带代码行号，按 Word 自然分页输出。",
        f"源码统计：本次汇编共计 {len(entries)} 个文件，代码总行数 {total_code_lines} 行。",
        "结构说明：先列源码目录，再按文件顺序附源码正文。",
    ]
    for item in intro:
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.space_after = Pt(4)
        p.add_run(item)

    doc.add_paragraph("")
    h1 = doc.add_paragraph()
    h1_run = h1.add_run("一、源码目录")
    set_run_font(h1_run, "黑体", 14, bold=True)
    h1.paragraph_format.space_after = Pt(8)

    for idx, entry in enumerate(entries, start=1):
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.left_indent = Cm(0.5)
        text = f"{idx}. {entry.path}（{len(entry.lines)} 行）"
        if entry.note:
            text += f" - {entry.note}"
        p.add_run(text)

    h2 = doc.add_paragraph()
    h2_run = h2.add_run("二、源码正文")
    set_run_font(h2_run, "黑体", 14, bold=True)
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(8)

    code_style = doc.styles.add_style("CodeBlock", 1)
    code_style.font.name = "Courier New"
    code_style._element.rPr.rFonts.set(qn("w:eastAsia"), "等宽更纱黑体 SC")
    code_style.font.size = Pt(8.5)

    for index, entry in enumerate(entries, start=1):
        title_p = doc.add_paragraph()
        title_p.paragraph_format.space_before = Pt(10)
        title_p.paragraph_format.space_after = Pt(4)
        title_run = title_p.add_run(f"文件 {index}：{entry.path}")
        set_run_font(title_run, "黑体", 11, bold=True)

        if entry.note:
            note_p = doc.add_paragraph(style="Normal")
            note_p.paragraph_format.space_after = Pt(4)
            note_run = note_p.add_run(f"说明：{entry.note}")
            set_run_font(note_run, "宋体", 9)

        border_p = doc.add_paragraph(style="Normal")
        border_run = border_p.add_run("-" * 88)
        set_run_font(border_run, "Courier New", 8)
        border_p.paragraph_format.space_after = Pt(1)

        for line in entry.lines:
            p = doc.add_paragraph(style="CodeBlock")
            p.paragraph_format.line_spacing = 1
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.left_indent = Cm(0.2)
            text = line if line else " "
            run = p.add_run(text)
            run.font.name = "Courier New"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "等宽更纱黑体 SC")
            run.font.size = Pt(8.5)

        tail_p = doc.add_paragraph(style="Normal")
        tail_run = tail_p.add_run("-" * 88)
        set_run_font(tail_run, "Courier New", 8)
        tail_p.paragraph_format.space_after = Pt(3)

    doc.save(DOCX_OUT)


def main() -> None:
    entries = load_entries()
    total_code_lines = build_txt(entries)
    build_docx(entries, total_code_lines)
    print(f"TXT_OUT={TXT_OUT}")
    print(f"DOCX_OUT={DOCX_OUT}")
    print(f"TOTAL_FILES={len(entries)}")
    print(f"TOTAL_CODE_LINES={total_code_lines}")


if __name__ == "__main__":
    main()
