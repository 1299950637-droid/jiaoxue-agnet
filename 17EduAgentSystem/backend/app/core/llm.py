"""
LLM 模型助手模块（向后兼容）

本模块提供了向后兼容的 LLM 模型获取函数，用于在渐进式迁移过程中保持现有代码的兼容性。

设计说明：
- 新代码应该直接依赖 `app.llm.LLMGateway`
- 现有智能体可以继续使用这些函数，逐步迁移到新的网关接口

核心功能：
1. get_chat_model() - 获取聊天模型实例
2. get_chat_model_name() - 获取当前模型名称

实际实现委托给 `app.llm.gateway` 中的 LLMGateway 类。
"""

# 导入 LLM 网关（实际的 LLM 管理类）
from ..llm.gateway import get_llm_gateway


def get_chat_model(**kwargs):
    """
    获取聊天模型实例（向后兼容接口）

    该函数是对 LLMGateway.get_chat_model() 的封装，提供了简单的接口供现有代码使用。
    新代码应该直接调用 get_llm_gateway().get_chat_model()。

    Args:
        **kwargs: 模型参数，如 temperature、max_tokens 等

    Returns:
        ChatOpenAI 或类似的聊天模型实例
    """
    return get_llm_gateway().get_chat_model(**kwargs)


def get_chat_model_name() -> str:
    """
    获取当前使用的模型名称（向后兼容接口）

    该函数是对 LLMGateway.model_name 属性的封装，返回当前配置的 LLM 模型名称。

    Returns:
        str: 模型名称（如 "qwen-plus"）
    """
    return get_llm_gateway().model_name