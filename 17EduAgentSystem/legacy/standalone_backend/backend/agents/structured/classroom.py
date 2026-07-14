from pydantic import BaseModel, Field
from typing import List, Optional


class Activity(BaseModel):
    activity_type: str = Field(description="活动类型：quiz/poll/discussion/group_work")
    title: str = Field(description="活动标题")
    description: str = Field(description="活动描述")
    duration_minutes: int = Field(description="活动时长（分钟）")
    max_participants: int = Field(default=0, description="最大参与人数")


class ActivityOutput(BaseModel):
    activities: List[Activity] = Field(description="互动活动列表")


class QuizQuestion(BaseModel):
    content: str = Field(description="题目内容")
    options: Optional[List[str]] = None
    correct_answer: str = Field(description="正确答案")
    difficulty: str = Field(default="medium", description="难度级别")
    time_limit_seconds: int = Field(default=60, description="答题时限")


class QuizOutput(BaseModel):
    questions: List[QuizQuestion] = Field(description="测验题目列表")


class PollQuestion(BaseModel):
    question: str = Field(description="投票问题")
    options: List[str] = Field(description="选项列表")
    multiple_choice: bool = Field(default=False, description="是否多选")


class PollOutput(BaseModel):
    polls: List[PollQuestion] = Field(description="投票问题列表")


class DiscussionTopic(BaseModel):
    title: str = Field(description="话题标题")
    description: str = Field(description="话题描述")
    guiding_questions: List[str] = Field(default_factory=list, description="引导问题")


class DiscussionOutput(BaseModel):
    topics: List[DiscussionTopic] = Field(description="讨论话题列表")