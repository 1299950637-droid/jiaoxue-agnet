"""LangGraph state models for the course-outline multi-agent workflow."""

from typing import Any, Literal

from pydantic import BaseModel, Field


class KnowledgePoint(BaseModel):
    name: str = Field(description="知识点名称")
    description: str = Field(description="知识点说明")
    learning_objectives: list[str] = Field(default_factory=list)
    difficulty_level: Literal["easy", "medium", "hard"] = "medium"
    estimated_time_minutes: int = Field(default=30, ge=5, le=180)
    prerequisites: list[str] = Field(default_factory=list)


class Section(BaseModel):
    name: str
    description: str
    learning_objectives: list[str] = Field(default_factory=list)
    estimated_hours: float = Field(default=2.0, gt=0)
    knowledge_points: list[KnowledgePoint] = Field(default_factory=list)


class Chapter(BaseModel):
    name: str
    description: str
    learning_objectives: list[str] = Field(default_factory=list)
    estimated_hours: float = Field(default=4.0, gt=0)
    sections: list[Section] = Field(default_factory=list)


class QualityReport(BaseModel):
    passed: bool = False
    score: int = Field(default=0, ge=0, le=100)
    checks: dict[str, bool] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)


class CourseOutline(BaseModel):
    """Shared state passed between all outline graph nodes."""

    # User inputs
    course_name: str
    course_description: str
    difficulty_level: str
    target_audience: str
    total_hours: int = Field(default=32, ge=4, le=1000)
    chapter_count: int = Field(default=5, ge=1, le=20)
    knowledge_density: Literal["compact", "standard", "detailed"] = "standard"
    teaching_scenario: Literal[
        "general", "vocational", "postgraduate", "exam", "corporate"
    ] = "general"

    # Runtime data handed over by the coordinator and sub-agents
    current_stage: str = "pending"
    generation_plan: dict[str, Any] = Field(default_factory=dict)
    chapters: list[Chapter] = Field(default_factory=list)
    quality_report: QualityReport = Field(default_factory=QualityReport)
    execution_trace: list[str] = Field(default_factory=list)
    provider: str = "unknown"
    is_simulated: bool = False

