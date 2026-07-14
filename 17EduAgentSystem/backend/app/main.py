"""
FastAPI 应用工厂模块

本模块负责创建和配置整个教育智能体系统的后端服务，采用应用工厂模式，
便于测试和多环境部署。

核心功能：
1. 初始化应用配置和日志系统
2. 注册中间件（CORS、请求上下文）
3. 注册全局异常处理器
4. 注册所有 API 路由
5. 提供应用启动入口

设计原则：
- 工厂模式：通过 create_app() 函数创建应用实例，支持传入自定义配置
- 分层架构：配置、中间件、路由、异常处理分离
- 统一响应：所有响应都经过 success_response/error_response 包装
- 请求追踪：通过 request_id 实现全链路追踪
"""

from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# 导入 API 路由模块（Controller 层）
from .api import catalog, exam, explainer, knowledge_base, outline, planner, qa, teaching_tools
# 导入配置管理模块
from .core.config import Settings, get_settings
# 导入自定义异常
from .core.exceptions import AppError
# 导入日志模块
from .core.logging import get_logger, setup_logging
# 导入中间件
from .core.middleware import request_context_middleware
# 导入响应格式化工具
from .schemas.common import error_response, success_response

# 初始化模块级日志记录器
logger = get_logger(__name__)


def _register_exception_handlers(app: FastAPI) -> None:
    """
    注册全局异常处理器

    为应用添加统一的异常处理逻辑，确保所有异常都返回标准化的错误响应格式，
    包含错误码、错误信息和请求 ID，便于前端处理和问题追踪。

    处理的异常类型：
    1. AppError - 应用自定义异常
    2. RequestValidationError - Pydantic 参数验证失败
    3. HTTPException - FastAPI 内置 HTTP 异常
    4. Exception - 未捕获的通用异常

    Args:
        app: FastAPI 应用实例
    """

    def request_id_for(request: Request) -> str:
        """
        从请求对象中获取请求 ID

        请求 ID 在 request_context_middleware 中间件中设置，用于全链路追踪。
        如果未找到，则返回 "unknown"。

        Args:
            request: FastAPI 请求对象

        Returns:
            str: 请求 ID
        """
        return getattr(request.state, "request_id", "unknown")

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        """
        处理应用自定义异常

        AppError 是业务层抛出的异常，包含特定的错误码和错误信息，
        直接返回给前端，不记录日志（因为业务异常通常是预期的）。

        Args:
            request: FastAPI 请求对象
            exc: 应用自定义异常实例

        Returns:
            JSONResponse: 标准化错误响应
        """
        return JSONResponse(
            status_code=exc.status_code,
            content=jsonable_encoder(
                error_response(exc.code, exc.message, request_id=request_id_for(request))
            ),#jsonable_encoder 的作用 ：把 error_response() 返回的字典转换成 JSON 格式。
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError):
        """
        处理请求参数验证失败异常

        Pydantic 在验证请求参数时如果失败，会抛出 RequestValidationError，
        这里将其转换为标准化的错误响应，包含详细的验证错误信息。

        Args:
            request: FastAPI 请求对象
            exc: 参数验证异常实例

        Returns:
            JSONResponse: 标准化错误响应，状态码 422
        """
        return JSONResponse(
            status_code=422,
            content=jsonable_encoder(
                error_response(
                    "VALIDATION_ERROR",
                    "请求参数不符合要求",
                    exc.errors(),
                    request_id_for(request),
                )
            ),
        )

    @app.exception_handler(HTTPException)
    async def http_error_handler(request: Request, exc: HTTPException):
        """
        处理 FastAPI 内置 HTTP 异常

        HTTPException 是 FastAPI 框架内部抛出的异常，例如路由不存在（404）、
        权限不足（403）等，这里将其转换为标准化的错误响应。

        Args:
            request: FastAPI 请求对象
            exc: HTTP 异常实例

        Returns:
            JSONResponse: 标准化错误响应
        """
        message = exc.detail if isinstance(exc.detail, str) else "请求处理失败"
        return JSONResponse(
            status_code=exc.status_code,
            content=jsonable_encoder(
                error_response(
                    f"HTTP_{exc.status_code}", message, request_id=request_id_for(request)
                )
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception):
        """
        处理未捕获的通用异常

        这是最后的异常处理防线，捕获所有未被处理的异常，记录错误日志，
        并返回通用的错误信息给前端（不暴露内部细节）。

        Args:
            request: FastAPI 请求对象
            exc: 未捕获的异常实例

        Returns:
            JSONResponse: 标准化错误响应，状态码 500
        """
        logger.exception("unhandled_request_error")
        return JSONResponse(
            status_code=500,
            content=jsonable_encoder(
                error_response(
                    "INTERNAL_ERROR",
                    "服务器内部错误，请稍后重试",
                    request_id=request_id_for(request),
                )
            ),
        )


def _register_routes(app: FastAPI) -> None:
    """
    注册所有 API 路由

    将各个功能模块的路由注册到应用中，采用双版本路由策略：
    - Legacy 路由 (/api)：兼容旧前端，不显示在 API 文档中
    - 标准路由 (/api/v1)：新版本 API，显示在文档中

    同时注册健康检查接口，用于服务监控和 Kubernetes 探针。

    Args:
        app: FastAPI 应用实例
    """
    # 定义所有功能模块的路由列表
    modules = (catalog, outline, planner, qa, explainer, exam, teaching_tools, knowledge_base)

    for module in modules:
        # 注册 Legacy 路由（兼容旧前端），不包含在 API 文档中
        app.include_router(module.legacy_router, prefix="/api", include_in_schema=False)
        # 注册标准路由（新版本），包含在 API 文档中
        router = module.router
        app.include_router(router, prefix="/api/v1")

    @app.get("/api/health", tags=["系统"], include_in_schema=False)
    @app.get("/api/v1/health", tags=["系统"])
    async def health_check() -> Dict[str, Any]:
        """
        健康检查接口

        返回服务的健康状态、版本信息、LLM 配置和可用模块列表，
        用于服务监控和运维排查。

        Returns:
            Dict[str, Any]: 健康检查信息，包含状态、版本、LLM 配置等
        """
        return success_response(
            {
                "status": "healthy",
                "service": "education-agent-system",
                "version": app.version,
                "llm_provider": app.state.settings.llm_provider,
                "simulation_mode": app.state.settings.llm_provider == "fake",
                "modules": [
                    "outline", "planner", "qa", "explainer", "exam",
                    "tutoring", "presentations", "grading", "prep",
                    "classroom", "mistake-analysis",
                ],
            }
        )

    @app.get("/health/live", tags=["系统"])
    async def liveness() -> Dict[str, str]:
        """
        Kubernetes 存活探针接口

        返回简单的 "ok" 状态，用于 Kubernetes 健康检查，
        判断服务是否存活。

        Returns:
            Dict[str, str]: {"status": "ok"}
        """
        return {"status": "ok"}


def create_app(settings: Settings | None = None) -> FastAPI:
    """
    应用工厂函数

    创建并配置 FastAPI 应用实例，是整个应用的核心入口。

    配置流程：
    1. 加载配置（优先使用传入的配置，否则从环境变量加载）
    2. 安全检查（生产环境禁止 CORS_ORIGINS=*）
    3. 初始化日志系统
    4. 定义应用生命周期（启动/停止时的操作）
    5. 创建 FastAPI 实例
    6. 注册中间件（请求上下文、CORS）
    7. 注册异常处理器
    8. 注册路由
    9. 返回应用实例

    Args:
        settings: 可选的配置对象，用于测试时传入自定义配置

    Returns:
        FastAPI: 配置完成的应用实例

    Raises:
        RuntimeError: 生产环境配置了 CORS_ORIGINS=*
    """
    # 加载配置：优先使用传入的配置，否则从环境变量加载
    settings = settings or get_settings()

    # 安全检查：生产环境禁止配置 CORS_ORIGINS=*
    if settings.is_production and "*" in settings.cors_origins:
        raise RuntimeError("生产环境禁止配置 CORS_ORIGINS=*")

    # 初始化日志系统
    setup_logging(
        log_level=settings.log_level,
        log_file=settings.log_file,
        rotation=settings.log_rotation,
        retention=settings.log_retention,
    )

    # 定义应用生命周期
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """
        应用生命周期管理

        在应用启动时记录日志，在应用停止时也记录日志，
        便于追踪服务的启停时间和环境信息。

        Args:
            app: FastAPI 应用实例
        """
        # 应用启动时执行
        logger.bind(environment=settings.app_env).info("application_started")
        yield
        # 应用停止时执行
        logger.info("application_stopped")

    # 根据配置决定是否启用 API 文档
    docs_url = "/docs" if settings.docs_enabled else None

    # 创建 FastAPI 应用实例
    app = FastAPI(
        title=settings.app_name,
        description="课程大纲、学习规划、实时答疑、知识讲解和智能出卷的统一服务",
        version=settings.app_version,
        docs_url=docs_url,
        redoc_url="/redoc" if settings.docs_enabled else None,
        lifespan=lifespan,
    )

    # 将配置对象存储到应用状态中，方便全局访问
    app.state.settings = settings

    # 注册请求上下文中间件（设置 request_id、记录请求时间等）
    app.middleware("http")(request_context_middleware)

    # 注册 CORS 中间件（处理跨域请求）
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials="*" not in settings.cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID", "Idempotency-Key"],
    )

    # 注册全局异常处理器
    _register_exception_handlers(app)

    # 注册所有 API 路由
    _register_routes(app)

    return app


# 创建应用实例（全局单例）
app = create_app()


if __name__ == "__main__":
    """
    应用启动入口

    当直接运行此文件时，使用 Uvicorn 启动服务，
    适用于开发环境。生产环境通常使用 Gunicorn + Uvicorn 启动。

    启动参数从环境变量读取：
    - app_host: 监听地址（默认 0.0.0.0）
    - app_port: 监听端口（默认 8000）
    - app_reload: 是否开启热重载（默认 False）
    """
    import uvicorn

    # 加载运行时配置
    runtime = get_settings()

    # 启动 Uvicorn 服务器
    uvicorn.run(
        "backend.app.main:app",
        host=runtime.app_host,
        port=runtime.app_port,
        reload=runtime.app_reload,
    )
