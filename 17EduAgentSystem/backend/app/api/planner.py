from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..agents.planner.graph import (
    create_learning_plan,
    execute_daily_tasks,
    get_full_plan,
    get_performance_history,
    get_plan_status,
)

router = APIRouter(prefix="/api/plan", tags=["学习规划"])


class CreatePlanRequest(BaseModel):
    total_days: int
    subject: str
    knowledge_graph: Optional[Dict[str, str]] = None
    weak_points: Optional[List[str]] = None


class ExecuteTaskRequest(BaseModel):
    thread_id: str
    accuracy: float = 0.9
    actual_time_ratio: float = 1.0


@router.post("/create")
async def api_create_plan(req: CreatePlanRequest):
    try:
        data = create_learning_plan(
            total_days=req.total_days,
            subject=req.subject,
            weak_points=req.weak_points,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/status/{thread_id}", response_model=Dict[str, Any])
async def api_get_plan_status(thread_id: str):
    result = get_plan_status(thread_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.post("/execute")
async def api_execute(req: ExecuteTaskRequest):
    result = execute_daily_tasks(req.thread_id, req.accuracy, req.actual_time_ratio)
    return {"success": True, "data": result}


@router.get("/full/{thread_id}", response_model=Dict[str, Any])
async def api_get_full_plan(thread_id: str):
    result = get_full_plan(thread_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/performance/{thread_id}", response_model=Dict[str, Any])
async def api_get_performance(thread_id: str):
    result = get_performance_history(thread_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result
