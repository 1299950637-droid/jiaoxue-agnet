"""
教学辅助工具 API 模块

本模块提供教学辅助工具的 HTTP 接口，包括：
1. 专业辅导（tutoring）
2. 课件制作辅助（presentations）
3. 作业批改与评分（grading）
4. 个性化预习内容（prep）
5. 课堂互动活动（classroom）
6. 错题分析（mistake-analysis）

所有接口都使用 run_in_threadpool 运行同步的业务逻辑，避免阻塞事件循环。

设计特点：
- 使用 Pydantic 模型定义请求参数，自动进行数据验证
- 支持双版本路由（标准路由和 Legacy 路由）
- 统一使用 success_response 格式化响应
"""

from typing import Literal, List

from fastapi import APIRouter
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

# 导入响应格式化工具
from ..schemas.common import success_response
# 导入业务服务层函数
from ..services.teaching_tools import (
    create_presentation_outline,
    grade_assignment,
    tutor,
    generate_prep_materials,
    generate_classroom_activities,
    analyze_mistake,
)


# 创建标准路由（v1 版本），标签为 "教学辅助"
router = APIRouter(tags=["教学辅助"])
# 创建 Legacy 路由（兼容旧前端），标签为 "教学辅助"
legacy_router = APIRouter(tags=["教学辅助"])


# ==================== 请求模型定义 ====================

class TutoringRequest(BaseModel):
    """
    专业辅导请求模型

    Fields:
        question: 学生提问内容（1-5000字符）
        subject: 学科（可选，最多100字符）
        level: 学生水平（默认"中学"，1-50字符）
    """
    question: str = Field(min_length=1, max_length=5000)
    subject: str | None = Field(default=None, max_length=100)
    level: str = Field(default="中学", min_length=1, max_length=50)


class PresentationRequest(BaseModel):
    """
    课件制作请求模型

    Fields:
        topic: 课件主题（1-200字符）
        audience: 目标受众（默认"中学生"，1-100字符）
        slide_count: 幻灯片数量（5-30页）
    """
    topic: str = Field(min_length=1, max_length=200)
    audience: str = Field(default="中学生", min_length=1, max_length=100)
    slide_count: int = Field(default=10, ge=5, le=30)


class GradingRequest(BaseModel):
    """
    作业批改请求模型

    Fields:
        content: 作业内容（1-30000字符）
        rubric: 评分标准（可选，最多5000字符）
        max_score: 满分（默认100，1-1000分）
    """
    content: str = Field(min_length=1, max_length=30000)
    rubric: str | None = Field(default=None, max_length=5000)
    max_score: int = Field(default=100, ge=1, le=1000)


class PrepRequest(BaseModel):
    """
    预习内容生成请求模型

    Fields:
        subject: 学科（1-100字符）
        grade: 年级（1-50字符）
        chapter: 章节（1-200字符）
        knowledge_points: 知识点列表（至少1个，最多50个）
        student_level: 学生水平（默认"average"，1-50字符）
    """
    subject: str = Field(min_length=1, max_length=100)
    grade: str = Field(min_length=1, max_length=50)
    chapter: str = Field(min_length=1, max_length=200)
    knowledge_points: List[str] = Field(min_length=1, max_length=50)
    student_level: str = Field(default="average", min_length=1, max_length=50)


class ClassroomRequest(BaseModel):
    """
    课堂互动活动请求模型

    Fields:
        subject: 学科（1-100字符）
        grade: 年级（1-50字符）
        chapter: 章节（1-200字符）
        knowledge_points: 知识点列表（至少1个，最多50个）
        duration_minutes: 活动时长（默认45分钟，10-180分钟）
    """
    subject: str = Field(min_length=1, max_length=100)
    grade: str = Field(min_length=1, max_length=50)
    chapter: str = Field(min_length=1, max_length=200)
    knowledge_points: List[str] = Field(min_length=1, max_length=50)
    duration_minutes: int = Field(default=45, ge=10, le=180)


class MistakeRequest(BaseModel):
    """
    错题分析请求模型

    Fields:
        subject: 学科（1-100字符）
        chapter: 章节（1-200字符）
        knowledge_point: 知识点（1-200字符）
        question_content: 题目内容（1-5000字符）
        question_type: 题目类型（1-50字符）
        correct_answer: 正确答案（1-2000字符）
        student_answer: 学生答案（1-2000字符）
    """
    subject: str = Field(min_length=1, max_length=100)
    chapter: str = Field(min_length=1, max_length=200)
    knowledge_point: str = Field(min_length=1, max_length=200)
    question_content: str = Field(min_length=1, max_length=5000)
    question_type: str = Field(min_length=1, max_length=50)
    correct_answer: str = Field(min_length=1, max_length=2000)
    student_answer: str = Field(min_length=1, max_length=2000)


