"""学习规划工作流的共享状态模型。

可以把本文件理解成 LangGraph 在各节点之间传递的“档案袋”：

    planner（生成计划）
        ↓
    executor（执行今日任务）
        ↓
    reflector（分析学习表现）
        ↓
    replanner（必要时调整计划）

四个节点都读取同一个 :class:`AgentState`，并只更新自己负责的字段。
这里的模型用于系统内部持久状态；模型原始输出格式定义在 schemas.py。
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

class Task(BaseModel):
    """系统内部的一项可执行学习任务。"""

    # 系统生成的唯一任务编号，例如 d1_t1 表示第 1 天第 1 项任务。
    task_id: str
    # 展示给学生看的具体行动，例如“完成导数单调性专项练习”。
    description: str
    # 预计完成时间，单位为分钟。
    estimated_minutes: int
    # 任务关联的知识点标识；后续可用于知识图谱和薄弱点统计。
    knowledge_nodes: List[str]
    # 任务类型：new（新学）/ review（复习）/ exam（测验）。
    task_type: str
    # 达到该正确率才可视为掌握；0.8 表示 80%。
    required_accuracy: float = 0.8
    # 以下三个字段会在执行任务后更新。
    completed: bool = False
    actual_minutes: Optional[int] = None
    accuracy: Optional[float] = None

class DailyPlan(BaseModel):
    """某一天的学习目标和任务集合。"""

    # 面向用户从 1 开始计数；注意列表下标 current_day_index 从 0 开始。
    day_index: int
    tasks: List[Task]
    daily_goal: str
    # pending（待执行）/ completed（已完成）/ skipped（已跳过）。
    status: str = "pending"
    # ISO 日期字符串，例如 2026-07-07。
    date: Optional[str] = None

class PlanLibrary(BaseModel):
    """完整学习计划及其执行游标。"""

    # default_factory 每次都会创建新列表，避免多个会话意外共用同一个列表。
    full_plan: List[DailyPlan] = Field(default_factory=list)
    # 规划器生成的阶段划分，例如“基础巩固 2 天、专项突破 3 天”。
    phases: List[Dict[str, Any]] = Field(default_factory=list)
    # 当前待执行日的列表下标：0 表示下一步执行第 1 天。
    current_day_index: int = 0
    # 每次重规划加 1，便于追踪计划发生过多少次调整。
    plan_version: int = 1
    # 用户最初要求的总天数；重规划后仍保留原始值。
    original_total_days: int = 0

class StudentModel(BaseModel):
    """与学生有关的输入资料和累计学习表现。"""
    # Field是Pydantic提供的字段配置工具。
    # from pydantic import BaseModel, Field
    # 它用来给模型字段增加：默认值 校验规则 字段说明 别名 默认对象生成方法
    # 课程知识结构，例如章节与知识点的映射。
    knowledge_graph: Dict[str, Any] = Field(default_factory=dict)
    # 每执行一天追加一条记录，反思器据此判断正确率和用时趋势。
    performance_history: List[Dict[str, Any]] = Field(default_factory=list)
    # 创建计划时的原始条件，例如 total_days、subject。
    initial_requirements: Dict[str, Any] = Field(default_factory=dict)
    # 用户主动填写的薄弱知识点。
    weak_points: List[str] = Field(default_factory=list)

class ExecutionFeedback(BaseModel):
    """最近一次执行产生的临时反馈和流程控制标记。"""

    # 非空表示当天刚执行完，条件路由应进入 reflector。
    today_tasks_completed: List[str] = Field(default_factory=list)
    today_accuracy: float = 0.0
    today_actual_time: float = 0.0  # 单位：小时
    deviation_detected: bool = False
    # none / poor_accuracy / time_overrun / underload。
    deviation_type: str = "none"
    # True 时，should_continue 会把流程转向 replanner。
    replan_triggered: bool = False

class ReflectorState(BaseModel):
    """反思器给出的调整建议。"""

    suggested_action: str = "none"
    deviation_severity: int = 0  # 0～3，数值越大偏差越严重
    suggested_adjustments: Dict[str, Any] = Field(default_factory=dict)
    # 最近一次面向学生的复盘结论和证据。
    last_summary: str = "尚未进行学习复盘"
    evidence: List[str] = Field(default_factory=list)
    last_reflected_day: int = 0
    # replanner 真正修改了哪些后续任务，供 API 和前端解释。
    last_plan_changes: List[str] = Field(default_factory=list)

class RuntimeInfo(BaseModel):
    """整个计划会话的生命周期信息。"""

    # idle / executing / completed / failed。
    status: str = "idle"
    start_time: Optional[str] = None
    end_time: Optional[str] = None

class AgentState(BaseModel):
    """LangGraph 的顶层共享状态，也是 MemorySaver 保存的完整快照。"""

    # 每个字段都用 default_factory 创建，调用方只传 student_model 也能得到完整状态。
    student_model: StudentModel = Field(default_factory=StudentModel)
    plan_library: PlanLibrary = Field(default_factory=PlanLibrary)
    execution_feedback: ExecutionFeedback = Field(default_factory=ExecutionFeedback)
    reflector_state: ReflectorState = Field(default_factory=ReflectorState)
    runtime_info: RuntimeInfo = Field(default_factory=RuntimeInfo)


# AgentState
# ├── student_model
# │   ├── 原始学习要求
# │   ├── 薄弱点
# │   ├── 知识图谱
# │   └── 每日表现历史
# │
# ├── plan_library
# │   ├── 完整计划
# │   ├── 当前执行到第几天
# │   └── 计划版本
# │
# ├── execution_feedback
# │   ├── 今日完成任务
# │   ├── 今日正确率
# │   └── 是否需要重规划
# │
# ├── reflector_state
# │   └── 反思器建议
# │
# └── runtime_info
#     ├── 当前状态
#     ├── 开始时间
#     └── 结束时间