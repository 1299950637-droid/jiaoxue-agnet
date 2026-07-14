"""
实时答疑智能体（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .state import QAState, Message
from .nodes import qa_agent, reflection_agent

def init_conversation(conversation_id: Optional[str] = None) -> QAState:
    """初始化对话状态"""
    if not conversation_id:
        conversation_id = str(uuid.uuid4())
    
    state = QAState(conversation_id=conversation_id)
    state.add_message("assistant", "你好！我是答疑智能体。教师已上传知识库后，我将从数据库中检索答案。")
    return state

def retrieve_knowledge(state: QAState, question: str) -> str:
    """从知识库检索相关信息"""
    if not state.knowledge_base:
        return ""
    
    # 简单的关键词匹配检索
    relevant_entries = []
    question_lower = question.lower()
    
    for entry in state.knowledge_base:
        if any(keyword.lower() in entry.content.lower() for keyword in question_lower.split()):
            relevant_entries.append(entry.content[:300])
    
    if relevant_entries:
        return "\n\n".join(relevant_entries)
    return ""

def generate_answer(state: QAState, question: str) -> Dict[str, Any]:
    """生成回答"""
    # 检索知识库
    knowledge_context = retrieve_knowledge(state, question)
    
    # 构建消息历史
    history_messages = []
    for msg in state.get_history(limit=5):
        role = "user" if msg.role == "user" else "assistant"
        history_messages.append({"role": role, "content": msg.content})
    
    # 调用答疑智能体
    result = qa_agent({
        "messages": [{"role": "user", "content": question}],
        "knowledge_context": knowledge_context
    })
    
    # 添加用户问题
    state.add_message("user", question)
    
    # 处理回答
    if result.get("transfer"):
        state.is_human_transfer = True
        state.status = "human_transfer"
        state.add_message("assistant", result["answer"])
        return {
            "conversation_id": state.conversation_id,
            "answer": result["answer"],
            "transfer": True,
            "status": "human_transfer"
        }
    else:
        state.status = "answering"
        state.add_message("assistant", result["answer"])
        return {
            "conversation_id": state.conversation_id,
            "answer": result["answer"],
            "transfer": False,
            "status": "answered",
            "sources": [],  # 可以在后续版本中添加来源信息
            "provider": result.get("provider", "unknown"),
            "is_simulated": result.get("is_simulated", False),
        }

def check_human_transfer(state: QAState, question: str) -> bool:
    """检查是否需要转人工"""
    result = reflection_agent({
        "messages": [{"role": "user", "content": question}],
        "history": str([{"role": m.role, "content": m.content} for m in state.get_history()])
    })
    
    import json
    try:
        decision = json.loads(result)
        return decision.get("transfer", False)
    except:
        return False

def add_knowledge(state: QAState, entries: List[Dict[str, Any]]):
    """添加知识库内容"""
    state.add_knowledge(entries)

def get_conversation_history(state: QAState) -> List[Dict[str, Any]]:
    """获取对话历史"""
    return [{
        "id": msg.id,
        "role": msg.role,
        "content": msg.content,
        "timestamp": msg.timestamp,
        "sources": msg.sources
    } for msg in state.messages]

# 全局对话状态存储
_conversations: Dict[str, QAState] = {}
_global_knowledge: List[Dict[str, Any]] = []

def create_conversation() -> Dict[str, Any]:
    """创建新对话"""
    state = init_conversation()
    if _global_knowledge:
        add_knowledge(state, _global_knowledge)
    _conversations[state.conversation_id] = state
    
    return {
        "conversation_id": state.conversation_id,
        "messages": get_conversation_history(state),
        "status": state.status
    }

def send_message(conversation_id: str, question: str) -> Dict[str, Any]:
    """发送消息"""
    if conversation_id not in _conversations:
        return {"error": "对话不存在", "conversation_id": conversation_id}
    
    state = _conversations[conversation_id]
    
    # 检查是否需要转人工
    if state.is_human_transfer:
        return {
            "conversation_id": conversation_id,
            "answer": "您已转人工，如需继续使用AI服务，请开始新对话",
            "transfer": True,
            "status": "human_transfer"
        }
    
    # 检查是否需要转人工
    if check_human_transfer(state, question):
        state.is_human_transfer = True
        state.status = "human_transfer"
        state.add_message("user", question)
        answer = "已为您转接人工客服，请稍等..."
        state.add_message("assistant", answer)
        
        return {
            "conversation_id": conversation_id,
            "answer": answer,
            "transfer": True,
            "status": "human_transfer"
        }
    
    # 生成回答
    result = generate_answer(state, question)
    _conversations[conversation_id] = state
    
    return result

def get_conversation(conversation_id: str) -> Dict[str, Any]:
    """获取对话详情"""
    if conversation_id not in _conversations:
        return {"error": "对话不存在", "conversation_id": conversation_id}
    
    state = _conversations[conversation_id]
    
    return {
        "conversation_id": conversation_id,
        "messages": get_conversation_history(state),
        "status": state.status,
        "is_human_transfer": state.is_human_transfer,
        "knowledge_count": len(state.knowledge_base)
    }

def upload_knowledge(conversation_id: str, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """上传知识库"""
    if conversation_id not in _conversations:
        return {"error": "对话不存在", "conversation_id": conversation_id}
    
    state = _conversations[conversation_id]
    add_knowledge(state, entries)
    
    return {
        "conversation_id": conversation_id,
        "success": True,
        "count": len(entries),
        "total_knowledge": len(state.knowledge_base)
    }

def list_conversations() -> List[Dict[str, Any]]:
    """列出所有对话"""
    result = []
    for conv_id, state in _conversations.items():
        result.append({
            "conversation_id": conv_id,
            "status": state.status,
            "message_count": len(state.messages),
            "last_activity": state.messages[-1].timestamp if state.messages else None
        })
    return result

def delete_conversation(conversation_id: str) -> Dict[str, Any]:
    """删除对话"""
    if conversation_id not in _conversations:
        return {"error": "对话不存在", "conversation_id": conversation_id}
    
    del _conversations[conversation_id]
    
    return {"success": True, "conversation_id": conversation_id}


def list_global_knowledge() -> List[Dict[str, Any]]:
    """Return the shared knowledge entries used by newly created conversations."""
    return list(_global_knowledge)


def add_global_knowledge(content: str, title: str = "手动录入") -> Dict[str, Any]:
    entry = {
        "id": str(uuid.uuid4()),
        "content": content.strip(),
        "metadata": {"title": title.strip() or "手动录入", "created_at": datetime.now().isoformat()},
    }
    _global_knowledge.append(entry)
    # Existing conversations should also see newly added shared knowledge.
    for state in _conversations.values():
        add_knowledge(state, [entry])
    return entry


def delete_global_knowledge(entry_id: str) -> bool:
    for index, entry in enumerate(_global_knowledge):
        if entry["id"] == entry_id:
            del _global_knowledge[index]
            # Rebuild each conversation's shared knowledge view. Conversation-specific
            # uploads are intentionally kept out of this lightweight global manager.
            for state in _conversations.values():
                state.knowledge_base = [
                    item for item in state.knowledge_base if getattr(item, "id", None) != entry_id
                ]
            return True
    return False
