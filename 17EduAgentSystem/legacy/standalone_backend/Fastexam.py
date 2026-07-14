from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

app = FastAPI(title="智能出卷智能体 API")

# 允许跨域，和 Vue 前端通信
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExamRequest(BaseModel):
    subject: str
    knowledge_points: List[str]
    question_count: Optional[int] = 10
    duration: Optional[int] = 60
    difficulty_distribution: Optional[dict] = None
    exam_id: Optional[str] = None

@app.post("/api/exam/generate")
async def api_generate_exam(req: ExamRequest):
    """生成试卷"""
    try:
        from backend.app.agents.exam.service import generate_exam
        
        result = generate_exam(
            subject=req.subject,
            knowledge_points=req.knowledge_points,
            question_count=req.question_count or 10,
            duration=req.duration or 60,
            difficulty_distribution=req.difficulty_distribution,
            exam_id=req.exam_id
        )
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/exam/analyze")
async def api_analyze_exam(request: Request):
    """分析试卷"""
    try:
        from backend.app.agents.exam.service import analyze_exam
        exam_data = await request.json()
        result = analyze_exam(exam_data)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/exam/stats")
async def api_exam_stats(request: Request):
    """获取试卷统计信息"""
    try:
        from backend.app.agents.exam.service import get_exam_stats
        exam_data = await request.json()
        result = get_exam_stats(exam_data)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "exam-agent"}

if __name__ == "__main__":
    uvicorn.run("Fastexam:app", host="0.0.0.0", port=8003, reload=True)
