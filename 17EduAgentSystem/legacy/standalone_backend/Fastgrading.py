from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from backend.agents.grading import (
    grade_assignment,
    get_grading_result,
    delete_grading_result
)

app = FastAPI(title="作业批改与评分Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question_id: str
    content: str
    question_type: str
    correct_answer: str
    score: int


class StudentAnswer(BaseModel):
    question_id: str
    student_answer: str


class GradingRequest(BaseModel):
    student_id: str
    student_name: str
    subject: str
    chapter: str
    questions: List[Question]
    student_answers: List[StudentAnswer]


class ResultRequest(BaseModel):
    result_id: str


@app.post("/api/grading/grade")
async def api_grade_assignment(req: GradingRequest):
    """批改作业"""
    try:
        questions = [q.dict() for q in req.questions]
        student_answers = [sa.dict() for sa in req.student_answers]
        
        result = grade_assignment(
            student_id=req.student_id,
            student_name=req.student_name,
            subject=req.subject,
            chapter=req.chapter,
            questions=questions,
            student_answers=student_answers
        )
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/grading/detail")
async def api_get_result(req: ResultRequest):
    """获取批改结果"""
    try:
        result = get_grading_result(req.result_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/grading/delete")
async def api_delete_result(req: ResultRequest):
    """删除批改结果"""
    try:
        result = delete_grading_result(req.result_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "grading-agent"}


if __name__ == "__main__":
    uvicorn.run("Fastgrading:app", host="0.0.0.0", port=8008, reload=True)