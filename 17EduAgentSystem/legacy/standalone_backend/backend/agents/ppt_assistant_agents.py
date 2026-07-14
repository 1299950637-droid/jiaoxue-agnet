"""
课件制作辅助智能体的子Agents
    - PPT大纲生成Agent
    - 幻灯片内容生成Agent
    - PPT评审Agent
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from utils.rag_model import get_chat_model

llm = get_chat_model()

from .prompts.ppt_assistant import (
    PPT_OUTLINE_PROMPT,
    PPT_CONTENT_PROMPT,
    PPT_REVIEW_PROMPT
)
from .structured.ppt_assistant import (
    PPTOutlineOutput,
    PPTContentOutput,
    PPTReviewOutput
)


def create_outline_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=PPT_OUTLINE_PROMPT,
        response_format=ToolStrategy(PPTOutlineOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_content_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=PPT_CONTENT_PROMPT,
        response_format=ToolStrategy(PPTContentOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_review_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=PPT_REVIEW_PROMPT,
        response_format=ToolStrategy(PPTReviewOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


outline_agent = create_outline_agent()
content_agent = create_content_agent()
review_agent = create_review_agent()