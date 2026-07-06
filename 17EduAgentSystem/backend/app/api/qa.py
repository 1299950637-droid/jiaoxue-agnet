from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..agents.qa.service import (
    create_conversation,
    delete_conversation,
    get_conversation,
    list_conversations,
    send_message,
    upload_knowledge,
)

router = APIRouter(prefix="/api/qa", tags=["实时答疑"])


class MessageRequest(BaseModel):
    conversation_id: str
    question: str


class KnowledgeEntry(BaseModel):
    id: Optional[str] = None
    content: str
    metadata: Optional[Dict[str, Any]] = None


class UploadKnowledgeRequest(BaseModel):
    conversation_id: str
    entries: List[KnowledgeEntry]


class ConversationRequest(BaseModel):
    conversation_id: str


@router.post("/create")
async def api_create_conversation():
    return {"success": True, "data": create_conversation()}


@router.post("/message")
async def api_send_message(req: MessageRequest):
    result = send_message(req.conversation_id, req.question)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}


@router.post("/detail")
async def api_get_conversation(req: ConversationRequest):
    result = get_conversation(req.conversation_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}


@router.post("/upload")
async def api_upload_knowledge(req: UploadKnowledgeRequest):
    entries = [entry.model_dump() for entry in req.entries]
    result = upload_knowledge(req.conversation_id, entries)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}


@router.get("/list")
async def api_list_conversations():
    return {"success": True, "data": list_conversations()}


@router.delete("/delete")
async def api_delete_conversation(req: ConversationRequest):
    result = delete_conversation(req.conversation_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}
