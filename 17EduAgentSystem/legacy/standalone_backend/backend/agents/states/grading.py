from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class GradingQuestion(BaseModel):
    question_id: str = Field(description="题目ID")
    content: str = Field(description="题目内容")
    question_type: str = Field(description="题型：choice/judge/fill/multiple/essay")
    correct_answer: str = Field(description="正确答案")
    score: int = Field(description="分值")


class StudentAnswer(BaseModel):
    question_id: str = Field(description="题目ID")
    student_answer: str = Field(description="学生答案")
    is_correct: Optional[bool] = None
    earned_score: Optional[int] = None
    feedback: Optional[str] = None
    error_analysis: Optional[str] = None


class GradingResult(BaseModel):
    result_id: str = Field(description="批改结果ID")
    student_id: str = Field(description="学生ID")
    student_name: str = Field(description="学生姓名")
    subject: str = Field(description="学科")
    chapter: str = Field(description="章节")
    total_score: int = Field(description="总分")
    earned_score: int = Field(description="得分")
    score_rate: float = Field(description="得分率")
    answers: List[StudentAnswer] = Field(default_factory=list, description="答题详情")
    grade: str = Field(description="等级：A/B/C/D/E")
    overall_comment: str = Field(default_factory="", description="总体评语")
    improvement_suggestions: List[str] = Field(default_factory=list, description="改进建议")
    status: str = Field(default="grading", description="状态：grading/completed")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())