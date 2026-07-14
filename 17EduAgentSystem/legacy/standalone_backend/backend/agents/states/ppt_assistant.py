from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class PPTSlide(BaseModel):
    slide_id: str = Field(description="幻灯片ID")
    slide_number: int = Field(description="幻灯片序号")
    title: str = Field(description="幻灯片标题")
    content: str = Field(description="幻灯片内容")
    layout: str = Field(description="布局类型：title/title_content/content/image/chart")
    image_suggestions: List[str] = Field(default_factory=list, description="配图建议")
    speaker_notes: str = Field(default_factory="", description="讲稿")
    duration_minutes: int = Field(default=3, description="讲解时长（分钟）")


class PPTOutline(BaseModel):
    outline_id: str = Field(description="PPT大纲ID")
    title: str = Field(description="PPT标题")
    subject: str = Field(description="学科")
    grade: str = Field(description="年级")
    chapter: str = Field(description="章节")
    slides: List[PPTSlide] = Field(default_factory=list, description="幻灯片列表")
    total_slides: int = Field(default=0, description="总页数")
    estimated_duration_minutes: int = Field(default=0, description="预估总时长（分钟）")
    status: str = Field(default="pending", description="状态：pending/generated/completed")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())