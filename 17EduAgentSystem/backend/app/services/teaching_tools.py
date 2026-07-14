"""
教学工具服务模块

本模块提供多种教学辅助服务，包括：
1. 学业辅导（tutor）
2. 课件大纲生成（create_presentation_outline）
3. 作业批改（grade_assignment）
4. 预习材料生成（generate_prep_materials）
5. 课堂互动活动生成（generate_classroom_activities）
6. 错题分析（analyze_mistake）

设计特点：
- 每个服务都支持 fake 模式（测试用）和真实 LLM 模式
- 使用统一的 _invoke 函数调用 LLM，减少代码重复
- 返回统一格式的结果，包含 provider 和 is_simulated 字段
"""

from typing import Any, List

from langchain.messages import HumanMessage, SystemMessage

# 导入配置模块
from ..core.config import get_settings
# 导入 LLM 工具函数
from ..core.llm import get_chat_model, get_chat_model_name
# 导入日志模块
from ..core.logging import get_logger


# 初始化模块级日志记录器
logger = get_logger(__name__)


def _invoke(system_prompt: str, user_prompt: str) -> str:
    """
    内部工具函数：调用 LLM 获取响应

    封装 LLM 调用逻辑，统一处理 SystemMessage 和 HumanMessage 的构建。

    Args:
        system_prompt: 系统提示词，定义 LLM 的角色和行为
        user_prompt: 用户提示词，包含具体的任务内容

    Returns:
        str: LLM 返回的响应内容（去除首尾空白）
    """
    model = get_chat_model()
    response = model.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
    )
    return str(response.content).strip()


# ==================== 学业辅导服务 ====================

def tutor(question: str, subject: str | None = None, level: str = "中学") -> dict[str, Any]:
    """
    学业辅导服务

    根据学生的问题、学科和学习阶段，提供详细的解答和指导。

    Args:
        question: 学生提出的问题
        subject: 学科（可选，默认为 None）
        level: 学习阶段（默认"中学"）

    Returns:
        dict: 包含解答内容、提供者和模拟标记的结果
    """
    settings = get_settings()

    # 如果配置为 fake 模式，返回模拟数据
    if settings.llm_provider == "fake":
        answer = (
            f"【问题分析】\n你提出的是{subject or '综合'}学科问题：{question}\n\n"
            "【解题思路】\n1. 先找出题目中的已知条件与目标。\n"
            "2. 选择对应概念或公式。\n3. 分步骤推导，并检查单位与结论。\n\n"
            "【举一反三】\n尝试改变一个已知条件，观察解题步骤是否仍然成立。"
        )
        return {"answer": answer, "provider": "fake", "is_simulated": True}

    # 调用真实 LLM 生成解答
    answer = _invoke(
        "你是一位耐心严谨的教师。请分为问题分析、步骤讲解、易错点和举一反三回答；不确定时明确说明。",
        f"学习阶段：{level}\n学科：{subject or '未指定'}\n问题：{question}",
    )
    return {"answer": answer, "provider": get_chat_model_name(), "is_simulated": False}


# ==================== 课件大纲生成服务 ====================

