from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uvicorn

from backend.app.agents.explainer.service import (
    create_session,
    explain_knowledge,
    get_session,
    set_difficulty,
    list_sessions,
    delete_session
)

app = FastAPI(title="知识点讲解智能体 API")

# 允许跨域，和前端通信
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求体模型
class ExplainRequest(BaseModel):
    session_id: str
    question: str
    difficulty: Optional[str] = None

class DifficultyRequest(BaseModel):
    session_id: str
    difficulty: str  # beginner, intermediate, advanced

class SessionRequest(BaseModel):
    session_id: str

class NewSessionRequest(BaseModel):
    difficulty: Optional[str] = "intermediate"

# ===== API 接口 =====

@app.post("/api/explainer/create")
async def api_create_session(req: Optional[NewSessionRequest] = None):
    """创建新讲解会话"""
    try:
        difficulty = req.difficulty if req else "intermediate"
        result = create_session(difficulty=difficulty)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/explainer/explain")
async def api_explain_knowledge(req: ExplainRequest):
    """讲解知识点"""
    try:
        result = explain_knowledge(
            session_id=req.session_id,
            question=req.question,
            difficulty=req.difficulty
        )
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/explainer/detail")
async def api_get_session(req: SessionRequest):
    """获取会话详情"""
    try:
        result = get_session(req.session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/explainer/difficulty")
async def api_set_difficulty(req: DifficultyRequest):
    """设置讲解难度"""
    try:
        result = set_difficulty(req.session_id, req.difficulty)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/explainer/list")
async def api_list_sessions():
    """列出所有会话"""
    try:
        result = list_sessions()
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/explainer/delete")
async def api_delete_session(req: SessionRequest):
    """删除会话"""
    try:
        result = delete_session(req.session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 健康检查接口
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "explainer-agent"}

if __name__ == "__main__":
    uvicorn.run("Fastexplainer:app", host="0.0.0.0", port=8004, reload=True)
