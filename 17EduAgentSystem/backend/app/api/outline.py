from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..agents.outline.graph import create_outline_agent

router = APIRouter(prefix="/api", tags=["课程大纲"])
outline_agent = create_outline_agent()


class OutlineRequest(BaseModel):
    course_name: str
    course_description: str
    difficulty_level: str
    target_audience: str


@router.post("/generate-outline")
async def generate_outline(req: OutlineRequest):
    try:
        result = outline_agent.invoke(req.model_dump())
        return {"success": True, "data": result}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
