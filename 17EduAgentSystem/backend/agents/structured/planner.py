from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class Task(BaseModel):
    desc: str = Field(description="任务描述")
    minutes: int = Field(description="预计用时（分钟）")
    nodes: List[str] = Field(default_factory=list, description="关联的知识节点")
    type: str = Field(description="任务类型：new（新知）/ review（复习）/ exam（测验）")

class DailyTask(BaseModel):
    day: int = Field(description="第几天")
    goal: str = Field(description="当日学习目标")
    tasks: List[Task] = Field(default_factory=list, description="任务列表")

class Phase(BaseModel):
    name: str = Field(description="阶段名称")
    days: int = Field(description="阶段天数")

class PlanOutput(BaseModel):
    phases: List[Phase] = Field(default_factory=list, description="学习阶段列表")
    daily_tasks: List[DailyTask] = Field(default_factory=list, description="每日任务列表")

class ReflectorOutput(BaseModel):
    deviation_type: str = Field(description="偏差类型：none/poor_accuracy/time_overrun/underload")
    action: str = Field(description="建议动作：none/insert_review/reduce_tasks/increase_tasks")
    params: Dict[str, str] = Field(default_factory=dict, description="动作参数")