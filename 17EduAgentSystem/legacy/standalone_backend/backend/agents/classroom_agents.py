"""
课堂互动助教智能体的子Agents
    - 活动生成Agent
    - 测验生成Agent
    - 投票生成Agent
    - 讨论话题生成Agent
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from utils.rag_model import get_chat_model

llm = get_chat_model()

from .prompts.classroom import (
    ACTIVITY_GENERATION_PROMPT,
    QUIZ_GENERATION_PROMPT,
    POLL_GENERATION_PROMPT,
    DISCUSSION_GENERATION_PROMPT
)
from .structured.classroom import (
    ActivityOutput,
    QuizOutput,
    PollOutput,
    DiscussionOutput
)


def create_activity_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=ACTIVITY_GENERATION_PROMPT,
        response_format=ToolStrategy(ActivityOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_quiz_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=QUIZ_GENERATION_PROMPT,
        response_format=ToolStrategy(QuizOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_poll_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=POLL_GENERATION_PROMPT,
        response_format=ToolStrategy(PollOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_discussion_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=DISCUSSION_GENERATION_PROMPT,
        response_format=ToolStrategy(DiscussionOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


activity_agent = create_activity_agent()
quiz_agent = create_quiz_agent()
poll_agent = create_poll_agent()
discussion_agent = create_discussion_agent()