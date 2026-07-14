from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from backend.agents.classroom import (
    create_classroom_session,
    start_activity,
    end_activity,
    get_session_detail,
    delete_session
)

app = FastAPI(title="课堂互动助教Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SessionRequest(BaseModel):
    subject: str
    grade: str
    chapter: str
    knowledge_points: List[str]
    duration_minutes: Optional[int] = 45


class ActivityRequest(BaseModel):
    session_id: str
    activity_index: int


class SessionIDRequest(BaseModel):
    session_id: str


@app.post("/api/classroom/create")
async def api_create_session(req: SessionRequest):
    """创建课堂互动会话"""
    try:
        result = create_classroom_session(
            subject=req.subject,
            grade=req.grade,
            chapter=req.chapter,
            knowledge_points=req.knowledge_points,
            duration_minutes=req.duration_minutes
        )
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/classroom/activity/start")
async def api_start_activity(req: ActivityRequest):
    """开始指定活动"""
    try:
        result = start_activity(req.session_id, req.activity_index)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/classroom/activity/end")
async def api_end_activity(req: SessionIDRequest):
    """结束当前活动"""
    try:
        result = end_activity(req.session_id)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/classroom/detail")
async def api_get_session(req: SessionIDRequest):
    """获取会话详情"""
    try:
        result = get_session_detail(req.session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/classroom/delete")
async def api_delete_session(req: SessionIDRequest):
    """删除会话"""
    try:
        result = delete_session(req.session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "classroom-agent"}


if __name__ == "__main__":
    uvicorn.run("Fastclassroom:app", host="0.0.0.0", port=8007, reload=True)