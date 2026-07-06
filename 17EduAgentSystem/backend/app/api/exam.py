from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..agents.exam.service import analyze_exam, generate_exam, get_exam_stats

router = APIRouter(prefix="/api/exam", tags=["智能出卷"])


class ExamRequest(BaseModel):
    subject: str
    knowledge_points: List[str]
    question_count: int = 10
    duration: int = 60
    difficulty_distribution: Optional[Dict[str, float]] = None
    exam_id: Optional[str] = None


@router.post("/generate")
async def api_generate_exam(req: ExamRequest):
    try:
        result = generate_exam(
            subject=req.subject,
            knowledge_points=req.knowledge_points,
            question_count=req.question_count,
            duration=req.duration,
            difficulty_distribution=req.difficulty_distribution,
            exam_id=req.exam_id,
        )
        return {"success": True, "data": result}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/analyze")
async def api_analyze_exam(exam_data: Dict[str, Any]):
    return {"success": True, "data": analyze_exam(exam_data)}


@router.post("/stats")
async def api_exam_stats(exam_data: Dict[str, Any]):
    return {"success": True, "data": get_exam_stats(exam_data)}
