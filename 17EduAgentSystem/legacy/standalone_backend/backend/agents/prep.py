"""
个性化预习内容生成智能体（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .states.prep import PrepSession, PrepMaterial, WarmupQuestion
from .prep_agents import material_agent, warmup_agent, reading_agent
from langchain.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate


def generate_prep_materials(state: PrepSession) -> List[PrepMaterial]:
    """生成预习材料"""
    print("[预习材料生成器] 开始生成预习材料...")
    
    template = ChatPromptTemplate.from_template(state.__class__.__name__)
    
    prompts = ChatPromptTemplate.from_template(
        "学科: {subject}\n年级: {grade}\n章节: {chapter}\n知识点: {knowledge_points}\n学生水平: {student_level}"
    )
    
    _response = material_agent.invoke({
        "messages": [HumanMessage(content=prompts.to_string().format(
            subject=state.subject,
            grade=state.grade,
            chapter=state.chapter,
            knowledge_points=", ".join(state.knowledge_points),
            student_level=state.student_level
        ))]
    })
    
    results = _response.get("structured_response", _response)
    
    materials = []
    for i, mat in enumerate(results.materials):
        materials.append(PrepMaterial(
            material_id=f"mat_{i+1}",
            title=mat.title,
            content=mat.content,
            material_type=mat.material_type,
            estimated_time_minutes=mat.estimated_time_minutes,
            difficulty=mat.difficulty,
            knowledge_points=mat.knowledge_points
        ))
    
    print(f"[预习材料生成器] 成功生成 {len(materials)} 个预习材料")
    return materials


def generate_warmup_questions(state: PrepSession) -> List[WarmupQuestion]:
    """生成预热题目"""
    print("[预热题生成器] 开始生成预热题目...")
    
    _response = warmup_agent.invoke({
        "messages": [HumanMessage(content=f"""学科: {state.subject}
年级: {state.grade}
章节: {state.chapter}
知识点: {', '.join(state.knowledge_points)}
学生水平: {state.student_level}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    questions = []
    for i, q in enumerate(results.questions):
        questions.append(WarmupQuestion(
            question_id=f"q_{i+1}",
            content=q.content,
            options=q.options,
            answer=q.answer,
            explanation=q.explanation,
            difficulty=q.difficulty
        ))
    
    print(f"[预热题生成器] 成功生成 {len(questions)} 道预热题")
    return questions


def generate_reading_list(state: PrepSession) -> List[Dict[str, Any]]:
    """生成阅读清单"""
    print("[阅读清单生成器] 开始推荐阅读材料...")
    
    _response = reading_agent.invoke({
        "messages": [HumanMessage(content=f"""学科: {state.subject}
年级: {state.grade}
章节: {state.chapter}
知识点: {', '.join(state.knowledge_points)}""")]
    })
    
    results = _response.get("structured_response", _response)
    return [
        {
            "title": item.title,
            "type": item.type,
            "description": item.description,
            "estimated_time_minutes": item.estimated_time_minutes
        }
        for item in results.reading_list
    ]


def create_prep_session(
    subject: str,
    grade: str,
    chapter: str,
    knowledge_points: List[str],
    student_level: str = "average",
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """创建预习会话"""
    if not session_id:
        session_id = str(uuid.uuid4())
    
    state = PrepSession(
        session_id=session_id,
        subject=subject,
        grade=grade,
        chapter=chapter,
        knowledge_points=knowledge_points,
        student_level=student_level
    )
    
    # 生成预习材料
    state.materials = generate_prep_materials(state)
    
    # 生成预热题
    state.warmup_questions = generate_warmup_questions(state)
    
    # 生成阅读清单
    state.reading_list = generate_reading_list(state)
    
    state.status = "generated"
    state.created_at = datetime.now().isoformat()
    
    print(f"[预习会话] 预习内容生成完成，会话ID: {session_id}")
    
    return {
        "session_id": session_id,
        "subject": subject,
        "grade": grade,
        "chapter": chapter,
        "materials": [m.dict() for m in state.materials],
        "warmup_questions": [q.dict() for q in state.warmup_questions],
        "reading_list": state.reading_list,
        "total_time_minutes": sum(m.estimated_time_minutes for m in state.materials),
        "status": state.status,
        "created_at": state.created_at
    }


def get_prep_session(session_id: str) -> Dict[str, Any]:
    """获取预习会话详情"""
    return {
        "error": "会话不存在",
        "session_id": session_id
    }


def delete_prep_session(session_id: str) -> Dict[str, Any]:
    """删除预习会话"""
    return {"success": True, "session_id": session_id}


if __name__ == "__main__":
    result = create_prep_session(
        subject="数学",
        grade="八年级",
        chapter="勾股定理",
        knowledge_points=["勾股定理定义", "勾股定理证明", "勾股定理应用"],
        student_level="average"
    )
    
    print("\n========== 预习内容生成结果 ==========")
    print(f"会话ID: {result['session_id']}")
    print(f"学科: {result['subject']}")
    print(f"年级: {result['grade']}")
    print(f"章节: {result['chapter']}")
    print(f"\n📚 预习材料 ({len(result['materials'])}个):")
    for mat in result['materials']:
        print(f"  - {mat['title']} ({mat['material_type']}, {mat['estimated_time_minutes']}分钟)")
    print(f"\n📝 预热题 ({len(result['warmup_questions'])}道):")
    for q in result['warmup_questions']:
        print(f"  - {q['content'][:30]}...")
    print(f"\n📖 阅读清单 ({len(result['reading_list'])}个):")
    for item in result['reading_list']:
        print(f"  - {item['title']} ({item['type']})")