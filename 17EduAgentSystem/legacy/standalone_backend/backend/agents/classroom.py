"""
课堂互动助教智能体（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .states.classroom import ClassroomSession, InteractionActivity
from .classroom_agents import activity_agent, quiz_agent, poll_agent, discussion_agent
from langchain.messages import HumanMessage


def generate_activities(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str],
    duration_minutes: int = 45
) -> List[InteractionActivity]:
    """生成课堂互动活动"""
    print("[课堂活动生成器] 开始生成互动活动...")
    
    _response = activity_agent.invoke({
        "messages": [HumanMessage(content=f"""学科: {subject}
年级: {grade}
章节: {chapter}
知识点: {', '.join(knowledge_points)}
课堂时长: {duration_minutes}分钟""")]
    })
    
    results = _response.get("structured_response", _response)
    
    activities = []
    for i, act in enumerate(results.activities):
        activities.append(InteractionActivity(
            activity_id=f"act_{i+1}",
            activity_type=act.activity_type,
            title=act.title,
            description=act.description,
            duration_minutes=act.duration_minutes,
            max_participants=act.max_participants,
            status="pending"
        ))
    
    print(f"[课堂活动生成器] 成功生成 {len(activities)} 个互动活动")
    return activities


def generate_quiz(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str]
) -> Dict[str, Any]:
    """生成随堂测验"""
    print("[随堂测验生成器] 开始生成测验题目...")
    
    _response = quiz_agent.invoke({
        "messages": [HumanMessage(content=f"""学科: {subject}
年级: {grade}
章节: {chapter}
知识点: {', '.join(knowledge_points)}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "questions": [
            {
                "question_id": f"q_{i+1}",
                "content": q.content,
                "options": q.options,
                "correct_answer": q.correct_answer,
                "difficulty": q.difficulty,
                "time_limit_seconds": q.time_limit_seconds
            }
            for i, q in enumerate(results.questions)
        ]
    }


def generate_poll(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str]
) -> Dict[str, Any]:
    """生成课堂投票"""
    print("[课堂投票生成器] 开始生成投票问题...")
    
    _response = poll_agent.invoke({
        "messages": [HumanMessage(content=f"""学科: {subject}
年级: {grade}
章节: {chapter}
知识点: {', '.join(knowledge_points)}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "polls": [
            {
                "poll_id": f"poll_{i+1}",
                "question": p.question,
                "options": [{"option_id": f"opt_{j+1}", "text": opt, "votes": 0} for j, opt in enumerate(p.options)],
                "multiple_choice": p.multiple_choice
            }
            for i, p in enumerate(results.polls)
        ]
    }


def generate_discussion(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str]
) -> Dict[str, Any]:
    """生成讨论话题"""
    print("[讨论话题生成器] 开始生成讨论话题...")
    
    _response = discussion_agent.invoke({
        "messages": [HumanMessage(content=f"""学科: {subject}
年级: {grade}
章节: {chapter}
知识点: {', '.join(knowledge_points)}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "topics": [
            {
                "topic_id": f"topic_{i+1}",
                "title": t.title,
                "description": t.description,
                "guiding_questions": t.guiding_questions
            }
            for i, t in enumerate(results.topics)
        ]
    }


def create_classroom_session(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str],
    duration_minutes: int = 45
) -> Dict[str, Any]:
    """创建课堂互动会话"""
    session_id = str(uuid.uuid4())
    
    activities = generate_activities(subject, grade, chapter, knowledge_points, duration_minutes)
    
    session = ClassroomSession(
        session_id=session_id,
        subject=subject,
        grade=grade,
        chapter=chapter,
        activities=activities,
        current_activity_index=-1,
        status="preparing",
        created_at=datetime.now().isoformat()
    )
    
    print(f"[课堂会话] 会话创建完成，会话ID: {session_id}")
    
    return {
        "session_id": session_id,
        "subject": subject,
        "grade": grade,
        "chapter": chapter,
        "activities": [a.dict() for a in activities],
        "total_activities": len(activities),
        "total_duration_minutes": sum(a.duration_minutes for a in activities),
        "status": session.status,
        "created_at": session.created_at
    }


def start_activity(session_id: str, activity_index: int) -> Dict[str, Any]:
    """开始指定活动"""
    return {
        "session_id": session_id,
        "activity_index": activity_index,
        "status": "active"
    }


def end_activity(session_id: str) -> Dict[str, Any]:
    """结束当前活动"""
    return {
        "session_id": session_id,
        "status": "completed"
    }


def get_session_detail(session_id: str) -> Dict[str, Any]:
    """获取会话详情"""
    return {"error": "会话不存在", "session_id": session_id}


def delete_session(session_id: str) -> Dict[str, Any]:
    """删除会话"""
    return {"success": True, "session_id": session_id}


if __name__ == "__main__":
    result = create_classroom_session(
        subject="数学",
        grade="八年级",
        chapter="勾股定理",
        knowledge_points=["勾股定理定义", "勾股定理证明", "勾股定理应用"],
        duration_minutes=45
    )
    
    print("\n========== 课堂互动活动生成结果 ==========")
    print(f"会话ID: {result['session_id']}")
    print(f"学科: {result['subject']}")
    print(f"年级: {result['grade']}")
    print(f"章节: {result['chapter']}")
    print(f"总活动数: {result['total_activities']}")
    print(f"总时长: {result['total_duration_minutes']}分钟")
    print(f"\n🎯 互动活动列表:")
    for act in result['activities']:
        print(f"  - {act['title']} ({act['activity_type']}, {act['duration_minutes']}分钟)")