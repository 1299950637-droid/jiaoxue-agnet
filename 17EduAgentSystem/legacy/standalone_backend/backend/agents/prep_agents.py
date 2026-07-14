"""
个性化预习内容生成智能体的子Agents
    - 预习材料生成Agent
    - 预热题生成Agent
    - 阅读清单推荐Agent
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from utils.rag_model import get_chat_model

llm = get_chat_model()

from .prompts.prep import (
    PREP_MATERIAL_PROMPT,
    WARMUP_QUESTION_PROMPT,
    READING_LIST_PROMPT
)
from .structured.prep import (
    PrepOutput,
    WarmupOutput,
    ReadingOutput
)


def create_material_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=PREP_MATERIAL_PROMPT,
        response_format=ToolStrategy(PrepOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_warmup_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=WARMUP_QUESTION_PROMPT,
        response_format=ToolStrategy(WarmupOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_reading_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=READING_LIST_PROMPT,
        response_format=ToolStrategy(ReadingOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


material_agent = create_material_agent()
warmup_agent = create_warmup_agent()
reading_agent = create_reading_agent()