def create_presentation_outline(
    topic: str,
    audience: str = "中学生",
    slide_count: int = 10,
) -> dict[str, Any]:
    """
    课件大纲生成服务

    根据主题、受众和页数，生成课件的逐页大纲。

    Args:
        topic: 课件主题
        audience: 目标受众（默认"中学生"）
        slide_count: 课件页数（默认10页）

    Returns:
        dict: 包含课件标题、受众、大纲内容和模拟标记的结果
    """
    settings = get_settings()

    # 如果配置为 fake 模式，返回模拟数据
    if settings.llm_provider == "fake":
        slides = [
            {"index": 1, "title": topic, "content": "课程主题、学习目标与导入问题"},
            {"index": 2, "title": "学习目标", "content": "明确本节课需要理解和掌握的内容"},
            {"index": 3, "title": "核心概念", "content": f"解释 {topic} 的定义与关键术语"},
            {"index": 4, "title": "原理拆解", "content": "通过步骤、图示建议和因果关系解释原理"},
            {"index": 5, "title": "示例讲解", "content": "提供一个贴近学习阶段的典型示例"},
            {"index": 6, "title": "课堂互动", "content": "设置讨论问题或快速判断题"},
            {"index": 7, "title": "易错点", "content": "列出常见误区及纠正方法"},
            {"index": 8, "title": "练习任务", "content": "安排由浅入深的课堂练习"},
            {"index": 9, "title": "知识总结", "content": "使用结构图回顾重点"},
            {"index": 10, "title": "课后拓展", "content": "布置实践任务与延伸阅读"},
        ][:slide_count]
        return {
            "title": topic,
            "audience": audience,
            "slides": slides,
            "outline": "\n\n".join(
                f"第 {slide['index']} 页｜{slide['title']}\n{slide['content']}" for slide in slides
            ),
            "provider": "fake",
            "is_simulated": True,
        }

    # 调用真实 LLM 生成课件大纲
    outline = _invoke(
        "你是一位教学课件设计专家。请输出逐页课件大纲，每页包含标题、核心内容、教师讲解提示和视觉建议。",
        f"主题：{topic}\n受众：{audience}\n页数：{slide_count}",
    )
    return {
        "title": topic,
        "audience": audience,
        "outline": outline,
        "slides": [],
        "provider": get_chat_model_name(),
        "is_simulated": False,
    }


# ==================== 作业批改服务 ====================

def grade_assignment(
    content: str,
    rubric: str | None = None,
    max_score: int = 100,
) -> dict[str, Any]:
    """
    作业批改服务

    根据作业内容和评分标准，提供诊断性评分和改进建议。

    Args:
        content: 作业内容
        rubric: 评分标准（可选）
        max_score: 满分（默认100分）

    Returns:
        dict: 包含分数、反馈结果和模拟标记的结果
    """
    settings = get_settings()

    # 如果配置为 fake 模式，返回模拟数据
    if settings.llm_provider == "fake":
        # 根据作业内容长度计算完成度，进而生成模拟分数
        completeness = min(len(content.strip()) / 200, 1.0)
        score = max(50, round(max_score * (0.6 + 0.25 * completeness)))
        result = (
            f"诊断性评分：{score}/{max_score}\n\n"
            "优点：已提交有效作业内容，表达具有基本结构。\n"
            "改进建议：补充关键推理过程、核对事实依据，并在结尾总结核心结论。\n"
            "说明：当前为测试模式评分，正式成绩需由教师复核。"
        )
        return {
            "score": score,
            "max_score": max_score,
            "result": result,
            "requires_teacher_review": True,
            "provider": "fake",
            "is_simulated": True,
        }

    # 调用真实 LLM 进行作业批改
    feedback = _invoke(
        "你是一位审慎的作业助评教师。根据评分标准给出诊断性分数、优点、问题、修改建议；不得声称代替教师最终评分。",
        f"满分：{max_score}\n评分标准：{rubric or '内容正确、论证清晰、表达规范'}\n作业：\n{content}",
    )
    return {
        "score": None,
        "max_score": max_score,
        "result": feedback,
        "requires_teacher_review": True,
        "provider": get_chat_model_name(),
        "is_simulated": False,
    }


# ==================== 预习材料生成服务 ====================

def generate_prep_materials(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str],
    student_level: str = "average",
) -> dict[str, Any]:
    """
    预习材料生成服务

    根据学科、年级、章节和知识点，生成个性化的预习材料。

    Args:
        subject: 学科
        grade: 年级
        chapter: 章节
        knowledge_points: 知识点列表
        student_level: 学生水平（默认"average"）

    Returns:
        dict: 包含预习材料、预热题目和阅读清单的结果
    """
    settings = get_settings()

    # 如果配置为 fake 模式，返回模拟数据
    if settings.llm_provider == "fake":
        return {
            "subject": subject,
            "grade": grade,
            "chapter": chapter,
            "materials": [
                {"title": f"{chapter}预习视频", "content": "基础概念讲解视频", "material_type": "video", "estimated_time_minutes": 5},
                {"title": f"{chapter}阅读材料", "content": "相关背景知识阅读", "material_type": "text", "estimated_time_minutes": 8},
            ],
            "warmup_questions": [
                {"content": f"{chapter}基础概念选择题", "options": ["A.选项1", "B.选项2"], "answer": "A", "explanation": "答案解析"},
            ],
            "reading_list": [
                {"title": "推荐阅读1", "type": "article", "description": "相关文章", "estimated_time_minutes": 10},
            ],
            "provider": "fake",
            "is_simulated": True,
        }

    # 调用真实 LLM 生成预习材料
    result = _invoke(
        "你是一位专业的教育内容设计师，擅长为不同年级学生设计个性化预习材料。请生成预习材料、预热题目和阅读清单。",
        f"学科：{subject}\n年级：{grade}\n章节：{chapter}\n知识点：{', '.join(knowledge_points)}\n学生水平：{student_level}",
    )
    return {
        "subject": subject,
        "grade": grade,
        "chapter": chapter,
        "result": result,
        "provider": get_chat_model_name(),
        "is_simulated": False,
    }


