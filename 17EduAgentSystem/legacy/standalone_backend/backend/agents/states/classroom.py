from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class InteractionActivity(BaseModel):
    activity_id: str = Field(description="互动活动ID")
    activity_type: str = Field(description="活动类型：quiz/poll/discussion/group_work")
    title: str = Field(description="活动标题")
    description: str = Field(description="活动描述")
    duration_minutes: int = Field(description="活动时长（分钟）")
    max_participants: int = Field(default=0, description="最大参与人数")
    status: str = Field(default="pending", description="状态：pending/active/completed")


class QuizQuestion(BaseModel):
    question_id: str = Field(description="题目ID")
    content: str = Field(description="题目内容")
    options: Optional[List[str]] = None
    correct_answer: str = Field(description="正确答案")
    difficulty: str = Field(default="medium", description="难度级别")
    time_limit_seconds: int = Field(default=60, description="答题时限（秒）")


class PollOption(BaseModel):
    option_id: str = Field(description="选项ID")
    text: str = Field(description="选项内容")
    votes: int = Field(default=0, description="票数")


class PollQuestion(BaseModel):
    poll_id: str = Field(description="投票ID")
    question: str = Field(description="投票问题")
    options: List[PollOption] = Field(default_factory=list, description="选项列表")
    multiple_choice: bool = Field(default=False, description="是否多选")


class DiscussionTopic(BaseModel):
    topic_id: str = Field(description="讨论话题ID")
    title: str = Field(description="话题标题")
    description: str = Field(description="话题描述")
    guiding_questions: List[str] = Field(default_factory=list, description="引导问题")


class ClassroomSession(BaseModel):
    session_id: str = Field(description="课堂会话ID")
    subject: str = Field(description="学科")
    grade: str = Field(description="年级")
    chapter: str = Field(description="章节")
    activities: List[InteractionActivity] = Field(default_factory=list, description="互动活动列表")
    current_activity_index: int = Field(default=-1, description="当前活动索引")
    status: str = Field(default="idle", description="状态：idle/preparing/active/finished")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    started_at: Optional[str] = None
    ended_at: Optional[str] = None