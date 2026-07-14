"""
作业批改与评分智能体的子Agents
    - 客观题批改Agent
    - 主观题批改Agent
    - 总体评价Agent
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from utils.rag_model import get_chat_model

llm = get_chat_model()

from .prompts.grading import (
    GRADING_PROMPT,
    SUBJECTIVE_GRADING_PROMPT,
    OVERALL_COMMENT_PROMPT
)
from .structured.grading import (
    GradingOutput,
    SubjectiveGradingOutput,
    OverallCommentOutput
)


def create_grading_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=GRADING_PROMPT,
        response_format=ToolStrategy(GradingOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_subjective_grading_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=SUBJECTIVE_GRADING_PROMPT,
        response_format=ToolStrategy(SubjectiveGradingOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_comment_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=OVERALL_COMMENT_PROMPT,
        response_format=ToolStrategy(OverallCommentOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


grading_agent = create_grading_agent()
subjective_grading_agent = create_subjective_grading_agent()
comment_agent = create_comment_agent()