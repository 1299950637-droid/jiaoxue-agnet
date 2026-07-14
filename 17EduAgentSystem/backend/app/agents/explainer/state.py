"""
知识点讲解智能体状态定义
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

class ExplainMessage(BaseModel):
    """讲解消息"""
    id: str
    role: str  # user, assistant
    content: str
    timestamp: str
    explanation_type: Optional[str] = None  # 讲解类型：concept, example, practice, summary
    difficulty_level: Optional[str] = None  # 难度级别：beginner, intermediate, advanced

class KnowledgePoint(BaseModel):
    """知识点信息"""
    id: str
    name: str
    subject: str
    grade: Optional[str] = None
    description: Optional[str] = None
    related_points: Optional[List[str]] = None

class ExplainState(BaseModel):
    """讲解智能体状态"""
    session_id: str
    messages: List[ExplainMessage] = Field(default_factory=list)
    current_knowledge_point: Optional[KnowledgePoint] = None
    difficulty_level: str = "intermediate"  # beginner, intermediate, advanced
    explanation_history: List[Dict[str, Any]] = Field(default_factory=list)
    status: str = "idle"  # idle, explaining, practicing, finished
    
    def add_message(self, role: str, content: str, explanation_type: Optional[str] = None):
        """添加消息"""
        self.messages.append(ExplainMessage(
            id=f"msg_{len(self.messages) + 1}",
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            explanation_type=explanation_type,
            difficulty_level=self.difficulty_level
        ))
    
    def get_history(self, limit: int = 10) -> List[ExplainMessage]:
        """获取对话历史"""
        return self.messages[-limit:]
    
    def set_knowledge_point(self, knowledge_point: Dict[str, Any]):
        """设置当前知识点"""
        self.current_knowledge_point = KnowledgePoint(
            id=knowledge_point.get("id", f"kp_{datetime.now().timestamp()}"),
            name=knowledge_point.get("name", ""),
            subject=knowledge_point.get("subject", ""),
            grade=knowledge_point.get("grade"),
            description=knowledge_point.get("description"),
            related_points=knowledge_point.get("related_points")
        )
    
    def add_explanation_step(self, step_type: str, content: str):
        """添加讲解步骤"""
        self.explanation_history.append({
            "step_type": step_type,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
