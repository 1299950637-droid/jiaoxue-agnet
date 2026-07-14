from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class DiagnosticQuestion(BaseModel):
    question_id: str = Field(description="诊断题ID")
    content: str = Field(description="题目内容")
    options: Optional[List[str]] = None
    correct_answer: str = Field(description="正确答案")
    difficulty: str = Field(description="难度级别")
    knowledge_point: str = Field(description="涉及知识点")


class DiagnosticResult(BaseModel):
    question_id: str = Field(description="诊断题ID")
    student_answer: str = Field(description="学生答案")
    is_correct: bool = Field(description="是否正确")
    knowledge_point: str = Field(description="涉及知识点")
    mastery_level: str = Field(description="掌握程度：mastered/familiar/unfamiliar")


class TutoringPlan(BaseModel):
    plan_id: str = Field(description="辅导计划ID")
    student_id: str = Field(description="学生ID")
    subject: str = Field(description="学科")
    grade: str = Field(description="年级")
    weak_points: List[str] = Field(default_factory=list, description="薄弱知识点")
    goals: List[str] = Field(default_factory=list, description="辅导目标")
    sessions: List[Dict[str, Any]] = Field(default_factory=list, description="辅导环节")
    estimated_duration_minutes: int = Field(default=0, description="预估时长")


class TutoringSession(BaseModel):
    session_id: str = Field(description="辅导会话ID")
    student_id: str = Field(description="学生ID")
    student_name: str = Field(description="学生姓名")
    subject: str = Field(description="学科")
    grade: str = Field(description="年级")
    current_knowledge_point: Optional[str] = None
    difficulty_level: str = Field(default="medium", description="难度级别")
    diagnostic_results: List[DiagnosticResult] = Field(default_factory=list, description="诊断结果")
    tutoring_plan: Optional[TutoringPlan] = None
    messages: List[Dict[str, Any]] = Field(default_factory=list, description="对话消息")
    status: str = Field(default="diagnosing", description="状态：diagnosing/planning/tutoring/finished")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())