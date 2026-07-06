from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uvicorn

from backend.app.agents.qa.service import (
    create_conversation,
    send_message,
    get_conversation,
    upload_knowledge,
    list_conversations,
    delete_conversation
)

app = FastAPI(title="实时答疑智能体 API")

# 允许跨域，和 Vue 前端通信
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境请改为你的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求体模型（和前端表单字段对应）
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

# ===== API 接口 =====

@app.post("/api/qa/create")
async def api_create_conversation():
    """创建新对话"""
    try:
        result = create_conversation()
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/qa/message")
async def api_send_message(req: MessageRequest):
    """发送消息"""
    try:
        result = send_message(req.conversation_id, req.question)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/qa/detail")
async def api_get_conversation(req: ConversationRequest):
    """获取对话详情"""
    try:
        result = get_conversation(req.conversation_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/qa/upload")
async def api_upload_knowledge(req: UploadKnowledgeRequest):
    """上传知识库"""
    try:
        entries = [entry.dict() for entry in req.entries]
        result = upload_knowledge(req.conversation_id, entries)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/qa/list")
async def api_list_conversations():
    """列出所有对话"""
    try:
        result = list_conversations()
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/qa/delete")
async def api_delete_conversation(req: ConversationRequest):
    """删除对话"""
    try:
        result = delete_conversation(req.conversation_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 健康检查接口
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "qa-agent"}

if __name__ == "__main__":
    uvicorn.run("Fastqa:app", host="0.0.0.0", port=8002, reload=True)
