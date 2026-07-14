"""LangGraph orchestration for hierarchical course-outline generation."""

from langgraph.graph import END, START, StateGraph

from ...core.config import get_settings
from .nodes import invoke_json_agent
from .prompts import (
    CHAPTER_SYSTEM_PROMPT,
    KNOWLEDGE_SYSTEM_PROMPT,
    SECTION_SYSTEM_PROMPT,
    chapter_prompt,
    knowledge_prompt,
    section_prompt,
)
from .state import Chapter, CourseOutline, KnowledgePoint, QualityReport, Section


SCENARIO_LABELS = {
    "general": "常规教学",
    "vocational": "职业教育",
    "postgraduate": "考研备考",
    "exam": "应试强化",
    "corporate": "企业培训",
}
KNOWLEDGE_COUNTS = {"compact": 2, "standard": 4, "detailed": 6}
SECTION_COUNTS = {"compact": 2, "standard": 3, "detailed": 4}


def coordinator(state: CourseOutline) -> dict:
    """Dispatcher: convert user preferences into an explicit execution plan."""
    chapter_hours = round(state.total_hours / state.chapter_count, 1)
    plan = {
        "chapter_count": state.chapter_count,
        "section_count": SECTION_COUNTS[state.knowledge_density],
        "knowledge_count": KNOWLEDGE_COUNTS[state.knowledge_density],
        "chapter_hours": chapter_hours,
        "scenario_label": SCENARIO_LABELS[state.teaching_scenario],
    }
    return {
        "current_stage": "coordinated",
        "generation_plan": plan,
        "execution_trace": [*state.execution_trace, "coordinator"],
    }


def _fake_chapters(state: CourseOutline) -> list[Chapter]:
    hours = state.generation_plan["chapter_hours"]
    return [
        Chapter(
            name=f"第{i}章 {state.course_name}{'基础' if i == 1 else '进阶与应用'}",
            description=f"面向{state.target_audience}的{SCENARIO_LABELS[state.teaching_scenario]}内容，第{i}阶段。",
            learning_objectives=[f"掌握第{i}阶段核心概念", f"能够完成第{i}阶段典型任务"],
            estimated_hours=hours,
        )
        for i in range(1, state.chapter_count + 1)
    ]


def chapter_agent_node(state: CourseOutline) -> dict:
    if state.provider == "fake":
        chapters = _fake_chapters(state)
    else:
        payload = invoke_json_agent(
            CHAPTER_SYSTEM_PROMPT,
            chapter_prompt({**state.model_dump(), **state.generation_plan}),
        )
        chapters = [Chapter.model_validate(item) for item in payload.get("chapters", [])]
    if len(chapters) != state.chapter_count:
        raise ValueError(f"章节Agent返回{len(chapters)}章，要求{state.chapter_count}章")
    return {
        "chapters": chapters,
        "current_stage": "chapters_generated",
        "execution_trace": [*state.execution_trace, "chapter_agent"],
    }


def section_agent_node(state: CourseOutline) -> dict:
    section_count = state.generation_plan["section_count"]
    updated: list[Chapter] = []
    for chapter_index, chapter in enumerate(state.chapters, 1):
        if state.provider == "fake":
            sections = [
                Section(
                    name=f"{chapter_index}.{i} 核心主题{i}",
                    description=f"学习{chapter.name}中的第{i}个主题。",
                    learning_objectives=["理解主题原理", "能够应用主题方法"],
                    estimated_hours=round(chapter.estimated_hours / section_count, 1),
                )
                for i in range(1, section_count + 1)
            ]
        else:
            payload = invoke_json_agent(
                SECTION_SYSTEM_PROMPT,
                section_prompt(
                    {
                        "course_name": state.course_name,
                        "chapter_name": chapter.name,
                        "chapter_description": chapter.description,
                        "chapter_hours": chapter.estimated_hours,
                        "section_count": section_count,
                    }
                ),
            )
            sections = [Section.model_validate(item) for item in payload.get("sections", [])]
        chapter.sections = sections
        updated.append(chapter)
    return {
        "chapters": updated,
        "current_stage": "sections_generated",
        "execution_trace": [*state.execution_trace, "section_agent"],
    }


