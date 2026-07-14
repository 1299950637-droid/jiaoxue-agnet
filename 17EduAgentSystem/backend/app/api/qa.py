"""
实时答疑 API 模块

本模块提供实时答疑的 HTTP 接口，支持多轮对话和知识库上传。

核心功能：
1. 创建对话（create_conversation）
2. 发送消息（send_message）
3. 获取对话详情（get_conversation）
4. 上传知识（upload_knowledge）
5. 列出对话（list_conversations）
6. 删除对话（delete_conversation）

设计特点：
- 使用 LangGraph 智能体实现多轮对话能力
- 支持自定义知识库上传，增强答疑准确性
- 支持双版本路由（标准路由和 Legacy 路由）
- 使用 conversation_id 标识对话会话
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

# 导入 QA 智能体的服务函数
from ..agents.qa.service import (
    create_conversation,
    delete_conversation,
    get_conversation,
    list_conversations,
    send_message,
    upload_knowledge,
)
# 导入异常类
from ..core.exceptions import ResourceNotFoundError
# 导入响应格式化工具
from ..schemas.common import success_response


# 创建标准路由（v1 版本），前缀为 /qa/conversations，标签为 "实时答疑"
router = APIRouter(prefix="/qa/conversations", tags=["实时答疑"])
# 创建 Legacy 路由（兼容旧前端），前缀为 /qa，标签为 "实时答疑"
legacy_router = APIRouter(prefix="/qa", tags=["实时答疑"])


# ==================== 请求模型定义 ====================

class MessageRequest(BaseModel):
    """
    发送消息请求模型

    Fields:
        conversation_id: 对话会话 ID
        question: 问题内容（1-5000字符）
    """
    conversation_id: str
    question: str = Field(min_length=1, max_length=5000)


class KnowledgeEntry(BaseModel):
    """
    知识条目模型

    Fields:
        id: 知识条目 ID（可选，系统自动生成）
        content: 知识内容（1-20000字符）
        metadata: 元数据（可选，如来源、分类等）
    """
    id: Optional[str] = None
    content: str = Field(min_length=1, max_length=20000)
    metadata: Optional[Dict[str, Any]] = None


class UploadKnowledgeRequest(BaseModel):
    """
    上传知识请求模型

    Fields:
        conversation_id: 对话会话 ID
        entries: 知识条目列表
    """
    conversation_id: str
    entries: List[KnowledgeEntry]


class ConversationRequest(BaseModel):
    """
    对话请求模型（用于获取和删除对话）

    Fields:
        conversation_id: 对话会话 ID
    """
    conversation_id: str


# ==================== API 接口定义 ====================

@router.post("")
@legacy_router.post("/create")
async def api_create_conversation():
    """
    创建对话接口

    创建一个新的实时答疑对话会话，返回 conversation_id。

    支持的路由：
    - POST /api/v1/qa/conversations（标准路由）
    - POST /api/qa/create（Legacy 路由）

    Returns:
        dict: 包含 conversation_id 的标准化响应
    """
    return success_response(create_conversation())


@router.post("/message")
@legacy_router.post("/message")
async def api_send_message(req: MessageRequest):
    """
    发送消息接口

    在指定的对话中发送问题，获取智能体的回答。

    支持的路由：
    - POST /api/v1/qa/conversations/message（标准路由）
    - POST /api/qa/message（Legacy 路由）

    Args:
        req: 发送消息请求参数

    Returns:
        dict: 包含回答的标准化响应

    Raises:
        ResourceNotFoundError: 当对话不存在时抛出
    """
    # 使用 run_in_threadpool 运行同步的发送消息函数
    result = await run_in_threadpool(send_message, req.conversation_id, req.question)
    # 如果返回结果包含 error 字段，说明对话不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.post("/detail")
@legacy_router.post("/detail")
async def api_get_conversation(req: ConversationRequest):
    """
    获取对话详情接口

    根据 conversation_id 获取对话的完整历史记录。

    支持的路由：
    - POST /api/v1/qa/conversations/detail（标准路由）
    - POST /api/qa/detail（Legacy 路由）

    Args:
        req: 对话请求参数

    Returns:
        dict: 包含对话详情的标准化响应

    Raises:
        ResourceNotFoundError: 当对话不存在时抛出
    """
    result = get_conversation(req.conversation_id)
    # 如果返回结果包含 error 字段，说明对话不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.post("/upload")
@legacy_router.post("/upload")
async def api_upload_knowledge(req: UploadKnowledgeRequest):
    """
    上传知识接口

    向指定对话上传自定义知识条目，智能体在回答时会参考这些知识。

    支持的路由：
    - POST /api/v1/qa/conversations/upload（标准路由）
    - POST /api/qa/upload（Legacy 路由）

    Args:
        req: 上传知识请求参数

    Returns:
        dict: 上传结果的标准化响应

    Raises:
        ResourceNotFoundError: 当对话不存在时抛出
    """
    # 将 Pydantic 模型转换为字典
    entries = [entry.model_dump() for entry in req.entries]
    # 调用上传知识函数
    result = upload_knowledge(req.conversation_id, entries)
    # 如果返回结果包含 error 字段，说明对话不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)


@router.get("/list")
@legacy_router.get("/list")
async def api_list_conversations():
    """
    列出对话接口

    获取当前用户的所有对话列表。

    支持的路由：
    - GET /api/v1/qa/conversations/list（标准路由）
    - GET /api/qa/list（Legacy 路由）

    Returns:
        dict: 包含对话列表的标准化响应
    """
    return success_response(list_conversations())


@router.delete("/delete")
@legacy_router.delete("/delete")
async def api_delete_conversation(req: ConversationRequest):
    """
    删除对话接口

    根据 conversation_id 删除指定的对话。

    支持的路由：
    - DELETE /api/v1/qa/conversations/delete（标准路由）
    - DELETE /api/qa/delete（Legacy 路由）

    Args:
        req: 对话请求参数

    Returns:
        dict: 删除结果的标准化响应

    Raises:
        ResourceNotFoundError: 当对话不存在时抛出
    """
    result = delete_conversation(req.conversation_id)
    # 如果返回结果包含 error 字段，说明对话不存在
    if "error" in result:
        raise ResourceNotFoundError(result["error"])
    return success_response(result)