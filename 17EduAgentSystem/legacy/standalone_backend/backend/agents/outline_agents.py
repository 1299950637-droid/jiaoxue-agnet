"""
教学大纲的子Agents
    - 章Agent
    - 节Agent
    - 知识点Agent
    - 质量检测Agent
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy  # 采用工具结构化策略
from utils.rag_model import get_chat_model

# 使用服务器ollama模型
llm = get_chat_model()

from .prompts.outline import (
    CHAPTER_SYSTEM_PROMPT, 
    SECTION_GENERATION_PROMPT,
    KNOWLEDGE_POINT_PROMPT
)
from .structured.outline import (
    Outline,

)
    
def create_chapter_agent():

    """
    定义章生成智能体
    """
    _agent = create_agent(
        model=llm,
        system_prompt=CHAPTER_SYSTEM_PROMPT,
        response_format=ToolStrategy(Outline),
        tools=[],
        middleware=[],
        state_schema=None, 
        checkpointer=None,
        context_schema=None,
        store=None, 
    )
    return  _agent


# 章生成智能体
chapter_agent = create_chapter_agent()

#-------------------------------------------------------

def create_section_agent():
  
    """
    定义节生成智能体
    """
    _agent = create_agent(
        model=llm,
        system_prompt=SECTION_GENERATION_PROMPT,
        response_format=ToolStrategy(Outline),
        tools=[],
        middleware=[],
        state_schema=None, 
        checkpointer=None,
        context_schema=None,
        store=None, 
    )
    return  _agent


# 节生成智能体
section_agent = create_section_agent()

#---------------------------------------------------

def create_knowledgepoint_agent():
  
    """
    定义知识点生成智能体
    """
    _agent = create_agent(
        model=llm,
        system_prompt=KNOWLEDGE_POINT_PROMPT,
        response_format=ToolStrategy(Outline),
        tools=[],
        middleware=[],
        state_schema=None, 
        checkpointer=None,
        context_schema=None,
        store=None, 
    )
    return  _agent


# 知识点生成智能体
knowledgepoint_agent = create_knowledgepoint_agent()
 

