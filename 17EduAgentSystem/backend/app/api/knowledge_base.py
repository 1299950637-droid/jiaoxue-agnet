"""Lightweight shared knowledge-base API used by the Vue management page."""

from fastapi import APIRouter
from pydantic import BaseModel, Field

from ..agents.qa.service import add_global_knowledge, delete_global_knowledge, list_global_knowledge
from ..core.exceptions import ResourceNotFoundError
from ..schemas.common import success_response

router = APIRouter(prefix="/knowledge-base", tags=["知识库"])
legacy_router = APIRouter(prefix="/knowledge-base", tags=["知识库"])


class KnowledgeCreateRequest(BaseModel):
    title: str = Field(default="手动录入", min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=20000)


@router.get("")
@legacy_router.get("")
async def list_entries():
    return success_response(list_global_knowledge())


@router.post("")
@legacy_router.post("")
async def create_entry(req: KnowledgeCreateRequest):
    return success_response(add_global_knowledge(req.content, req.title))


@router.delete("/{entry_id}")
@legacy_router.delete("/{entry_id}")
async def delete_entry(entry_id: str):
    if not delete_global_knowledge(entry_id):
        raise ResourceNotFoundError("知识条目不存在")
    return success_response({"deleted": True, "id": entry_id})
