"""
通用 API 响应工具模块

本模块提供统一的 API 响应格式和错误处理工具，确保所有接口返回一致的响应结构。

核心功能：
1. success_response: 生成成功响应
2. error_response: 生成错误响应
3. ErrorBody 和 ErrorResponse: 定义错误响应的 Pydantic 模型

设计特点：
- 所有响应都包含 request_id，便于追踪和日志关联
- 成功响应包含 timestamp，记录响应时间
- 错误响应包含 code、message 和 details 字段，便于前端处理和调试
"""

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel

# 导入请求上下文工具，用于获取 request_id
from ..core.request_context import get_request_id


class ErrorBody(BaseModel):
    """
    错误信息体模型

    Fields:
        code: 错误码，用于前端识别错误类型
        message: 错误消息，用于用户展示
        details: 错误详情，用于调试（可选）
    """
    code: str
    message: str
    details: Any | None = None


class ErrorResponse(BaseModel):
    """
    错误响应模型

    Fields:
        success: 固定为 False，表示请求失败
        error: 错误信息体
        request_id: 请求 ID，用于日志追踪
    """
    success: bool = False
    error: ErrorBody
    request_id: str


def success_response(data: Any) -> dict[str, Any]:
    """
    生成成功响应

    统一的成功响应格式，包含数据、请求 ID 和时间戳。

    Args:
        data: 响应数据，可以是任意类型

    Returns:
        dict: 标准化的成功响应
            - success: True
            - data: 响应数据
            - request_id: 当前请求的唯一标识
            - timestamp: UTC 时间戳（ISO 格式）
    """
    return {
        "success": True,
        "data": data,
        "request_id": get_request_id(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def error_response(
    code: str,
    message: str,
    details: Any | None = None,
    request_id: str | None = None,
) -> dict[str, Any]:
    """
    生成错误响应

    统一的错误响应格式，包含错误码、消息和请求 ID。

    Args:
        code: 错误码，如 "model_unavailable"、"resource_not_found"
        message: 错误消息，面向用户的描述
        details: 错误详情，面向开发者的调试信息（可选）
        request_id: 请求 ID，如果未提供则从上下文获取（可选）

    Returns:
        dict: 标准化的错误响应
            - success: False
            - error: 包含 code、message 和 details 的字典
            - request_id: 请求 ID
    """
    return {
        "success": False,
        "error": {"code": code, "message": message, "details": details},
        "request_id": request_id or get_request_id(),
    }