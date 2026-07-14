"""通义千问结构化输出的 Pydantic 模型。

本文件定义“模型应该怎样交卷”，state.py 定义“系统内部怎样保存计划”。
planner 节点会把这里的简洁字段转换成 state.py 中更完整的运行字段，例如：

    desc -> description
    minutes -> estimated_minutes
    nodes -> knowledge_nodes
    type -> task_type

这种分层让模型只负责生成内容，任务 ID、完成状态等系统字段由程序维护。
"""

from typing import Dict, List

from pydantic import BaseModel, Field

class Task(BaseModel):
    """模型生成的一项任务（尚未附加执行状态）。"""

    desc: str = Field(description="任务描述")
    minutes: int = Field(description="预计用时（分钟）")
    nodes: List[str] = Field(default_factory=list, description="关联的知识节点")
    type: str = Field(description="任务类型：new（新知）/ review（复习）/ exam（测验）")

class DailyTask(BaseModel):
    """模型生成的某一天计划。"""

    day: int = Field(description="第几天")
    goal: str = Field(description="当日学习目标")
    tasks: List[Task] = Field(default_factory=list, description="任务列表")

class Phase(BaseModel):
    """计划阶段，例如基础期、强化期、冲刺期。"""

    name: str = Field(description="阶段名称")
    days: int = Field(description="阶段天数")

class PlanOutput(BaseModel):
    """规划器必须返回的顶层 JSON 结构。"""

    phases: List[Phase] = Field(default_factory=list, description="学习阶段列表")
    daily_tasks: List[DailyTask] = Field(default_factory=list, description="每日任务列表")

class ReflectorOutput(BaseModel):
    """反思器必须返回的偏差判断和调整建议。"""

    deviation_type: str = Field(description="偏差类型：none/poor_accuracy/time_overrun/underload")
    action: str = Field(description="建议动作：none/insert_review/reduce_tasks/increase_tasks")
    params: Dict[str, str] = Field(default_factory=dict, description="动作参数")
    summary: str = Field(default="学习表现整体稳定", description="面向学生的简短复盘")
    evidence: List[str] = Field(default_factory=list, description="作出判断所依据的数据")
