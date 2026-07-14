"""
个性化错题本与推题智能体（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .states.mistake_book import MistakeBook, MistakeRecord, RecommendedQuestion
from .mistake_book_agents import error_analysis_agent, recommendation_agent, weak_points_agent
from langchain.messages import HumanMessage


def analyze_error(
    subject: str,
    chapter: str,
    knowledge_point: str,
    question_content: str,
    question_type: str,
    correct_answer: str,
    student_answer: str
) -> Dict[str, Any]:
    """分析错误原因"""
    print("[错误分析器] 开始分析错误原因...")
    
    _response = error_analysis_agent.invoke({
        "messages": [HumanMessage(content=f"""## 题目信息
- 学科: {subject}
- 章节: {chapter}
- 知识点: {knowledge_point}
- 题目内容: {question_content}
- 题目类型: {question_type}
- 正确答案: {correct_answer}
- 学生答案: {student_answer}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "error_type": results.error_type,
        "error_analysis": results.error_analysis,
        "improvement_suggestions": results.improvement_suggestions,
        "recommended_review_date": results.recommended_review_date
    }


def recommend_questions(
    subject: str,
    grade: str,
    weak_points: List[str],
    mistake_types: Dict[str, int]
) -> List[RecommendedQuestion]:
    """推荐针对性练习题"""
    print("[题目推荐器] 开始推荐练习题...")
    
    mistake_types_str = ", ".join([f"{k}: {v}次" for k, v in mistake_types.items()])
    
    _response = recommendation_agent.invoke({
        "messages": [HumanMessage(content=f"""## 学生信息
- 学科: {subject}
- 年级: {grade}
- 薄弱知识点: {', '.join(weak_points)}
- 错题类型分布: {mistake_types_str}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    questions = []
    for i, q in enumerate(results.questions):
        questions.append(RecommendedQuestion(
            question_id=f"rec_{i+1}",
            content=q.content,
            question_type=q.question_type,
            options=q.options,
            correct_answer=q.correct_answer,
            explanation=q.explanation,
            difficulty=q.difficulty,
            knowledge_point=q.knowledge_point,
            reason=q.reason
        ))
    
    print(f"[题目推荐器] 成功推荐 {len(questions)} 道题目")
    return questions


def analyze_weak_points(mistakes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """分析薄弱知识点"""
    print("[薄弱点分析器] 开始分析薄弱知识点...")
    
    mistakes_str = ""
    for m in mistakes:
        mistakes_str += f"""题目ID: {m['question_id']}
知识点: {m['knowledge_point']}
错误分析: {m['error_analysis']}
错误类型: {m.get('error_type', '未知')}\n\n"""
    
    _response = weak_points_agent.invoke({
        "messages": [HumanMessage(content=f"""## 学生错题记录
{mistakes_str}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "weak_points": results.weak_points,
        "mistake_type_distribution": results.mistake_type_distribution,
        "learning_suggestions": results.learning_suggestions,
        "overall_analysis": results.overall_analysis
    }


def add_mistake(
    book_id: str,
    question_id: str,
    question_content: str,
    question_type: str,
    correct_answer: str,
    student_answer: str,
    knowledge_point: str,
    subject: str,
    chapter: str
) -> Dict[str, Any]:
    """添加错题"""
    print(f"[错题本] 添加错题: {question_id}")
    
    analysis = analyze_error(
        subject, chapter, knowledge_point, question_content,
        question_type, correct_answer, student_answer
    )
    
    mistake = MistakeRecord(
        mistake_id=str(uuid.uuid4()),
        question_id=question_id,
        question_content=question_content,
        question_type=question_type,
        correct_answer=correct_answer,
        student_answer=student_answer,
        error_analysis=analysis["error_analysis"],
        knowledge_point=knowledge_point,
        subject=subject,
        chapter=chapter,
        mistake_count=1,
        last_mistake_date=datetime.now().isoformat(),
        mastered=False,
        recommended_review_date=analysis["recommended_review_date"]
    )
    
    return {
        "mistake_id": mistake.mistake_id,
        "error_type": analysis["error_type"],
        "error_analysis": analysis["error_analysis"],
        "improvement_suggestions": analysis["improvement_suggestions"],
        "recommended_review_date": analysis["recommended_review_date"]
    }


def create_mistake_book(student_id: str, student_name: str) -> Dict[str, Any]:
    """创建错题本"""
    book = MistakeBook(
        book_id=str(uuid.uuid4()),
        student_id=student_id,
        student_name=student_name,
        mistakes=[],
        recommended_questions=[],
        total_mistakes=0,
        mastered_count=0,
        created_at=datetime.now().isoformat(),
        updated_at=datetime.now().isoformat()
    )
    
    print(f"[错题本] 错题本创建完成，ID: {book.book_id}")
    
    return {
        "book_id": book.book_id,
        "student_id": student_id,
        "student_name": student_name,
        "total_mistakes": 0,
        "mastered_count": 0,
        "created_at": book.created_at
    }


def get_mistake_book(book_id: str) -> Dict[str, Any]:
    """获取错题本"""
    return {"error": "错题本不存在", "book_id": book_id}


def mark_mastered(book_id: str, mistake_id: str) -> Dict[str, Any]:
    """标记已掌握"""
    return {"success": True, "book_id": book_id, "mistake_id": mistake_id}


def delete_mistake(book_id: str, mistake_id: str) -> Dict[str, Any]:
    """删除错题"""
    return {"success": True, "book_id": book_id, "mistake_id": mistake_id}


if __name__ == "__main__":
    book = create_mistake_book("s001", "张三")
    
    mistake_result = add_mistake(
        book_id=book["book_id"],
        question_id="q1",
        question_content="勾股定理的表达式是什么？",
        question_type="fill",
        correct_answer="a² + b² = c²",
        student_answer="a + b = c",
        knowledge_point="勾股定理定义",
        subject="数学",
        chapter="勾股定理"
    )
    
    recommendations = recommend_questions(
        subject="数学",
        grade="八年级",
        weak_points=["勾股定理定义", "勾股定理应用"],
        mistake_types={"概念理解错误": 1, "计算失误": 0}
    )
    
    print("\n========== 错题本操作结果 ==========")
    print(f"错题本ID: {book['book_id']}")
    print(f"学生: {book['student_name']}")
    print(f"\n⚠️ 新增错题分析:")
    print(f"  错误类型: {mistake_result['error_type']}")
    print(f"  错误分析: {mistake_result['error_analysis']}")
    print(f"  改进建议:")
    for i, suggestion in enumerate(mistake_result['improvement_suggestions'], 1):
        print(f"    {i}. {suggestion}")
    print(f"\n📚 推荐练习 ({len(recommendations)}道):")
    for q in recommendations[:3]:
        print(f"  - {q.content[:30]}... ({q.difficulty})")