"""
专业学习辅导机器人的子Agents
    - 诊断测验Agent
    - 学习分析Agent
    - 辅导讲解Agent
    - 学习反馈Agent
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from utils.rag_model import get_chat_model

llm = get_chat_model()

from .prompts.tutoring import (
    DIAGNOSTIC_PROMPT,
    ANALYSIS_PROMPT,
    TUTORING_PROMPT,
    FEEDBACK_PROMPT
)
from .structured.tutoring import (
    DiagnosticOutput,
    AnalysisOutput,
    TutoringOutput,
    FeedbackOutput
)


def create_diagnostic_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=DIAGNOSTIC_PROMPT,
        response_format=ToolStrategy(DiagnosticOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_analysis_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=ANALYSIS_PROMPT,
        response_format=ToolStrategy(AnalysisOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_tutoring_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=TUTORING_PROMPT,
        response_format=ToolStrategy(TutoringOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


def create_feedback_agent():
    _agent = create_agent(
        model=llm,
        system_prompt=FEEDBACK_PROMPT,
        response_format=ToolStrategy(FeedbackOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent


diagnostic_agent = create_diagnostic_agent()
analysis_agent = create_analysis_agent()
tutoring_agent = create_tutoring_agent()
feedback_agent = create_feedback_agent()