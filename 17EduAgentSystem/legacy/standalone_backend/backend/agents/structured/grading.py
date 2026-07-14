from pydantic import BaseModel, Field
from typing import List, Optional


class GradingResultItem(BaseModel):
    question_id: str = Field(description="题目ID")
    is_correct: bool = Field(description="是否正确")
    earned_score: int = Field(description="得分")
    feedback: str = Field(description="评语")
    error_analysis: str = Field(description="错误分析")


class GradingOutput(BaseModel):
    results: List[GradingResultItem] = Field(description="批改结果列表")


class SubjectiveGradingOutput(BaseModel):
    earned_score: int = Field(description="得分")
    feedback: str = Field(description="评语")
    error_analysis: str = Field(description="错误分析")
    improvement_suggestions: List[str] = Field(default_factory=list, description="改进建议")


class OverallCommentOutput(BaseModel):
    grade: str = Field(description="等级：A/B/C/D/E")
    overall_comment: str = Field(description="总体评语")
    improvement_suggestions: List[str] = Field(default_factory=list, description="改进建议")