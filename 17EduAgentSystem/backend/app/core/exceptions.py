"""
业务安全异常模块

本模块定义了应用使用的自定义异常类，用于区分业务异常和系统异常。

设计原则：
- 业务异常：可以安全地返回给客户端，包含明确的错误码和错误信息
- 系统异常：内部细节必须保留在服务器日志中，不暴露给客户端

异常分类：
1. AppError - 基础业务异常类
2. ResourceNotFoundError - 资源未找到异常（404）
3. ModelUnavailableError - LLM 模型不可用异常（503）

所有业务异常都会被 main.py 中的全局异常处理器捕获，转换为标准化的错误响应。
"""


class AppError(Exception):
    """
    应用基础业务异常类

    所有业务层抛出的异常都应该继承自此类，包含以下属性：
    - code: 错误码（用于前端判断和处理）
    - message: 错误信息（可以安全地返回给客户端）
    - status_code: HTTP 状态码（默认 400）

    设计目的：
    - 统一业务异常的格式
    - 区分业务异常和系统异常
    - 便于全局异常处理器统一处理

    Args:
        code: 错误码（如 "VALIDATION_ERROR"、"RESOURCE_NOT_FOUND"）
        message: 错误信息（用户友好的提示）
        status_code: HTTP 状态码（默认 400）

    Example:
        raise AppError("INVALID_INPUT", "参数格式不正确", 400)
    """

    def __init__(self, code: str, message: str, status_code: int = 400):
        super().__init__(message)
        self.code = code          # 错误码
        self.message = message    # 错误信息
        self.status_code = status_code  # HTTP 状态码


class ResourceNotFoundError(AppError):
    """
    资源未找到异常

    当请求的资源不存在时抛出此异常，对应 HTTP 状态码 404。

    Args:
        message: 错误信息（默认 "请求的资源不存在"）

    Example:
        raise ResourceNotFoundError("用户不存在")
    """

    def __init__(self, message: str = "请求的资源不存在"):
        super().__init__("RESOURCE_NOT_FOUND", message, 404)


class ModelUnavailableError(AppError):
    """
    LLM 模型不可用异常

    当 LLM 服务暂时不可用时抛出此异常，对应 HTTP 状态码 503（Service Unavailable）。

    Args:
        message: 错误信息（默认 "模型服务暂时不可用，请稍后重试"）

    Example:
        raise ModelUnavailableError("LLM 服务超时")
    """

    def __init__(self, message: str = "模型服务暂时不可用，请稍后重试"):
        super().__init__("LLM_UNAVAILABLE", message, 503)

#