from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from backend.agents.mistake_book import (
    create_mistake_book,
    add_mistake,
    get_mistake_book,
    mark_mastered,
    delete_mistake
)

app = FastAPI(title="个性化错题本与推题Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreateBookRequest(BaseModel):
    student_id: str
    student_name: str


class AddMistakeRequest(BaseModel):
    book_id: str
    question_id: str
    question_content: str
    question_type: str
    correct_answer: str
    student_answer: str
    knowledge_point: str
    subject: str
    chapter: str


class MistakeRequest(BaseModel):
    book_id: str
    mistake_id: str


class BookRequest(BaseModel):
    book_id: str


@app.post("/api/mistake-book/create")
async def api_create_book(req: CreateBookRequest):
    """创建错题本"""
    try:
        result = create_mistake_book(req.student_id, req.student_name)
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mistake-book/add")
async def api_add_mistake(req: AddMistakeRequest):
    """添加错题"""
    try:
        result = add_mistake(
            book_id=req.book_id,
            question_id=req.question_id,
            question_content=req.question_content,
            question_type=req.question_type,
            correct_answer=req.correct_answer,
            student_answer=req.student_answer,
            knowledge_point=req.knowledge_point,
            subject=req.subject,
            chapter=req.chapter
        )
        return {"success": True, "data": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mistake-book/detail")
async def api_get_book(req: BookRequest):
    """获取错题本"""
    try:
        result = get_mistake_book(req.book_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mistake-book/master")
async def api_mark_mastered(req: MistakeRequest):
    """标记已掌握"""
    try:
        result = mark_mastered(req.book_id, req.mistake_id)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/mistake-book/delete")
async def api_delete_mistake(req: MistakeRequest):
    """删除错题"""
    try:
        result = delete_mistake(req.book_id, req.mistake_id)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "mistake-book-agent"}


if __name__ == "__main__":
    uvicorn.run("Fastmistake:app", host="0.0.0.0", port=8009, reload=True)