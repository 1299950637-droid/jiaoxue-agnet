from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class PrepMaterial(BaseModel):
    material_id: str = Field(description="预习材料ID")
    title: str = Field(description="材料标题")
    content: str = Field(description="材料内容")
    material_type: str = Field(description="材料类型：video/audio/text/image/pdf")
    estimated_time_minutes: int = Field(description="预估学习时长（分钟）")
    difficulty: str = Field(description="难度级别：easy/medium/hard")
    knowledge_points: List[str] = Field(default_factory=list, description="涉及知识点")


class WarmupQuestion(BaseModel):
    question_id: str = Field(description="预热题ID")
    content: str = Field(description="题目内容")
    options: Optional[List[str]] = None
    answer: str = Field(description="参考答案")
    explanation: str = Field(description="答案解析")
    difficulty: str = Field(description="难度级别")


class PrepSession(BaseModel):
    session_id: str = Field(description="预习会话ID")
    subject: str = Field(description="学科")
    grade: str = Field(description="年级")
    chapter: str = Field(description="章节")
    knowledge_points: List[str] = Field(default_factory=list, description="目标知识点")
    materials: List[PrepMaterial] = Field(default_factory=list, description="预习材料列表")
    warmup_questions: List[WarmupQuestion] = Field(default_factory=list, description="预热题目列表")
    reading_list: List[str] = Field(default_factory=list, description="阅读清单")
    status: str = Field(default="pending", description="状态：pending/generated/completed")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    student_level: str = Field(default="average", description="学生水平：beginner/average/advanced")