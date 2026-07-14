"""
HTTP 中间件模块

本模块定义了应用使用的 HTTP 中间件，用于处理请求的通用逻辑，
如请求追踪、日志记录、性能监控等。

核心中间件：
1. request_context_middleware - 请求上下文中间件
   - 为每个请求生成唯一的 request_id
   - 将 request_id 存储到请求状态和上下文变量中
   - 记录请求处理时间（性能监控）
   - 在响应头中返回 request_id
"""

import time
import uuid

from fastapi import Request

# 导入日志模块
from .logging import get_logger
# 导入请求上下文（用于跨线程传递 request_id）
from .request_context import request_id_context
#中间件就是在请求到达业务代码之前和之后，做一些通用的、统一的处理工作。
# 初始化模块级日志记录器
logger = get_logger(__name__)


async def request_context_middleware(request: Request, call_next):
    """
    请求上下文中间件

    为每个 HTTP 请求提供统一的上下文管理，主要功能：
    1. 生成或获取请求 ID（request_id），用于全链路追踪
    2. 将 request_id 存储到请求状态（request.state）中，方便后续访问
    3. 将 request_id 设置到上下文变量中，支持跨函数/线程访问
    4. 记录请求处理耗时（性能监控）
    5. 在响应头中返回 request_id，便于客户端追踪

    请求 ID 的来源优先级：
    1. 请求头中的 X-Request-ID（如果客户端已提供）
    2. 自动生成的 UUID（格式：req_<hex>）

    Args:
        request: FastAPI 请求对象
        call_next: 下一个中间件或路由处理函数

    Returns:
        Response: 处理后的响应对象，包含 X-Request-ID 响应头
    """
    # 生成或获取请求 ID：优先使用请求头中的 X-Request-ID，否则生成新的 UUID
    request_id = request.headers.get("X-Request-ID") or f"req_{uuid.uuid4().hex}"

    # 将 request_id 存储到请求状态中，方便后续中间件和路由函数访问
    request.state.request_id = request_id

    # 将 request_id 设置到上下文变量中，支持跨函数/线程访问
    # 这对于异步场景和后台任务非常重要，可以确保日志中包含正确的 request_id
    token = request_id_context.set(request_id)

    # 记录请求开始时间（用于计算处理耗时）
    started = time.perf_counter()

    try:
        # 调用下一个中间件或路由处理函数
        response = await call_next(request)

        # 在响应头中添加 request_id，便于客户端追踪
        response.headers["X-Request-ID"] = request_id

        # 返回响应
        return response
    finally:
        # 计算请求处理耗时（毫秒）
        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)

        # 记录请求完成日志，包含关键信息：
        # - request_id: 请求唯一标识
        # - method: HTTP 方法（GET/POST/PUT/DELETE 等）
        # - path: 请求路径
        # - latency_ms: 处理耗时（毫秒）
        logger.bind(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            latency_ms=elapsed_ms,
        ).info("request_completed")

        # 重置上下文变量，避免影响后续请求
        request_id_context.reset(token)