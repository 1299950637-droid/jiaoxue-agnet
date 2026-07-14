"""
日志模块

本模块负责配置和管理应用的日志系统，使用 loguru 作为日志库。

核心功能：
1. setup_logging() - 初始化日志系统，配置控制台和文件输出
2. get_logger() - 获取带名称的日志记录器

设计原则：
- 双输出：同时输出到控制台和文件
- 彩色输出：控制台日志使用彩色，提高可读性
- 日志轮转：文件日志支持按大小轮转和自动清理
- 安全日志：禁止把 API Key 等敏感信息写入日志
- 异步写入：文件日志使用异步队列，提高性能

日志格式：
时间 | 级别 | 模块:函数:行号 | 消息
"""

import sys
from pathlib import Path
from typing import Optional

# 导入 loguru 日志库（loguru 已经是一个 Logger 类的实例）
from loguru import logger

# 导入配置模块，获取日志配置
from .config import settings


def setup_logging(
    log_level: Optional[str] = None,
    log_file: Optional[str] = None,
    rotation: Optional[str] = None,
    retention: Optional[str] = None,
) -> None:
    """
    配置日志系统

    初始化日志系统，配置两个输出目标：
    1. 控制台输出：彩色、易读的格式，便于开发调试
    2. 文件输出：纯文本、支持轮转和压缩，便于生产环境日志管理

    参数优先使用传入的值，如果未传入则使用配置文件中的默认值。

    Args:
        log_level: 日志级别（DEBUG/INFO/WARNING/ERROR），默认从配置读取
        log_file: 日志文件路径，默认从配置读取（logs/edu_agent.log）
        rotation: 日志轮转规则（如 "100 MB"），默认从配置读取
        retention: 日志保留时间（如 "30 days"），默认从配置读取
    """
    # 使用配置中的默认值，如果传入了参数则使用传入的值
    log_level = log_level or settings.log_level
    log_file = log_file or settings.log_file
    rotation = rotation or settings.log_rotation
    retention = retention or settings.log_retention

    # 移除 loguru 默认的控制台输出 handler，避免重复输出
    logger.remove()

    # ==================== 控制台日志配置 ====================
    # 添加彩色控制台输出，格式化更易读，便于开发调试
    logger.add(
        sys.stderr,  # 输出到标准错误流（通常显示在控制台）
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "  # 绿色时间
            "<level>{level: <8}</level> | "                    # 级别，宽度8，左对齐
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "  # 模块:函数:行号
            "<level>{message}</level>"                          # 日志消息（带级别颜色）
        ),
        level=log_level,           # 只输出指定级别及以上的日志
        colorize=True,             # 启用彩色输出
        backtrace=True,            # 显示完整的异常追踪信息
        diagnose=False,            # 禁止把局部变量（如 API Key）写入异常日志（安全考虑）
    )

    # ==================== 文件日志配置 ====================
    # 确保日志目录存在，如果不存在则创建
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # 添加文件日志，支持轮转、自动清理和压缩
    logger.add(
        log_file,                  # 日志文件路径
        format=(
            "{time:YYYY-MM-DD HH:mm:ss.SSS} | "  # 时间
            "{level: <8} | "                    # 级别
            "{name}:{function}:{line} | "       # 模块:函数:行号
            "{message}"                          # 日志消息
        ),
        level=log_level,           # 只输出指定级别及以上的日志
        rotation=rotation,         # 文件大小达到限制时轮转（如 "100 MB"）
        retention=retention,       # 保留指定时间的日志（如 "30 days"）
        compression="zip",         # 压缩旧日志文件
        backtrace=True,            # 显示完整的异常追踪信息
        diagnose=False,            # 禁止把敏感信息写入日志
        enqueue=True,              # 使用异步队列写入日志，提高性能
    )


def get_logger(name: str):
    """
    获取指定名称的日志记录器

    通过绑定 name 参数，使得每条日志都包含来源模块的名称，便于问题定位。
    通常使用模块的 __name__ 作为参数，这样日志会显示模块的完整路径。

    Args:
        name: logger 名称，通常使用模块的 __name__

    Returns:
        Logger: 配置好的 logger 实例，带有名称绑定
    """
    # 使用 loguru 的 bind 方法绑定名称，使得日志中包含来源信息
    return logger.bind(name=name)