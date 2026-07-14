from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class MistakeRecord(BaseModel):
    mistake_id: str = Field(description="错题ID")
    question_id: str = Field(description="题目ID")
    question_content: str = Field(description="题目内容")
    question_type: str = Field(description="题型")
    correct_answer: str = Field(description="正确答案")
    student_answer: str = Field(description="学生答案")
    error_analysis: str = Field(description="错误分析")
    knowledge_point: str = Field(description="涉及知识点")
    subject: str = Field(description="学科")
    chapter: str = Field(description="章节")
    mistake_count: int = Field(default=1, description="错误次数")
    last_mistake_date: str = Field(default_factory=lambda: datetime.now().isoformat())
    mastered: bool = Field(default=False, description="是否已掌握")
    recommended_review_date: Optional[str] = None


class RecommendedQuestion(BaseModel):
    question_id: str = Field(description="推荐题目ID")
    content: str = Field(description="题目内容")
    question_type: str = Field(description="题型")
    options: Optional[List[str]] = None
    correct_answer: str = Field(description="正确答案")
    explanation: str = Field(description="答案解析")
    difficulty: str = Field(description="难度级别")
    knowledge_point: str = Field(description="涉及知识点")
    reason: str = Field(description="推荐理由")


class MistakeBook(BaseModel):
    book_id: str = Field(description="错题本ID")
    student_id: str = Field(description="学生ID")
    student_name: str = Field(description="学生姓名")
    mistakes: List[MistakeRecord] = Field(default_factory=list, description="错题列表")
    recommended_questions: List[RecommendedQuestion] = Field(default_factory=list, description="推荐题目列表")
    total_mistakes: int = Field(default=0, description="总错题数")
    mastered_count: int = Field(default=0, description="已掌握数")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())