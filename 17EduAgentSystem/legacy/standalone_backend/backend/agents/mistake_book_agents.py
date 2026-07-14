"""
个性化错题本与推题智能体的子Agents
    - 错误分析Agent
    - 题目推荐Agent
    - 薄弱点分析Agent
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from utils.rag_model import get_chat_model

llm = get_chat_model()

from .prompts.mistake_book import (
    ERROR_ANALYSIS_PROMPT,
    RECOMMENDATION_PROMPT,
    WEAK_POINTS_ANALYSIS_PROMPT
)
from .structured.mistake_book import (
    ErrorAnalysisOutput,
    RecommendationOutput,
    WeakPointsOutput
)


def create_error_analysis_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=ERROR_ANALYSIS_PROMPT,
        response_format=ToolStrategy(ErrorAnalysisOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_recommendation_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=RECOMMENDATION_PROMPT,
        response_format=ToolStrategy(RecommendationOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_weak_points_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=WEAK_POINTS_ANALYSIS_PROMPT,
        response_format=ToolStrategy(WeakPointsOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


error_analysis_agent = create_error_analysis_agent()
recommendation_agent = create_recommendation_agent()
weak_points_agent = create_weak_points_agent()