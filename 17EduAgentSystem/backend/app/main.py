from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import exam, explainer, outline, planner, qa

app = FastAPI(
    title="教育智能体系统 API",
    description="课程大纲、学习规划、实时答疑、知识讲解和智能出卷的统一服务",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(outline.router)
app.include_router(planner.router)
app.include_router(qa.router)
app.include_router(explainer.router)
app.include_router(exam.router)


@app.get("/api/health", tags=["系统"])
async def health_check():
    return {
        "status": "healthy",
        "service": "education-agent-system",
        "modules": ["outline", "planner", "qa", "explainer", "exam"],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
