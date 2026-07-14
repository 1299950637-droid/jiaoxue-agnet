"""
知识点讲解智能体（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .state import ExplainState
from .nodes import explainer_agent

def init_session(session_id: Optional[str] = None) -> ExplainState:
    """初始化讲解会话状态"""
    if not session_id:
        session_id = str(uuid.uuid4())
    
    state = ExplainState(session_id=session_id)
    state.add_message("assistant", "你好！我是知识点讲解智能体。请告诉我你想学习哪个知识点，我会用通俗易懂的方式为你讲解！")
    return state

def generate_explanation(state: ExplainState, question: str, difficulty: str = "intermediate") -> Dict[str, Any]:
    """生成知识点讲解"""
    # 设置当前知识点
    state.set_knowledge_point({
        "name": question,
        "subject": "general",
        "description": f"用户询问的知识点: {question}"
    })
    
    # 更新难度级别
    state.difficulty_level = difficulty
    state.status = "explaining"
    
    # 添加用户问题
    state.add_message("user", question)
    
    # 调用讲解智能体
    result = explainer_agent({
        "question": question,
        "knowledge_point": question,
        "difficulty": difficulty
    })
    
    if result.get("success"):
        explanation = result["explanation"]
        state.add_message("assistant", explanation, explanation_type="concept")
        state.add_explanation_step("explanation", explanation)
        
        return {
            "session_id": state.session_id,
            "explanation": explanation,
            "difficulty": difficulty,
            "status": "explained",
            "message_count": len(state.messages),
            "provider": result.get("provider", "unknown"),
            "is_simulated": result.get("is_simulated", False),
        }
    else:
        error_msg = "抱歉，我暂时无法讲解这个知识点。请尝试其他问题。"
        state.add_message("assistant", error_msg)
        return {
            "session_id": state.session_id,
            "error": error_msg,
            "status": "error"
        }

def get_session_history(state: ExplainState) -> List[Dict[str, Any]]:
    """获取会话历史"""
    return [{
        "id": msg.id,
        "role": msg.role,
        "content": msg.content,
        "timestamp": msg.timestamp,
        "explanation_type": msg.explanation_type,
        "difficulty_level": msg.difficulty_level
    } for msg in state.messages]

def adjust_difficulty(state: ExplainState, new_difficulty: str) -> Dict[str, Any]:
    """调整讲解难度"""
    valid_levels = ["beginner", "intermediate", "advanced"]
    if new_difficulty not in valid_levels:
        return {"error": f"无效的难度级别，可选值: {valid_levels}"}
    
    state.difficulty_level = new_difficulty
    state.add_message("assistant", f"好的，我将调整为{new_difficulty}难度为你讲解。")
    
    return {
        "session_id": state.session_id,
        "difficulty": new_difficulty,
        "success": True
    }

# 全局会话状态存储
_sessions: Dict[str, ExplainState] = {}

def create_session(difficulty: Optional[str] = "intermediate") -> Dict[str, Any]:
    """创建新会话"""
    state = init_session()
    state.difficulty_level = difficulty
    _sessions[state.session_id] = state
    
    return {
        "session_id": state.session_id,
        "messages": get_session_history(state),
        "difficulty": state.difficulty_level,
        "status": state.status
    }

def explain_knowledge(session_id: str, question: str, difficulty: Optional[str] = None) -> Dict[str, Any]:
    """讲解知识点"""
    if session_id not in _sessions:
        return {"error": "会话不存在", "session_id": session_id}
    
    state = _sessions[session_id]
    
    # 如果指定了新难度，更新难度
    if difficulty:
        state.difficulty_level = difficulty
    
    # 生成讲解
    result = generate_explanation(state, question, state.difficulty_level)
    _sessions[session_id] = state
    
    return result

def get_session(session_id: str) -> Dict[str, Any]:
    """获取会话详情"""
    if session_id not in _sessions:
        return {"error": "会话不存在", "session_id": session_id}
    
    state = _sessions[session_id]
    
    return {
        "session_id": session_id,
        "messages": get_session_history(state),
        "difficulty": state.difficulty_level,
        "status": state.status,
        "current_knowledge_point": {
            "name": state.current_knowledge_point.name,
            "subject": state.current_knowledge_point.subject
        } if state.current_knowledge_point else None,
        "explanation_steps": len(state.explanation_history)
    }

def set_difficulty(session_id: str, difficulty: str) -> Dict[str, Any]:
    """设置难度级别"""
    if session_id not in _sessions:
        return {"error": "会话不存在", "session_id": session_id}
    
    state = _sessions[session_id]
    result = adjust_difficulty(state, difficulty)
    _sessions[session_id] = state
    
    return result

def list_sessions() -> List[Dict[str, Any]]:
    """列出所有会话"""
    result = []
    for session_id, state in _sessions.items():
        result.append({
            "session_id": session_id,
            "status": state.status,
            "message_count": len(state.messages),
            "difficulty": state.difficulty_level,
            "last_activity": state.messages[-1].timestamp if state.messages else None
        })
    return result

def delete_session(session_id: str) -> Dict[str, Any]:
    """删除会话"""
    if session_id not in _sessions:
        return {"error": "会话不存在", "session_id": session_id}
    
    del _sessions[session_id]
    
    return {"success": True, "session_id": session_id}