# ==================== API 接口定义 ====================

@router.post("/tutoring")
@legacy_router.post("/tutoring")
async def tutoring(req: TutoringRequest):
    """
    专业辅导接口

    根据学生的提问、学科和水平，提供针对性的辅导建议与练习。

    支持的路由：
    - POST /api/v1/tutoring（标准路由）
    - POST /api/tutoring（Legacy 路由）

    Args:
        req: 辅导请求参数

    Returns:
        dict: 包含辅导结果的标准化响应
    """
    # 使用 run_in_threadpool 运行同步的 tutor 函数，避免阻塞事件循环
    result = await run_in_threadpool(tutor, req.question, req.subject, req.level)
    return success_response(result)


@router.post("/presentations")
@legacy_router.post("/ppt-assistant")
async def presentation(req: PresentationRequest):
    """
    课件制作辅助接口

    根据主题、受众和幻灯片数量，生成课件结构、教学内容、配图建议和讲稿。

    支持的路由：
    - POST /api/v1/presentations（标准路由）
    - POST /api/ppt-assistant（Legacy 路由）

    Args:
        req: 课件制作请求参数

    Returns:
        dict: 包含课件大纲的标准化响应
    """
    result = await run_in_threadpool(
        create_presentation_outline, req.topic, req.audience, req.slide_count
    )
    return success_response(result)


@router.post("/grading")
@legacy_router.post("/grading")
async def grading(req: GradingRequest):
    """
    作业批改与评分接口

    根据作业内容和评分标准，辅助评分并生成评语、错误分析和改进建议。

    支持的路由：
    - POST /api/v1/grading（标准路由）
    - POST /api/grading（Legacy 路由）

    Args:
        req: 作业批改请求参数

    Returns:
        dict: 包含批改结果的标准化响应
    """
    result = await run_in_threadpool(
        grade_assignment, req.content, req.rubric, req.max_score
    )
    return success_response(result)


@router.post("/prep")
@legacy_router.post("/prep")
async def prep(req: PrepRequest):
    """
    个性化预习内容接口

    根据学科、年级、章节和知识点，生成个性化的预习材料。

    支持的路由：
    - POST /api/v1/prep（标准路由）
    - POST /api/prep（Legacy 路由）

    Args:
        req: 预习内容请求参数

    Returns:
        dict: 包含预习材料的标准化响应
    """
    result = await run_in_threadpool(
        generate_prep_materials,
        req.subject,
        req.grade,
        req.chapter,
        req.knowledge_points,
        req.student_level,
    )
    return success_response(result)


@router.post("/classroom")
@legacy_router.post("/classroom")
async def classroom(req: ClassroomRequest):
    """
    课堂互动活动接口

    根据学科、年级、章节和知识点，生成课堂互动活动方案（投票、小测验、分组讨论等）。

    支持的路由：
    - POST /api/v1/classroom（标准路由）
    - POST /api/classroom（Legacy 路由）

    Args:
        req: 课堂互动请求参数

    Returns:
        dict: 包含活动方案的标准化响应
    """
    result = await run_in_threadpool(
        generate_classroom_activities,
        req.subject,
        req.grade,
        req.chapter,
        req.knowledge_points,
        req.duration_minutes,
    )
    return success_response(result)


@router.post("/mistake-analysis")
@legacy_router.post("/mistake-analysis")
async def mistake_analysis(req: MistakeRequest):
    """
    错题分析接口

    根据题目内容、正确答案和学生答案，分析错误原因并推荐练习与学习资料。

    支持的路由：
    - POST /api/v1/mistake-analysis（标准路由）
    - POST /api/mistake-analysis（Legacy 路由）

    Args:
        req: 错题分析请求参数

    Returns:
        dict: 包含分析结果的标准化响应
    """
    result = await run_in_threadpool(
        analyze_mistake,
        req.subject,
        req.chapter,
        req.knowledge_point,
        req.question_content,
        req.question_type,
        req.correct_answer,
        req.student_answer,
    )
    return success_response(result)
