"""
实时答疑智能体状态定义
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

class Message(BaseModel):
    """对话消息"""
    id: str
    role: str  # user, assistant, system
    content: str
    timestamp: str
    sources: Optional[List[str]] = None

class KnowledgeEntry(BaseModel):
    """知识库条目"""
    id: str
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None

class QAState(BaseModel):
    """问答智能体状态"""
    conversation_id: str
    messages: List[Message] = Field(default_factory=list)
    knowledge_base: List[KnowledgeEntry] = Field(default_factory=list)
    current_question: Optional[str] = None
    is_human_transfer: bool = False
    status: str = "idle"  # idle, thinking, answering, human_transfer
    
    def add_message(self, role: str, content: str, sources: Optional[List[str]] = None):
        """添加消息"""
        self.messages.append(Message(
            id=f"msg_{len(self.messages) + 1}",
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            sources=sources
        ))
    
    def get_history(self, limit: int = 10) -> List[Message]:
        """获取对话历史"""
        return self.messages[-limit:]
    
    def add_knowledge(self, entries: List[Dict[str, Any]]):
        """添加知识库条目"""
        for entry in entries:
            self.knowledge_base.append(KnowledgeEntry(
                id=entry.get("id") or f"kb_{len(self.knowledge_base) + 1}",
                content=entry.get("content", ""),
                metadata=entry.get("metadata") or {},
                embedding=entry.get("embedding")
            ))
