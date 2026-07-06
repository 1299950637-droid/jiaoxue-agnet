from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import date

class Task(BaseModel):
    task_id: str
    description: str
    estimated_minutes: int
    knowledge_nodes: List[str]
    task_type: str  # new/review/exam
    required_accuracy: float = 0.8
    completed: bool = False
    actual_minutes: Optional[int] = None
    accuracy: Optional[float] = None

class DailyPlan(BaseModel):
    day_index: int
    tasks: List[Task]
    daily_goal: str
    status: str = "pending"  # pending/completed/skipped
    date: Optional[str] = None

class PlanLibrary(BaseModel):
    full_plan: List[DailyPlan] = Field(default_factory=list)
    current_day_index: int = 0
    plan_version: int = 1
    original_total_days: int = 0

class StudentModel(BaseModel):
    knowledge_graph: Dict[str, Any] = Field(default_factory=dict)
    performance_history: List[Dict[str, Any]] = Field(default_factory=list)
    initial_requirements: Dict[str, Any] = Field(default_factory=dict)
    weak_points: List[str] = Field(default_factory=list)

class ExecutionFeedback(BaseModel):
    today_tasks_completed: List[str] = Field(default_factory=list)
    today_accuracy: float = 0.0
    today_actual_time: float = 0.0  # 小时
    deviation_detected: bool = False
    deviation_type: str = "none"  # none/poor_accuracy/time_overrun/underload
    replan_triggered: bool = False

class ReflectorState(BaseModel):
    suggested_action: str = "none"
    deviation_severity: int = 0  # 0-3
    suggested_adjustments: Dict[str, Any] = Field(default_factory=dict)

class RuntimeInfo(BaseModel):
    status: str = "idle"  # idle/executing/completed/failed
    start_time: Optional[str] = None
    end_time: Optional[str] = None

class AgentState(BaseModel):
    student_model: StudentModel = Field(default_factory=StudentModel)
    plan_library: PlanLibrary = Field(default_factory=PlanLibrary)
    execution_feedback: ExecutionFeedback = Field(default_factory=ExecutionFeedback)
    reflector_state: ReflectorState = Field(default_factory=ReflectorState)
    runtime_info: RuntimeInfo = Field(default_factory=RuntimeInfo)