def knowledge_agent_node(state: CourseOutline) -> dict:
    knowledge_count = state.generation_plan["knowledge_count"]
    updated: list[Chapter] = []
    for chapter_index, chapter in enumerate(state.chapters, 1):
        for section_index, section in enumerate(chapter.sections, 1):
            if state.provider == "fake":
                points = [
                    KnowledgePoint(
                        name=f"知识点 {chapter_index}.{section_index}.{i}",
                        description=f"{section.name}的第{i}个可教学知识单元。",
                        learning_objectives=["能够解释概念", "能够完成对应练习"],
                        difficulty_level=("easy" if i == 1 else "medium" if i < knowledge_count else "hard"),
                        estimated_time_minutes=max(15, round(section.estimated_hours * 60 / knowledge_count)),
                        prerequisites=[] if i == 1 else [f"知识点 {chapter_index}.{section_index}.{i-1}"],
                    )
                    for i in range(1, knowledge_count + 1)
                ]
            else:
                payload = invoke_json_agent(
                    KNOWLEDGE_SYSTEM_PROMPT,
                    knowledge_prompt(
                        {
                            "course_name": state.course_name,
                            "chapter_name": chapter.name,
                            "section_name": section.name,
                            "target_audience": state.target_audience,
                            "difficulty_level": state.difficulty_level,
                            "knowledge_count": knowledge_count,
                        }
                    ),
                )
                points = [
                    KnowledgePoint.model_validate(item)
                    for item in payload.get("knowledge_points", [])
                ]
            section.knowledge_points = points
        updated.append(chapter)
    return {
        "chapters": updated,
        "current_stage": "knowledge_generated",
        "execution_trace": [*state.execution_trace, "knowledge_agent"],
    }


def quality_agent_node(state: CourseOutline) -> dict:
    """Deterministic quality gate after all generative sub-agents finish."""
    plan = state.generation_plan
    chapter_ok = len(state.chapters) == state.chapter_count
    section_ok = all(len(chapter.sections) >= plan["section_count"] for chapter in state.chapters)
    knowledge_ok = all(
        len(section.knowledge_points) >= plan["knowledge_count"]
        for chapter in state.chapters
        for section in chapter.sections
    )
    objectives_ok = all(
        chapter.learning_objectives and all(section.learning_objectives for section in chapter.sections)
        for chapter in state.chapters
    )
    checks = {
        "chapter_count": chapter_ok,
        "section_coverage": section_ok,
        "knowledge_coverage": knowledge_ok,
        "learning_objectives": objectives_ok,
    }
    warnings = [name for name, passed in checks.items() if not passed]
    score = round(sum(checks.values()) / len(checks) * 100)
    return {
        "quality_report": QualityReport(
            passed=all(checks.values()), score=score, checks=checks, warnings=warnings
        ),
        "current_stage": "completed",
        "execution_trace": [*state.execution_trace, "quality_agent"],
    }


def create_outline_agent():
    graph = StateGraph(CourseOutline)
    graph.add_node("coordinator", coordinator)
    graph.add_node("chapter_agent", chapter_agent_node)
    graph.add_node("section_agent", section_agent_node)
    graph.add_node("knowledge_agent", knowledge_agent_node)
    graph.add_node("quality_agent", quality_agent_node)
    graph.add_edge(START, "coordinator")
    graph.add_edge("coordinator", "chapter_agent")
    graph.add_edge("chapter_agent", "section_agent")
    graph.add_edge("section_agent", "knowledge_agent")
    graph.add_edge("knowledge_agent", "quality_agent")
    graph.add_edge("quality_agent", END)
    return graph.compile()


_outline_graph = create_outline_agent()


def run_outline_graph(payload: dict, *, force_fake: bool = False) -> dict:
    settings = get_settings()
    provider = "fake" if force_fake or settings.llm_provider == "fake" else settings.llm_provider
    initial = {**payload, "provider": provider, "is_simulated": provider == "fake"}
    result = _outline_graph.invoke(initial)
    return CourseOutline.model_validate(result).model_dump()

