"""
应用配置管理模块

本模块负责从环境变量加载应用配置，采用 Pydantic Settings 实现类型安全的配置管理。

核心功能：
1. 定义所有配置项的类型和默认值
2. 支持从 .env 文件和环境变量加载配置
3. 提供配置项的验证逻辑
4. 使用 lru_cache 确保配置单例

设计原则：
- 单一数据源：所有配置都在这里定义
- 类型安全：使用 Pydantic 进行类型验证
- 环境隔离：支持 development/test/production 三种环境
- 配置热加载：通过 lru_cache 实现配置的懒加载和缓存
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# 计算项目根目录路径：当前文件向上三级目录（app/core/config.py -> app/core -> app -> backend -> 项目根目录）
PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    # 但由于它继承了
    # BaseSettings，所以额外具备：
    # 自动读取环境变量。
    # 自动读取.env。
    # 自动转换数据类型。
    # 自动检查配置是否合法。
    """
    运行时配置类

    所有应用配置的单一数据源，使用 Pydantic Settings 实现：
    - 配置项自动从 .env 文件和环境变量加载
    - 支持类型验证和默认值
    - 提供属性方法获取派生配置

    配置项分类：
    1. 应用基础配置（名称、版本、环境、端口等）
    2. 网络配置（CORS、超时等）
    3. LLM 配置（提供商、模型、参数等）
    4. 日志配置（级别、文件、滚动策略等）
    """

    # Pydantic Settings 配置

    # 系统环境变量
    #     ↓ 覆盖
    # .env 文件
    #     ↓ 覆盖
    # 代码默认值
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",  # 指定 .env 文件路径
        env_file_encoding="utf-8",       # 文件编码
        case_sensitive=False,            # 环境变量不区分大小写
        extra="ignore",                  # 忽略未定义的配置项
    )

    # ==================== 应用基础配置 ====================
    app_name: str = "教育智能体系统 API"           # 应用名称
    app_version: str = "2.1.0"                      # 应用版本号
    app_env: Literal["development", "test", "production"] = "development"  # 运行环境
    app_host: str = "0.0.0.0"                       # 监听地址（0.0.0.0 表示监听所有网络接口）
    app_port: int = Field(default=8000, ge=1, le=65535)  # 监听端口（范围 1-65535）
    app_reload: bool = False                        # 是否开启热重载（开发环境使用）
    docs_enabled: bool = True                       # 是否启用 API 文档（/docs 和 /redoc）

    # ==================== 网络配置 ====================
    cors_origins: list[str] = Field(                # CORS 允许的来源列表
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173", "http://[::1]:5173"]
    )
    request_timeout_seconds: float = Field(default=120.0, gt=0)  # 请求超时时间（秒）

    # ==================== LLM 配置 ====================
    llm_provider: Literal["tongyi", "ollama", "fake"] = "tongyi"  # LLM 提供商（tongyi=通义千问，ollama=本地 Ollama，fake=测试模式）
    llm_model: str = "qwen-plus"                           # LLM 模型名称
    llm_temperature: float = Field(default=0.7, ge=0.0, le=2.0)  # 温度参数（控制输出随机性）
    llm_max_tokens: int | None = Field(default=512, ge=1)       # 最大输出 token 数
    llm_streaming: bool = False                        # 是否启用流式输出
    llm_timeout_seconds: float = Field(default=60.0, gt=0)      # LLM 请求超时时间（秒）
    llm_max_retries: int = Field(default=2, ge=0, le=5)         # LLM 请求最大重试次数
    llm_allow_simulation: bool = True                  # 是否允许模拟模式（不调用真实 LLM）
    dashscope_api_key: str | None = None                # 阿里云 DashScope API Key
    rag_config_path: Path | None = None                 # RAG 配置文件路径
    ollama_base_url: str = "http://127.0.0.1:11434"     # 本地 Ollama 服务地址

    # ==================== 数据与导出配置 ====================
    outline_db_path: Path = PROJECT_ROOT / "data" / "education_agent.db"
    export_dir: Path = PROJECT_ROOT / "exports"

    # ==================== 日志配置 ====================
    log_level: str = "INFO"                           # 日志级别（DEBUG/INFO/WARNING/ERROR）
    log_file: str = "logs/edu_agent.log"              # 日志文件路径
    log_rotation: str = "100 MB"                      # 日志文件滚动策略（大小）
    log_retention: str = "30 days"                    # 日志文件保留时间

#装饰器执行顺序是从下往上：
#@classmethod：把函数变成类方法，所以第一个参数是 cls，代表 Settings 类。
# @field_validator :告诉Pydantic，这个函数负责预处理和校验cors_origins字段。
    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value):
        """
        CORS 来源解析验证器

        支持两种配置方式：
        1. 列表格式：["http://localhost:5173", "http://127.0.0.1:5173"]
        2. 字符串格式："http://localhost:5173,http://127.0.0.1:5173"

        如果是字符串格式，自动按逗号分隔并去除空格。

        Args:
            value: 配置值（可能是字符串或列表）

        Returns:
            list[str]: 解析后的 CORS 来源列表
        """
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @field_validator("cors_origins")
    @classmethod
    def validate_production_cors(cls, value: list[str], info):
        """
        CORS 生产环境验证器

        注意：完整的生产环境检查在 create_app() 中执行，因为字段验证顺序不可靠，
        不能依赖字段验证器进行安全决策。此方法仅做基本验证。

        Args:
            value: CORS 来源列表
            info: 验证上下文信息

        Returns:
            list[str]: 验证后的 CORS 来源列表
        """
        return value

    @property
    def is_production(self) -> bool:
        """
        判断当前是否为生产环境

        通过检查 app_env 是否为 "production" 来判断。

        Returns:
            bool: True 表示生产环境，False 表示非生产环境
        """
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    获取配置实例（单例）

    使用 lru_cache 装饰器确保配置只加载一次，实现懒加载和单例模式。
    这样可以避免重复读取 .env 文件和环境变量，提升性能。

    Returns:
        Settings: 配置实例
    """
    return Settings()


# 创建全局配置实例（懒加载）
settings = get_settings()

#Python 中的 @ 表示装饰器。
# 装饰器可以理解为：
# 在不修改函数主体的情况下，给函数增加功能或身份。
# 当代码创建 Settings 对象时：
# settings = Settings()
# Pydantic 会自动找到：
# @field_validator("cors_origins", mode="before")
# 然后调用下面的验证函数。
# 执行 Settings()
#     ↓
# Pydantic 读取系统环境变量和 .env
#     ↓
# 找到 cors_origins 的原始值
#     ↓
# 自动执行 before 验证器
#     ↓
# 进行 list[str] 类型校验
#     ↓
# 自动执行 after 验证器
#     ↓
# 创建 Settings 对象
