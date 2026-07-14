"""Compatibility exports; canonical outline schemas live in state.py."""

from .state import Chapter, CourseOutline, KnowledgePoint, QualityReport, Section

Outline = CourseOutline

__all__ = [
    "Chapter",
    "CourseOutline",
    "KnowledgePoint",
    "Outline",
    "QualityReport",
    "Section",
]
 
