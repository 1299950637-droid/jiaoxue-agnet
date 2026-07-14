"""JSON, Excel and Word exporters for course outlines."""

import io
import json
from typing import Callable


def export_json(outline: dict) -> tuple[bytes, str, str]:
    content = json.dumps(outline, ensure_ascii=False, indent=2).encode("utf-8")
    return content, "application/json; charset=utf-8", "json"


def export_excel(outline: dict) -> tuple[bytes, str, str]:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
    except ImportError as exc:
        raise RuntimeError("缺少 Excel 导出依赖，请执行 pip install openpyxl") from exc

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "课程大纲"
    headers = ["章节", "小节", "知识点", "难度", "预计分钟", "学习目标", "前置知识"]
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2563EB")
        cell.alignment = Alignment(horizontal="center")
    for chapter in outline.get("chapters", []):
        for section in chapter.get("sections", []):
            for point in section.get("knowledge_points", []):
                sheet.append(
                    [
                        chapter.get("name", ""),
                        section.get("name", ""),
                        point.get("name", ""),
                        point.get("difficulty_level", ""),
                        point.get("estimated_time_minutes", ""),
                        "；".join(point.get("learning_objectives", [])),
                        "；".join(point.get("prerequisites", [])),
                    ]
                )
    for column, width in {"A": 28, "B": 28, "C": 28, "D": 12, "E": 12, "F": 42, "G": 32}.items():
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A2"
    buffer = io.BytesIO()
    workbook.save(buffer)
    return (
        buffer.getvalue(),
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "xlsx",
    )


def export_word(outline: dict) -> tuple[bytes, str, str]:
    try:
        from docx import Document
        from docx.shared import Pt
    except ImportError as exc:
        raise RuntimeError("缺少 Word 导出依赖，请执行 pip install python-docx") from exc

    document = Document()
    document.add_heading(outline.get("course_name", "课程大纲"), 0)
    document.add_paragraph(outline.get("course_description", ""))
    document.add_paragraph(
        f"难度：{outline.get('difficulty_level', '')}　受众：{outline.get('target_audience', '')}　总学时：{outline.get('total_hours', '')}"
    )
    for chapter_index, chapter in enumerate(outline.get("chapters", []), 1):
        document.add_heading(f"第{chapter_index}章 {chapter.get('name', '')}", level=1)
        document.add_paragraph(chapter.get("description", ""))
        for objective in chapter.get("learning_objectives", []):
            document.add_paragraph(objective, style="List Bullet")
        for section_index, section in enumerate(chapter.get("sections", []), 1):
            document.add_heading(
                f"{chapter_index}.{section_index} {section.get('name', '')}", level=2
            )
            document.add_paragraph(section.get("description", ""))
            for point in section.get("knowledge_points", []):
                paragraph = document.add_paragraph(style="List Bullet")
                run = paragraph.add_run(point.get("name", ""))
                run.bold = True
                paragraph.add_run(
                    f"（{point.get('difficulty_level', 'medium')}，{point.get('estimated_time_minutes', 30)}分钟）"
                )
                document.add_paragraph(point.get("description", ""))
    styles = document.styles
    styles["Normal"].font.name = "Microsoft YaHei"
    styles["Normal"].font.size = Pt(10.5)
    buffer = io.BytesIO()
    document.save(buffer)
    return (
        buffer.getvalue(),
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "docx",
    )


EXPORTERS: dict[str, Callable[[dict], tuple[bytes, str, str]]] = {
    "json": export_json,
    "xlsx": export_excel,
    "docx": export_word,
}


def export_outline(outline: dict, export_format: str) -> tuple[bytes, str, str]:
    try:
        exporter = EXPORTERS[export_format.lower()]
    except KeyError as exc:
        raise ValueError("仅支持 json、xlsx、docx 三种导出格式") from exc
    return exporter(outline)

