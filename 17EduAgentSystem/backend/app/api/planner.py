"""
学习规划 API 模块

本模块提供个性化学习规划的 HTTP 接口，支持动态学习计划的创建和执行。

核心功能：
1. 创建学习计划（create_learning_plan）
2. 获取计划状态（get_plan_status）
3. 执行每日任务（execute_daily_tasks）
4. 获取完整计划（get_full_plan）
5. 获取学习表现历史（get_performance_history）

设计特点：
- 使用 LangGraph 智能体实现学习计划的动态规划和执行
- 支持双版本路由（标准路由和 Legacy 路由）
- 使用 thread_id 标识学习计划会话
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

# 导入学习规划智能体的图函数
from ..agents.planner.graph import (
    create_learning_plan,
    execute_daily_tasks,
    get_full_plan,
    get_performance_history,
    get_plan_status,
)
# 导入异常类
from ..core.exceptions import ResourceNotFoundError
# 导入响应格式化工具
from ..schemas.common import success_response


# 创建标准路由（v1 版本），前缀为 /learning-plans，标签为 "学习规划"
router = APIRouter(prefix="/learning-plans", tags=["学习规划"])
# 创建 Legacy 路由（兼容旧前端），前缀为 /plan，标签为 "学习规划"
legacy_router = APIRouter(prefix="/plan", tags=["学习规划"])


# ==================== 请求模型定义 ====================

class CreatePlanRequest(BaseModel):
    """
    创建学习计划请求模型

    Fields:
        total_days: 学习总天数（1-365天）
        subject: 学习学科（1-100字符）
        knowledge_graph: 知识图谱（可选）
        weak_points: 薄弱知识点列表（可选）
    """
    total_days: int = Field(ge=1, le=365)
    subject: str = Field(min_length=1, max_length=100)
    knowledge_graph: Optional[Dict[str, str]] = None
    weak_points: Optional[List[str]] = None


class ExecuteTaskRequest(BaseModel):
    """
    执行每日任务请求模型

    Fields:
        thread_id: 计划会话 ID
        accuracy: 当日学习准确率（默认0.9，范围0.0-1.0）
        actual_time_ratio: 实际用时比例（默认1.0，范围0.0-10.0）
    """
    thread_id: str
    accuracy: float = Field(default=0.9, ge=0.0, le=1.0)
    actual_time_ratio: float = Field(default=1.0, gt=0.0, le=10.0)


# ==================== API 接口定义 ====================

@router.post("")
@legacy_router.post("/create")
async def api_create_plan(req: CreatePlanRequest):
    """
    创建学习计划接口

    根据学习总天数、学科和薄弱知识点，创建个性化的动态学习计划。

    支持的路由：
    - POST /api/v1/learning-plans（标准路由）
    - POST /api/plan/create（Legacy 路由）

    Args:
        req: 创建计划请求参数

    Returns:
        dict: 包含计划信息（含 thread_id）的标准化响应
    """
    # 使用 run_in_threadpool 运行同步的创建计划函数
    data = await run_in_threadpool(
        create_learning_plan,
        total_days=req.total_days,
        subject=req.subject,
        knowledge_graph=req.knowledge_graph,
        weak_points=req.weak_points,
    )
    return success_response(data)


@router.get("/{thread_id}/status")
@legacy_router.get("/status/{thread_id}")
async def api_get_plan_status(thread_id: str):
    """
    获取计划状态接口

    根据 thread_id 获取学习计划的当前状态。

    支持的路由：
    - GET /api/v1/learning-plans/{thread_id}/status（标准路由）
    - GET /api/plan/status/{thread_id}（Legacy 路由）

    Args:
        thread_id: 计划会话 ID

    Returns:
        dict: 包含计划状态的标准化响应

    Raises:
        ResourceNotFoundError: 当计划不存在时抛出
    """
    result = get_plan_status(thread_id)
    # 如果返回结果包含 error 字段，说明计划不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.post("/executions")
@legacy_router.post("/execute")
async def api_execute(req: ExecuteTaskRequest):
    """
    执行每日任务接口

    根据 thread_id 执行当日的学习任务，并更新计划进度。

    支持的路由：
    - POST /api/v1/learning-plans/executions（标准路由）
    - POST /api/plan/execute（Legacy 路由）

    Args:
        req: 执行任务请求参数

    Returns:
        dict: 包含执行结果的标准化响应

    Raises:
        ResourceNotFoundError: 当计划不存在时抛出
    """
    # 使用 run_in_threadpool 运行同步的执行任务函数
    result = await run_in_threadpool(
        execute_daily_tasks, req.thread_id, req.accuracy, req.actual_time_ratio
    )
    # 如果返回结果包含 error 字段，说明计划不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.get("/{thread_id}")
@legacy_router.get("/full/{thread_id}")
async def api_get_full_plan(thread_id: str):
    """
    获取完整计划接口

    根据 thread_id 获取学习计划的完整内容，包括所有阶段和任务。

    支持的路由：
    - GET /api/v1/learning-plans/{thread_id}（标准路由）
    - GET /api/plan/full/{thread_id}（Legacy 路由）

    Args:
        thread_id: 计划会话 ID

    Returns:
        dict: 包含完整计划的标准化响应

    Raises:
        ResourceNotFoundError: 当计划不存在时抛出
    """
    result = get_full_plan(thread_id)
    # 如果返回结果包含 error 字段，说明计划不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.get("/{thread_id}/performance")
@legacy_router.get("/performance/{thread_id}")
async def api_get_performance(thread_id: str):
    """
    获取学习表现历史接口

    根据 thread_id 获取学习计划的表现历史，包括每日学习数据和趋势。

    支持的路由：
    - GET /api/v1/learning-plans/{thread_id}/performance（标准路由）
    - GET /api/plan/performance/{thread_id}（Legacy 路由）

    Args:
        thread_id: 计划会话 ID

    Returns:
        dict: 包含表现历史的标准化响应

    Raises:
        ResourceNotFoundError: 当计划不存在时抛出
    """
    result = get_performance_history(thread_id)
    # 如果返回结果包含 error 字段，说明计划不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)
