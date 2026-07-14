from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class ErrorAnalysis(BaseModel):
    error_type: str = Field(description="错误类型")
    error_analysis: str = Field(description="错误分析")
    improvement_suggestions: List[str] = Field(default_factory=list, description="改进建议")
    recommended_review_date: Optional[str] = None


class ErrorAnalysisOutput(BaseModel):
    error_type: str = Field(description="错误类型")
    error_analysis: str = Field(description="错误分析")
    improvement_suggestions: List[str] = Field(default_factory=list, description="改进建议")
    recommended_review_date: Optional[str] = None


class RecommendedQuestion(BaseModel):
    content: str = Field(description="题目内容")
    question_type: str = Field(description="题型")
    options: Optional[List[str]] = None
    correct_answer: str = Field(description="正确答案")
    explanation: str = Field(description="答案解析")
    difficulty: str = Field(description="难度级别")
    knowledge_point: str = Field(description="涉及知识点")
    reason: str = Field(description="推荐理由")


class RecommendationOutput(BaseModel):
    questions: List[RecommendedQuestion] = Field(description="推荐题目列表")


class WeakPointsAnalysis(BaseModel):
    weak_points: List[str] = Field(description="薄弱知识点")
    mistake_type_distribution: Dict[str, int] = Field(default_factory=dict, description="错误类型分布")
    learning_suggestions: List[str] = Field(default_factory=list, description="学习建议")
    overall_analysis: str = Field(description="总体分析")


class WeakPointsOutput(BaseModel):
    weak_points: List[str] = Field(description="薄弱知识点")
    mistake_type_distribution: Dict[str, int] = Field(default_factory=dict, description="错误类型分布")
    learning_suggestions: List[str] = Field(default_factory=list, description="学习建议")
    overall_analysis: str = Field(description="总体分析")