from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

from backend.app.agents.outline.graph import create_outline_agent

app = FastAPI(title="教学大纲生成Agent API")

# 允许跨域，和 Vue 前端通信
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境请改为你的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求体模型（和前端表单字段对应）
class OutlineRequest(BaseModel):
    course_name: str
    course_description: str
    difficulty_level: str
    target_audience: str

# 实例化 Agent
outline_agent = create_outline_agent()

@app.post("/api/generate-outline")
async def generate_outline(req: OutlineRequest):
    try:
        # 调用 LangGraph Agent
        result = outline_agent.invoke({
            "course_name": req.course_name,
            "course_description": req.course_description,
            "difficulty_level": req.difficulty_level,
            "target_audience": req.target_audience,
        })
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("Fastoutline:app", host="0.0.0.0", port=8000, reload=True)
