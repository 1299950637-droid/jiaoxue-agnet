"""
专业学习辅导机器人（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .states.tutoring import TutoringSession, DiagnosticResult, TutoringPlan
from .tutoring_agents import diagnostic_agent, analysis_agent, tutoring_agent, feedback_agent
from langchain.messages import HumanMessage


def generate_diagnostic_questions(
    subject: str,
    grade: str,
    knowledge_points: List[str]
) -> List[Dict[str, Any]]:
    """生成诊断测验题目"""
    print("[诊断测验生成器] 开始生成诊断题目...")
    
    _response = diagnostic_agent.invoke({
        "messages": [HumanMessage(content=f"""## 课程信息
- 学科: {subject}
- 年级: {grade}
- 知识点: {', '.join(knowledge_points)}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    questions = []
    for i, q in enumerate(results.questions):
        questions.append({
            "question_id": f"diag_{i+1}",
            "content": q.content,
            "options": q.options,
            "correct_answer": q.correct_answer,
            "difficulty": q.difficulty,
            "knowledge_point": q.knowledge_point
        })
    
    print(f"[诊断测验生成器] 成功生成 {len(questions)} 道诊断题")
    return questions


def analyze_diagnostic_results(
    subject: str,
    grade: str,
    questions: List[Dict[str, Any]],
    student_answers: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """分析诊断结果"""
    print("[学习分析器] 开始分析诊断结果...")
    
    results_str = ""
    for q in questions:
        sa = next((a for a in student_answers if a["question_id"] == q["question_id"]), None)
        if sa:
            results_str += f"""题目ID: {q['question_id']}
知识点: {q['knowledge_point']}
学生答案: {sa['student_answer']}
正确答案: {q['correct_answer']}
是否正确: {sa['student_answer'] == q['correct_answer']}\n\n"""
    
    _response = analysis_agent.invoke({
        "messages": [HumanMessage(content=f"""## 诊断结果
{results_str}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "weak_points": results.weak_points,
        "mastery_summary": results.mastery_summary,
        "tutoring_goals": results.tutoring_goals,
        "tutoring_strategy": results.tutoring_strategy,
        "recommended_sessions": results.recommended_sessions
    }


def generate_tutoring_content(
    subject: str,
    grade: str,
    knowledge_point: str,
    difficulty: str,
    weak_points: List[str]
) -> Dict[str, Any]:
    """生成辅导内容"""
    print(f"[辅导讲解器] 开始讲解: {knowledge_point}")
    
    _response = tutoring_agent.invoke({
        "messages": [HumanMessage(content=f"""## 当前知识点
- 知识点: {knowledge_point}
- 难度级别: {difficulty}

## 学生情况
- 年级: {grade}
- 薄弱环节: {', '.join(weak_points)}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "explanation": results.explanation,
        "examples": results.examples,
        "practice_question": {
            "content": results.practice_question.content,
            "options": results.practice_question.options,
            "answer": results.practice_question.answer,
            "explanation": results.practice_question.explanation
        },
        "key_points": results.key_points,
        "next_step": results.next_step
    }


def provide_feedback(
    knowledge_point: str,
    student_answer: str,
    correct_answer: str
) -> Dict[str, Any]:
    """提供学习反馈"""
    print("[学习反馈器] 开始提供反馈...")
    
    _response = feedback_agent.invoke({
        "messages": [HumanMessage(content=f"""## 学生答题情况
- 知识点: {knowledge_point}
- 学生答案: {student_answer}
- 正确答案: {correct_answer}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "is_correct": results.is_correct,
        "feedback": results.feedback,
        "error_analysis": results.error_analysis,
        "suggestion": results.suggestion,
        "further_practice": results.further_practice
    }


def create_tutoring_session(
    student_id: str,
    student_name: str,
    subject: str,
    grade: str,
    knowledge_points: List[str]
) -> Dict[str, Any]:
    """创建辅导会话"""
    session_id = str(uuid.uuid4())
    
    questions = generate_diagnostic_questions(subject, grade, knowledge_points)
    
    session = TutoringSession(
        session_id=session_id,
        student_id=student_id,
        student_name=student_name,
        subject=subject,
        grade=grade,
        diagnostic_results=[],
        status="diagnosing",
        created_at=datetime.now().isoformat()
    )
    
    print(f"[辅导会话] 会话创建完成，ID: {session_id}")
    
    return {
        "session_id": session_id,
        "student_id": student_id,
        "student_name": student_name,
        "subject": subject,
        "grade": grade,
        "diagnostic_questions": questions,
        "status": session.status,
        "created_at": session.created_at
    }


def submit_diagnostic(
    session_id: str,
    student_answers: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """提交诊断答案"""
    return {
        "session_id": session_id,
        "analysis_result": "诊断分析结果"
    }


def start_tutoring(session_id: str, knowledge_point: str) -> Dict[str, Any]:
    """开始辅导"""
    return {
        "session_id": session_id,
        "knowledge_point": knowledge_point,
        "tutoring_content": "辅导内容"
    }


def get_session_detail(session_id: str) -> Dict[str, Any]:
    """获取会话详情"""
    return {"error": "会话不存在", "session_id": session_id}


def delete_session(session_id: str) -> Dict[str, Any]:
    """删除会话"""
    return {"success": True, "session_id": session_id}


if __name__ == "__main__":
    session = create_tutoring_session(
        student_id="s001",
        student_name="张三",
        subject="数学",
        grade="八年级",
        knowledge_points=["勾股定理定义", "勾股定理证明", "勾股定理应用"]
    )
    
    print("\n========== 辅导会话创建结果 ==========")
    print(f"会话ID: {session['session_id']}")
    print(f"学生: {session['student_name']}")
    print(f"学科: {session['subject']}")
    print(f"年级: {session['grade']}")
    print(f"诊断题数量: {len(session['diagnostic_questions'])}")
    print(f"\n📝 诊断题目:")
    for q in session['diagnostic_questions'][:3]:
        print(f"  - {q['content'][:40]}... ({q['knowledge_point']})")
    
    tutoring_content = generate_tutoring_content(
        subject="数学",
        grade="八年级",
        knowledge_point="勾股定理定义",
        difficulty="medium",
        weak_points=["勾股定理定义"]
    )
    
    print(f"\n🎓 辅导内容:")
    print(f"  讲解: {tutoring_content['explanation'][:100]}...")
    print(f"  要点: {', '.join(tutoring_content['key_points'])}")