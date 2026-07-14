"""
课件制作辅助智能体（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .states.ppt_assistant import PPTOutline, PPTSlide
from .ppt_assistant_agents import outline_agent, content_agent, review_agent
from langchain.messages import HumanMessage


def generate_ppt_outline(
    subject: str,
    grade: str,
    chapter: str,
    teaching_objectives: List[str],
    duration_minutes: int = 45
) -> PPTOutline:
    """生成PPT大纲"""
    print("[PPT大纲生成器] 开始生成PPT大纲...")
    
    _response = outline_agent.invoke({
        "messages": [HumanMessage(content=f"""学科: {subject}
年级: {grade}
章节: {chapter}
教学目标: {', '.join(teaching_objectives)}
预计时长: {duration_minutes}分钟""")]
    })
    
    results = _response.get("structured_response", _response)
    
    slides = []
    for i, slide in enumerate(results.slides):
        slides.append(PPTSlide(
            slide_id=f"slide_{i+1}",
            slide_number=slide.slide_number,
            title=slide.title,
            content=slide.content,
            layout=slide.layout,
            image_suggestions=slide.image_suggestions,
            speaker_notes=slide.speaker_notes,
            duration_minutes=slide.duration_minutes
        ))
    
    outline = PPTOutline(
        outline_id=str(uuid.uuid4()),
        title=f"{subject} - {chapter}",
        subject=subject,
        grade=grade,
        chapter=chapter,
        slides=slides,
        total_slides=len(slides),
        estimated_duration_minutes=sum(s.duration_minutes for s in slides),
        status="generated",
        created_at=datetime.now().isoformat()
    )
    
    print(f"[PPT大纲生成器] 成功生成 {len(slides)} 页PPT")
    return outline


def generate_slide_content(
    outline: PPTOutline,
    slide_number: int
) -> Dict[str, Any]:
    """生成单页幻灯片详细内容"""
    print(f"[幻灯片内容生成器] 开始生成第{slide_number}页...")
    
    previous_content = ""
    if slide_number > 1 and slide_number <= len(outline.slides):
        prev_slide = outline.slides[slide_number - 2]
        previous_content = prev_slide.content[:100]
    
    current_slide = outline.slides[slide_number - 1] if slide_number <= len(outline.slides) else None
    
    if not current_slide:
        return {"error": "幻灯片不存在"}
    
    _response = content_agent.invoke({
        "messages": [HumanMessage(content=f"""幻灯片序号: {slide_number}
幻灯片标题: {current_slide.title}
所属章节: {outline.chapter}
教学目标: {', '.join(['掌握核心概念', '理解原理', '应用实践'])}
前置内容: {previous_content}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "slide_number": slide_number,
        "title": results.title,
        "content": results.content,
        "layout": results.layout,
        "image_suggestions": results.image_suggestions,
        "speaker_notes": results.speaker_notes,
        "duration_minutes": results.duration_minutes
    }


def review_ppt_outline(outline: PPTOutline) -> Dict[str, Any]:
    """评审PPT大纲"""
    print("[PPT评审器] 开始评审PPT大纲...")
    
    outline_str = f"""标题: {outline.title}
学科: {outline.subject}
年级: {outline.grade}
章节: {outline.chapter}
总页数: {outline.total_slides}
预估时长: {outline.estimated_duration_minutes}分钟

幻灯片列表:
"""
    for slide in outline.slides:
        outline_str += f"  {slide.slide_number}. {slide.title} ({slide.layout})\n"
    
    _response = review_agent.invoke({
        "messages": [HumanMessage(content=outline_str)]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "score": results.score,
        "comments": results.comments,
        "suggestions": results.suggestions
    }


def create_ppt(
    subject: str,
    grade: str,
    chapter: str,
    teaching_objectives: List[str],
    duration_minutes: int = 45
) -> Dict[str, Any]:
    """创建PPT课件"""
    outline = generate_ppt_outline(subject, grade, chapter, teaching_objectives, duration_minutes)
    review = review_ppt_outline(outline)
    
    return {
        "outline_id": outline.outline_id,
        "title": outline.title,
        "subject": outline.subject,
        "grade": outline.grade,
        "chapter": outline.chapter,
        "total_slides": outline.total_slides,
        "estimated_duration_minutes": outline.estimated_duration_minutes,
        "slides": [s.dict() for s in outline.slides],
        "review": review,
        "status": outline.status,
        "created_at": outline.created_at
    }


def get_ppt_detail(outline_id: str) -> Dict[str, Any]:
    """获取PPT详情"""
    return {"error": "PPT不存在", "outline_id": outline_id}


def delete_ppt(outline_id: str) -> Dict[str, Any]:
    """删除PPT"""
    return {"success": True, "outline_id": outline_id}


if __name__ == "__main__":
    result = create_ppt(
        subject="数学",
        grade="八年级",
        chapter="勾股定理",
        teaching_objectives=["掌握勾股定理定义", "理解勾股定理证明", "应用勾股定理解题"],
        duration_minutes=45
    )
    
    print("\n========== PPT课件生成结果 ==========")
    print(f"标题: {result['title']}")
    print(f"学科: {result['subject']}")
    print(f"年级: {result['grade']}")
    print(f"总页数: {result['total_slides']}")
    print(f"预估时长: {result['estimated_duration_minutes']}分钟")
    print(f"\n📊 评审结果:")
    print(f"  评分: {result['review']['score']}分")
    print(f"  优点: {', '.join(result['review']['comments'])}")
    print(f"  建议: {', '.join(result['review']['suggestions'])}")
    print(f"\n📑 幻灯片列表:")
    for slide in result['slides'][:5]:
        print(f"  {slide['slide_number']}. {slide['title']} ({slide['duration_minutes']}分钟)")