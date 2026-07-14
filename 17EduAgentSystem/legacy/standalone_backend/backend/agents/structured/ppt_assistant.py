from pydantic import BaseModel, Field
from typing import List, Optional


class PPTSlide(BaseModel):
    slide_number: int = Field(description="幻灯片序号")
    title: str = Field(description="幻灯片标题")
    content: str = Field(description="幻灯片内容")
    layout: str = Field(description="布局类型：title/title_content/content/image/chart")
    image_suggestions: List[str] = Field(default_factory=list, description="配图建议")
    speaker_notes: str = Field(default_factory="", description="讲稿")
    duration_minutes: int = Field(default=3, description="讲解时长（分钟）")


class PPTOutlineOutput(BaseModel):
    slides: List[PPTSlide] = Field(description="幻灯片列表")


class PPTContentOutput(BaseModel):
    title: str = Field(description="幻灯片标题")
    content: str = Field(description="幻灯片内容")
    layout: str = Field(description="布局类型")
    image_suggestions: List[str] = Field(default_factory=list, description="配图建议")
    speaker_notes: str = Field(default_factory="", description="讲稿")
    duration_minutes: int = Field(default=3, description="讲解时长")


class PPTReviewOutput(BaseModel):
    score: int = Field(description="评分（0-100）")
    comments: List[str] = Field(default_factory=list, description="优点")
    suggestions: List[str] = Field(default_factory=list, description="优化建议")