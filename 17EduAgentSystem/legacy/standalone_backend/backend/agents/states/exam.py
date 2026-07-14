"""
智能出卷智能体状态定义
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel
from datetime import datetime

class Question(BaseModel):
    """题目"""
    id: str
    type: str  # choice, multiple, fill, essay, judge
    content: str
    options: Optional[List[str]] = None
    answer: str
    analysis: Optional[str] = None
    difficulty: str  # easy, medium, hard
    score: int = 10
    knowledge_point: str

class Exam(BaseModel):
    """试卷"""
    id: str
    title: str
    subject: str
    total_score: int
    duration: int  # 分钟
    questions: List[Question] = []
    created_at: str

class ExamState(BaseModel):
    """出卷智能体状态"""
    exam_id: str
    status: str = "idle"  # idle, generating, generated
    exam: Optional[Exam] = None
    knowledge_points: List[str] = []
    difficulty_distribution: Dict[str, float] = {"easy": 0.3, "medium": 0.5, "hard": 0.2}
    
    def add_question(self, question: Question):
        """添加题目"""
        if self.exam:
            self.exam.questions.append(question)
            self.exam.total_score += question.score
    
    def generate_exam(self, title: str, subject: str, duration: int):
        """生成试卷"""
        self.exam = Exam(
            id=self.exam_id,
            title=title,
            subject=subject,
            total_score=0,
            duration=duration,
            questions=[],
            created_at=datetime.now().isoformat()
        )