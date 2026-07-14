from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from backend.agents.tutoring import (
    create_tutoring_session,
    submit_diagnostic,
    start_tutoring,
    get_session_detail,
    delete_session
)

app = FastAPI(title="专业学习辅导机器人Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SessionRequest(BaseModel):
    student_id: str
    student_name: str
    subject: str
    grade: str
    knowledge_points: List[str]


class DiagnosticAnswer(BaseModel):
    question_id: str
    student_answer: str


class DiagnosticRequest(BaseModel):
    session_id: str
    student_answers: List[DiagnosticAnswer]


class TutoringRequest(BaseModel):
    session_id: str
    knowledge_point: str


class SessionIDRequest(BaseModel):
    session_id: str


@app.post("/api/tutoring/create")
async def api_create_session(req: SessionRequest):
    """创建辅导会话"""
    try:
        result = create_tutoring_session(
            student_id=req.student_id,
            student_name=req.student_name,
            subject=req.subject,
            grade=req.grade,
            knowledge_points=req.knowledge_points
        )
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/tutoring/diagnostic")
async def api_submit_diagnostic(req: DiagnosticRequest):
    """提交诊断答案"""
    try:
        answers = [a.dict() for a in req.student_answers]
        result = submit_diagnostic(req.session_id, answers)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/tutoring/start")
async def api_start_tutoring(req: TutoringRequest):
    """开始辅导"""
    try:
        result = start_tutoring(req.session_id, req.knowledge_point)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/tutoring/detail")
async def api_get_session(req: SessionIDRequest):
    """获取会话详情"""
    try:
        result = get_session_detail(req.session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/tutoring/delete")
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
    return {"status": "healthy", "service": "tutoring-agent"}


if __name__ == "__main__":
    uvicorn.run("Fasttutoring:app", host="0.0.0.0", port=8010, reload=True)