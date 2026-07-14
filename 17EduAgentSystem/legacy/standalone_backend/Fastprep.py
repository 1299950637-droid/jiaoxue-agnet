from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from backend.agents.prep import (
    create_prep_session,
    get_prep_session,
    delete_prep_session
)

app = FastAPI(title="个性化预习内容生成Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PrepRequest(BaseModel):
    subject: str
    grade: str
    chapter: str
    knowledge_points: List[str]
    student_level: Optional[str] = "average"


class SessionRequest(BaseModel):
    session_id: str


@app.post("/api/prep/generate")
async def api_generate_prep(req: PrepRequest):
    """生成个性化预习内容"""
    try:
        result = create_prep_session(
            subject=req.subject,
            grade=req.grade,
            chapter=req.chapter,
            knowledge_points=req.knowledge_points,
            student_level=req.student_level
        )
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/prep/detail")
async def api_get_prep(req: SessionRequest):
    """获取预习会话详情"""
    try:
        result = get_prep_session(req.session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/prep/delete")
async def api_delete_prep(req: SessionRequest):
    """删除预习会话"""
    try:
        result = delete_prep_session(req.session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "prep-agent"}


if __name__ == "__main__":
    uvicorn.run("Fastprep:app", host="0.0.0.0", port=8005, reload=True)