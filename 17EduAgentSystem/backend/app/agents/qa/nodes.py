"""
实时答疑智能体组件
"""
from langchain.messages import HumanMessage
import json
from ...core.llm import get_chat_model, get_chat_model_name

# 加载环境变量
model_name = get_chat_model_name()

# 延迟初始化 LLM（不阻塞启动）
llm = None
USE_SIMULATION = True

def init_llm():
    """延迟初始化LLM"""
    global llm, USE_SIMULATION
    if llm is not None:
        return
    
    try:
        llm_instance = get_chat_model()
        llm = llm_instance
        USE_SIMULATION = bool(getattr(llm_instance, "is_simulated", False))
        from ...core.logging import get_logger
        get_logger(__name__).bind(
            model=model_name, is_simulated=USE_SIMULATION
        ).info("qa_llm_ready")
    except Exception as e:
        USE_SIMULATION = True
        from ...core.logging import get_logger
        get_logger(__name__).bind(error=str(e)).warning("qa_simulation_enabled")

from .prompts import QA_SYSTEM_PROMPT, RETRIEVAL_PROMPT, HUMAN_TRANSFER_PROMPT

def create_qa_agent():
    """
    创建答疑智能体
    """
    def qa_agent(input_data):
        # 确保LLM已初始化
        init_llm()
        
        messages = input_data.get("messages", [])
        knowledge_context = input_data.get("knowledge_context", "")
        question = ""
        
        for msg in messages:
            if isinstance(msg, HumanMessage):
                question = msg.content
            elif isinstance(msg, dict) and msg.get("role") == "user":
                question = str(msg.get("content", ""))
            elif hasattr(msg, 'role') and msg.role == 'user':
                question = msg.content
        
        # 模拟模式
        if USE_SIMULATION:
            if "牛顿" in question or "定律" in question:
                answer = "牛顿定律是经典力学的基础，包括三大定律：第一定律（惯性定律）、第二定律（F=ma）和第三定律（作用力与反作用力）。"
            elif "数学" in question or "勾股" in question:
                answer = "勾股定理是几何学中的重要定理，指直角三角形的两条直角边的平方和等于斜边的平方，即 a² + b² = c²。"
            elif "英语" in question:
                answer = "英语是一门全球通用的语言，学习英语需要注重听、说、读、写四个方面的训练。"
            elif "物理" in question:
                answer = "物理学是研究物质运动规律的科学，涵盖力学、热学、电磁学、光学等领域。"
            elif "化学" in question:
                answer = "化学是研究物质组成、结构和变化的科学，包括有机化学、无机化学、分析化学等分支。"
            elif "历史" in question:
                answer = "历史是研究人类社会发展过程的学科，通过研究历史可以了解过去、理解现在、展望未来。"
            elif "转人工" in question or "人工" in question:
                return {"transfer": True, "answer": "已为您转接人工客服，请稍等..."}
            else:
                answer = f"您的问题是：{question}\n\n这是一个很好的问题！根据我的知识库，相关信息如下：\n\n{knowledge_context[:200] if knowledge_context else '暂无相关知识库内容'}\n\n如果您需要更详细的解释，请告诉我！"
            
            return {"transfer": False, "answer": answer, "is_simulated": True, "provider": "fake"}
        
        # 真实LLM模式
        if knowledge_context:
            system_prompt = QA_SYSTEM_PROMPT + "\n\n知识库内容：\n" + knowledge_context
        else:
            system_prompt = QA_SYSTEM_PROMPT
        
        response = llm.invoke([
            HumanMessage(content=system_prompt),
            *messages
        ])
        
        answer = response.content
        
        transfer_keywords = ["转人工", "人工客服", "人工帮助", "需要人工"]
        needs_transfer = any(keyword in answer for keyword in transfer_keywords)
        
        return {"transfer": needs_transfer, "answer": answer}
    
    return qa_agent

# 答疑智能体实例
qa_agent = create_qa_agent()

def create_reflection_agent():
    """
    创建反思智能体
    判断是否需要转人工
    """
    def reflection_agent(input_data):
        messages = input_data.get("messages", [])
        history = input_data.get("history", "")
        
        question = ""
        for msg in messages:
            if isinstance(msg, HumanMessage):
                question = msg.content
            elif isinstance(msg, dict) and msg.get("role") == "user":
                question = str(msg.get("content", ""))
            elif hasattr(msg, 'role') and msg.role == 'user':
                question = msg.content
        
        # 模拟判断逻辑
        transfer_keywords = ["转人工", "人工客服", "人工帮助", "需要人工", "投诉", "建议", "情感"]
        needs_transfer = any(keyword in question for keyword in transfer_keywords)
        
        return json.dumps({
            "transfer": needs_transfer,
            "reason": "用户明确要求转人工" if needs_transfer else "问题可以由AI处理"
        })
    
    return reflection_agent

# 反思智能体实例
reflection_agent = create_reflection_agent()
