from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from backend.agents.ppt_assistant import (
    create_ppt,
    get_ppt_detail,
    delete_ppt
)

app = FastAPI(title="课件制作辅助Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PPTRequest(BaseModel):
    subject: str
    grade: str
    chapter: str
    teaching_objectives: List[str]
    duration_minutes: Optional[int] = 45


class OutlineRequest(BaseModel):
    outline_id: str


@app.post("/api/ppt/generate")
async def api_generate_ppt(req: PPTRequest):
    """生成PPT课件"""
    try:
        result = create_ppt(
            subject=req.subject,
            grade=req.grade,
            chapter=req.chapter,
            teaching_objectives=req.teaching_objectives,
            duration_minutes=req.duration_minutes
        )
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ppt/detail")
async def api_get_ppt(req: OutlineRequest):
    """获取PPT详情"""
    try:
        result = get_ppt_detail(req.outline_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/ppt/delete")
async def api_delete_ppt(req: OutlineRequest):
    """删除PPT"""
    try:
        result = delete_ppt(req.outline_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "ppt-agent"}


if __name__ == "__main__":
    uvicorn.run("Fastppt:app", host="0.0.0.0", port=8006, reload=True)