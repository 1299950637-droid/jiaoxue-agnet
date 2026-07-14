from typing import Any, Dict, List, Optional

from fastapi import APIRouter
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, model_validator

from ..agents.exam.service import analyze_exam, generate_exam, get_exam_stats
from ..schemas.common import success_response

router = APIRouter(prefix="/exams", tags=["智能出卷"])
legacy_router = APIRouter(prefix="/exam", tags=["智能出卷"])


class ExamRequest(BaseModel):
    subject: str = Field(min_length=1, max_length=100)
    knowledge_points: List[str] = Field(min_length=1, max_length=50)
    question_count: int = Field(default=10, ge=1, le=100)
    duration: int = Field(default=60, ge=1, le=600)
    difficulty_distribution: Optional[Dict[str, float]] = None
    exam_id: Optional[str] = None

    @model_validator(mode="after")
    def validate_difficulty_distribution(self):
        if self.difficulty_distribution is None:
            return self
        required = {"easy", "medium", "hard"}
        if set(self.difficulty_distribution) != required:
            raise ValueError("difficulty_distribution 必须包含 easy、medium、hard")
        values = list(self.difficulty_distribution.values())
        if any(value < 0 or value > 1 for value in values):
            raise ValueError("难度比例必须在 0 到 1 之间")
        if abs(sum(values) - 1.0) > 0.001:
            raise ValueError("难度比例之和必须等于 1")
        return self


@router.post("")
@legacy_router.post("/generate")
async def api_generate_exam(req: ExamRequest):
    result = await run_in_threadpool(
        generate_exam,
        subject=req.subject,
        knowledge_points=req.knowledge_points,
        question_count=req.question_count,
        duration=req.duration,
        difficulty_distribution=req.difficulty_distribution,
        exam_id=req.exam_id,
    )
    return success_response(result)


@router.post("/analyze")
@legacy_router.post("/analyze")
async def api_analyze_exam(exam_data: Dict[str, Any]):
    return success_response(analyze_exam(exam_data))


@router.post("/stats")
@legacy_router.post("/stats")
async def api_exam_stats(exam_data: Dict[str, Any]):
    return success_response(get_exam_stats(exam_data))
