from pydantic import BaseModel, Field
from typing import List, Optional


class KnowledgePoint(BaseModel):
    """知识点模型"""
    name: str = Field(description="知识点名称")
    description: str = Field(description="知识点的描述")
    learning_objectives: List[str] = Field(default_factory=list, description="学习目标列表")


class Section(BaseModel):
    """节模型，包含知识点列表"""
    name: str = Field(description="节名称")
    description: str = Field(description="节的描述")
    learning_objectives: List[str] = Field(default_factory=list, description="学习目标列表")
    knowledge_points: List[KnowledgePoint] = Field(default_factory=list, description="节下的知识点列表")


class Chapter(BaseModel):
    """章模型，包含节列表"""
    name: str = Field(description="章名称")
    description: str = Field(description="章的描述")
    learning_objectives: List[str] = Field(default_factory=list, description="学习目标列表")
    sections: List[Section] = Field(default_factory=list, description="章下的节列表")


class CourseOutline(BaseModel):
    """课程大纲 - LangGraph 状态定义（嵌套结构）"""
    # 输入字段
    course_name: str = Field(description="课程名称")
    course_description: str = Field(description="课程描述（50-100字）")
    difficulty_level: str = Field(description="难度级别")
    target_audience: str = Field(description="目标受众")

    # 输出字段：章列表（每个章内部已嵌套节和知识点）
    chapters: List[Chapter] = Field(default_factory=list, description="生成的章列表（含节和知识点）")