"""
    配置模块，
"""
from typing import Optional    # 标注配置参数可选
from pydantic_settings import BaseSettings, SettingsConfigDict  # 与BaseModel的区别，自动加载
from pydantic import Field


class Settings(BaseSettings):
    """
    系统配置
    """
    model_config = SettingsConfigDict(
        env_file=".env",  # 配置文件：不修改py代码的情况下，修改配置， 把配置房放在python中，是访问简单
        env_file_encoding="utf-8",
        case_sensitive=False,    # 大小写不敏感
        extra="ignore"           # 忽略额外的环境变量
        
    )
    # ============ 1. 模型与代理配置 ===============
    llm_model: str                  = Field(default="qwen3-max", description="使用的LLM模型")
    llm_temperature: float          = Field(default=0.7, ge=0.0, le=2.0, description="模型温度参数，控制输出的随机性")
    llm_max_tokens: Optional[int]   = Field(default=512, description="最大生成 token 数，None 表示使用模型默认值")
    rag_config_path: str            = Field(default=r"D:\pycharm\PyCharmMiscProject\AI大模型RAG与智能体开发_Agent项目\config\rag.yml", description="共享RAG模型配置")
    llm_streaming: bool             = Field(default=False, description="是否默认启用流式输出")    # 主要争对invoke，对stream没有什么效果 
    llm_timeout:int                 = 60
    
    # ============ 2. 日志系统的配置 ===============
    log_level: str                  = Field(default="INFO", description="日志级别：DEBUG, INFO, WARNING, ERROR, CRITICAL")
    log_file: str                   = Field(default="logs/stock_agent.log", description="日志文件路径")
    log_rotation: str               = Field(default="100 MB", description="日志文件轮转大小")
    log_retention: str              = Field(default="30 days", description="日志文件保留时间")

# python的编程模式：工厂模式（不使用构造器创建对象，而是使用函数创建对象）
settings = Settings()   # 工厂模式创建的原则，创建的对象满足80-90%的需求

