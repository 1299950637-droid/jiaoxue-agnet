"""
请求上下文模块

本模块提供了请求作用域的标识符管理，用于在异步环境中跨函数/线程传递请求信息。

核心功能：
1. request_id_context - 请求 ID 的上下文变量
2. get_request_id() - 获取当前请求 ID

设计原理：
- 使用 Python 的 contextvars 模块实现上下文变量
- 上下文变量在异步环境中自动隔离，每个请求有独立的上下文
- 允许在不传递参数的情况下访问请求 ID

使用场景：
- 日志记录：在日志中自动包含请求 ID
- 异常处理：在异常响应中包含请求 ID
- 追踪调试：全链路追踪请求处理过程

工作流程：
1. 请求进入时，middleware 设置 request_id_context
2. 后续调用的任何函数都可以通过 get_request_id() 获取请求 ID
3. 请求结束时，middleware 重置上下文变量
"""

# 导入 contextvars 模块，用于创建上下文变量
from contextvars import ContextVar


# 请求 ID 上下文变量
# ContextVar 是 Python 3.7+ 引入的上下文变量，用于在异步环境中共享数据
# 默认值为 "unknown"，表示如果没有设置请求 ID，则返回 "unknown"
request_id_context: ContextVar[str] = ContextVar("request_id", default="unknown")


def get_request_id() -> str:
    """
    获取当前请求 ID

    从上下文变量中获取当前请求的 ID，用于日志记录和追踪。

    Returns:
        str: 当前请求 ID，如果未设置则返回 "unknown"

    Example:
        from .request_context import get_request_id

        def my_function():
            request_id = get_request_id()
            logger.info(f"Processing request {request_id}")
    """
    return request_id_context.get()