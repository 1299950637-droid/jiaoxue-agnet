from typing import Literal, Optional

from fastapi import APIRouter
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel

from ..agents.explainer.service import (
    create_session,
    delete_session,
    explain_knowledge,
    get_session,
    list_sessions,
    set_difficulty,
)
from ..core.exceptions import AppError, ResourceNotFoundError
from ..schemas.common import success_response

router = APIRouter(prefix="/explanations", tags=["知识讲解"])
legacy_router = APIRouter(prefix="/explainer", tags=["知识讲解"])


class ExplainRequest(BaseModel):
    session_id: str
    question: str
    difficulty: Optional[Literal["beginner", "intermediate", "advanced"]] = None


class DifficultyRequest(BaseModel):
    session_id: str
    difficulty: Literal["beginner", "intermediate", "advanced"]


class SessionRequest(BaseModel):
    session_id: str


class NewSessionRequest(BaseModel):
    difficulty: Optional[Literal["beginner", "intermediate", "advanced"]] = "intermediate"


@router.post("")
@legacy_router.post("/create")
async def api_create_session(req: Optional[NewSessionRequest] = None):
    difficulty = req.difficulty if req else "intermediate"
    return success_response(create_session(difficulty=difficulty))


@router.post("/explain")
@legacy_router.post("/explain")
async def api_explain(req: ExplainRequest):
    result = await run_in_threadpool(
        explain_knowledge, req.session_id, req.question, req.difficulty
    )
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.post("/detail")
@legacy_router.post("/detail")
async def api_detail(req: SessionRequest):
    result = get_session(req.session_id)
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.post("/difficulty")
@legacy_router.post("/difficulty")
async def api_difficulty(req: DifficultyRequest):
    result = set_difficulty(req.session_id, req.difficulty)
    if "error" in result:
        raise AppError("INVALID_DIFFICULTY", result["error"], 400)
    return success_response(result)


@router.get("/list")
@legacy_router.get("/list")
async def api_list_sessions():
    return success_response(list_sessions())


@router.delete("/delete")
@legacy_router.delete("/delete")
async def api_delete_session(req: SessionRequest):
    result = delete_session(req.session_id)
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)