# ==================== 课堂互动活动生成服务 ====================

def generate_classroom_activities(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str],
    duration_minutes: int = 45,
) -> dict[str, Any]:
    """
    课堂互动活动生成服务

    根据学科、年级、章节和知识点，设计课堂互动活动。

    Args:
        subject: 学科
        grade: 年级
        chapter: 章节
        knowledge_points: 知识点列表
        duration_minutes: 课堂时长（默认45分钟）

    Returns:
        dict: 包含互动活动列表的结果
    """
    settings = get_settings()

    # 如果配置为 fake 模式，返回模拟数据
    if settings.llm_provider == "fake":
        return {
            "subject": subject,
            "grade": grade,
            "chapter": chapter,
            "activities": [
                {"activity_type": "quiz", "title": "随堂测验", "description": "知识点快速检测", "duration_minutes": 10},
                {"activity_type": "poll", "title": "观点投票", "description": "收集学生意见", "duration_minutes": 5},
                {"activity_type": "discussion", "title": "小组讨论", "description": "深入思考问题", "duration_minutes": 15},
            ],
            "provider": "fake",
            "is_simulated": True,
        }

    # 调用真实 LLM 生成课堂互动活动
    result = _invoke(
        "你是一位专业的课堂互动设计专家，擅长设计测验、投票和讨论活动。"
        "方案必须可直接执行；不得虚构试用经历、准确率、参与率、研究结论或未提供的事实；"
        "不要声称可以提供当前系统并未生成的附件。",
        f"学科：{subject}\n年级：{grade}\n章节：{chapter}\n知识点：{', '.join(knowledge_points)}\n课堂时长：{duration_minutes}分钟",
    )
    return {
        "subject": subject,
        "grade": grade,
        "chapter": chapter,
        "result": result,
        "provider": get_chat_model_name(),
        "is_simulated": False,
    }


# ==================== 错题分析服务 ====================

def analyze_mistake(
    subject: str,
    chapter: str,
    knowledge_point: str,
    question_content: str,
    question_type: str,
    correct_answer: str,
    student_answer: str,
) -> dict[str, Any]:
    """
    错题分析服务

    分析学生的错误原因，给出改进建议和复习日期。

    Args:
        subject: 学科
        chapter: 章节
        knowledge_point: 知识点
        question_content: 题目内容
        question_type: 题型
        correct_answer: 正确答案
        student_answer: 学生答案

    Returns:
        dict: 包含错误类型、分析、改进建议和模拟标记的结果
    """
    settings = get_settings()

    # 如果配置为 fake 模式，返回模拟数据
    if settings.llm_provider == "fake":
        return {
            "error_type": "概念理解错误",
            "error_analysis": "对基础概念理解不够深入，建议加强复习。",
            "improvement_suggestions": ["复习基础概念", "多做练习题"],
            "recommended_review_date": "3天后",
            "provider": "fake",
            "is_simulated": True,
        }

    # 调用真实 LLM 进行错题分析
    result = _invoke(
        "你是一位专业的教育诊断专家，擅长分析学生的错误原因并给出改进建议。",
        f"学科：{subject}\n章节：{chapter}\n知识点：{knowledge_point}\n题目：{question_content}\n题型：{question_type}\n正确答案：{correct_answer}\n学生答案：{student_answer}",
    )
    return {
        "result": result,
        "provider": get_chat_model_name(),
        "is_simulated": False,
    }
