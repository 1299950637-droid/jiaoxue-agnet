from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..agents.explainer.service import (
    create_session,
    delete_session,
    explain_knowledge,
    get_session,
    list_sessions,
    set_difficulty,
)

router = APIRouter(prefix="/api/explainer", tags=["知识讲解"])


class ExplainRequest(BaseModel):
    session_id: str
    question: str
    difficulty: Optional[str] = None


class DifficultyRequest(BaseModel):
    session_id: str
    difficulty: str


class SessionRequest(BaseModel):
    session_id: str


class NewSessionRequest(BaseModel):
    difficulty: Optional[str] = "intermediate"


@router.post("/create")
async def api_create_session(req: Optional[NewSessionRequest] = None):
    difficulty = req.difficulty if req else "intermediate"
    return {"success": True, "data": create_session(difficulty=difficulty)}


@router.post("/explain")
async def api_explain(req: ExplainRequest):
    result = explain_knowledge(req.session_id, req.question, req.difficulty)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}


@router.post("/detail")
async def api_detail(req: SessionRequest):
    result = get_session(req.session_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}


@router.post("/difficulty")
async def api_difficulty(req: DifficultyRequest):
    result = set_difficulty(req.session_id, req.difficulty)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"success": True, "data": result}


@router.get("/list")
async def api_list_sessions():
    return {"success": True, "data": list_sessions()}


@router.delete("/delete")
async def api_delete_session(req: SessionRequest):
    result = delete_session(req.session_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}
