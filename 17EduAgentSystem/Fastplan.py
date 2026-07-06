# api.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List, Dict, Any
import uvicorn
from backend.app.agents.planner.graph import (
    create_learning_plan, 
    get_plan_status, 
    execute_daily_tasks,
    get_full_plan,
    get_performance_history
)

app = FastAPI(title="学习规划Agent API")

# 允许跨域，和 Vue 前端通信
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境请改为你的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 数据模型定义
class CreatePlanRequest(BaseModel):
    total_days: int
    subject: str
    knowledge_graph: Optional[Dict[str, str]] = None
    weak_points: Optional[List[str]] = None

class ExecuteTaskRequest(BaseModel):
    thread_id: str
    accuracy: float = 0.9
    actual_time_ratio: float = 1.0

# 接口实现
@app.post("/api/plan/create")
async def api_create_plan(req: CreatePlanRequest):
    try:
        # 仅生成计划，不执行任务
        res_data = create_learning_plan(
            total_days=req.total_days,
            subject=req.subject,
            weak_points=req.weak_points
        )
        # 只返回计划+thread_id，任务交由前端手动点击「执行今日任务」触发
        return {"success":True,"data":res_data}
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))
    
@app.get("/api/plan/status/{thread_id}", response_model=Dict[str, Any])
async def api_get_plan_status(thread_id: str):
    """获取计划状态"""
    result = get_plan_status(thread_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@app.post("/api/plan/execute")
async def api_execute(req:ExecuteTaskRequest):
    res = execute_daily_tasks(thread_id=req.thread_id,accuracy=req.accuracy,actual_time_ratio=req.actual_time_ratio)
    return {"success":True,"data":res}

@app.get("/api/plan/full/{thread_id}", response_model=Dict[str, Any])
async def api_get_full_plan(thread_id: str):
    """获取完整计划详情"""
    result = get_full_plan(thread_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@app.get("/api/plan/performance/{thread_id}", response_model=Dict[str, Any])
async def api_get_performance(thread_id: str):
    """获取学习表现历史"""
    result = get_performance_history(thread_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
