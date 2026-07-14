from pydantic import BaseModel, Field
from typing import List, Optional


class PrepMaterial(BaseModel):
    title: str = Field(description="材料标题")
    content: str = Field(description="材料内容")
    material_type: str = Field(description="材料类型：video/audio/text/image/pdf")
    estimated_time_minutes: int = Field(description="预估学习时长（分钟）")
    difficulty: str = Field(description="难度级别：easy/medium/hard")
    knowledge_points: List[str] = Field(default_factory=list, description="涉及知识点")


class WarmupQuestion(BaseModel):
    content: str = Field(description="题目内容")
    options: Optional[List[str]] = None
    answer: str = Field(description="参考答案")
    explanation: str = Field(description="答案解析")
    difficulty: str = Field(description="难度级别")


class ReadingItem(BaseModel):
    title: str = Field(description="资源标题")
    type: str = Field(description="资源类型：article/book/video/website")
    description: str = Field(description="资源简介")
    estimated_time_minutes: int = Field(description="预估阅读时间（分钟）")


class PrepOutput(BaseModel):
    materials: List[PrepMaterial] = Field(description="预习材料列表")


class WarmupOutput(BaseModel):
    questions: List[WarmupQuestion] = Field(description="预热题目列表")


class ReadingOutput(BaseModel):
    reading_list: List[ReadingItem] = Field(description="阅读清单")