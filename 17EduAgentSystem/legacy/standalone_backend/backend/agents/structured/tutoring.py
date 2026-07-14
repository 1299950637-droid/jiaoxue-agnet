from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class DiagnosticQuestion(BaseModel):
    content: str = Field(description="题目内容")
    options: Optional[List[str]] = None
    correct_answer: str = Field(description="正确答案")
    difficulty: str = Field(description="难度级别")
    knowledge_point: str = Field(description="涉及知识点")


class DiagnosticOutput(BaseModel):
    questions: List[DiagnosticQuestion] = Field(description="诊断题目列表")


class AnalysisResult(BaseModel):
    weak_points: List[str] = Field(description="薄弱知识点")
    mastery_summary: Dict[str, List[str]] = Field(default_factory=dict, description="掌握程度汇总")
    tutoring_goals: List[str] = Field(default_factory=list, description="辅导目标")
    tutoring_strategy: str = Field(description="辅导策略")
    recommended_sessions: List[Dict[str, Any]] = Field(default_factory=list, description="推荐辅导环节")


class AnalysisOutput(BaseModel):
    weak_points: List[str] = Field(description="薄弱知识点")
    mastery_summary: Dict[str, List[str]] = Field(default_factory=dict, description="掌握程度汇总")
    tutoring_goals: List[str] = Field(default_factory=list, description="辅导目标")
    tutoring_strategy: str = Field(description="辅导策略")
    recommended_sessions: List[Dict[str, Any]] = Field(default_factory=list, description="推荐辅导环节")


class PracticeQuestion(BaseModel):
    content: str = Field(description="练习题内容")
    options: Optional[List[str]] = None
    answer: str = Field(description="答案")
    explanation: str = Field(description="答案解析")


class TutoringOutput(BaseModel):
    explanation: str = Field(description="讲解内容")
    examples: List[str] = Field(default_factory=list, description="示例")
    practice_question: PracticeQuestion = Field(description="练习题")
    key_points: List[str] = Field(default_factory=list, description="要点")
    next_step: str = Field(description="下一步建议")


class FeedbackOutput(BaseModel):
    is_correct: bool = Field(description="是否正确")
    feedback: str = Field(description="反馈内容")
    error_analysis: str = Field(description="错误分析")
    suggestion: str = Field(description="改进建议")
    further_practice: str = Field(description="进一步练习建议")