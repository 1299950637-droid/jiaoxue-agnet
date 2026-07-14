"""
作业批改与评分智能体（主流程）
"""
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from .states.grading import GradingResult, StudentAnswer, GradingQuestion
from .grading_agents import grading_agent, subjective_grading_agent, comment_agent
from langchain.messages import HumanMessage


def grade_objective_questions(
    questions: List[Dict[str, Any]],
    student_answers: List[Dict[str, Any]]
) -> List[StudentAnswer]:
    """批改客观题"""
    print("[客观题批改器] 开始批改客观题...")
    
    questions_info = ""
    for q in questions:
        questions_info += f"""题目ID: {q['question_id']}
题型: {q['question_type']}
内容: {q['content']}
正确答案: {q['correct_answer']}
分值: {q['score']}\n\n"""
    
    student_answers_str = ""
    for sa in student_answers:
        student_answers_str += f"""题目ID: {sa['question_id']}
学生答案: {sa['student_answer']}\n\n"""
    
    _response = grading_agent.invoke({
        "messages": [HumanMessage(content=f"""## 题目信息
{questions_info}

## 学生答案
{student_answers_str}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    graded_answers = []
    for result in results.results:
        graded_answers.append(StudentAnswer(
            question_id=result.question_id,
            student_answer="",
            is_correct=result.is_correct,
            earned_score=result.earned_score,
            feedback=result.feedback,
            error_analysis=result.error_analysis
        ))
    
    print(f"[客观题批改器] 成功批改 {len(graded_answers)} 道题目")
    return graded_answers


def grade_subjective_question(
    subject: str,
    question_content: str,
    correct_answer: str,
    student_answer: str,
    score: int
) -> Dict[str, Any]:
    """批改主观题"""
    print("[主观题批改器] 开始批改主观题...")
    
    _response = subjective_grading_agent.invoke({
        "messages": [HumanMessage(content=f"""## 学科
{subject}

## 题目
{question_content}

## 正确答案要点
{correct_answer}

## 学生答案
{student_answer}

## 分值
{score}分""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "earned_score": results.earned_score,
        "feedback": results.feedback,
        "error_analysis": results.error_analysis,
        "improvement_suggestions": results.improvement_suggestions
    }


def generate_overall_comment(
    subject: str,
    student_name: str,
    total_score: int,
    earned_score: int,
    question_results: str
) -> Dict[str, Any]:
    """生成总体评价"""
    print("[总体评价器] 开始生成总体评价...")
    
    score_rate = round(earned_score / total_score * 100, 1)
    
    _response = comment_agent.invoke({
        "messages": [HumanMessage(content=f"""## 批改结果
- 学科: {subject}
- 学生: {student_name}
- 总分: {total_score}
- 得分: {earned_score}
- 得分率: {score_rate}%

## 各题得分情况
{question_results}""")]
    })
    
    results = _response.get("structured_response", _response)
    
    return {
        "grade": results.grade,
        "overall_comment": results.overall_comment,
        "improvement_suggestions": results.improvement_suggestions
    }


def grade_assignment(
    student_id: str,
    student_name: str,
    subject: str,
    chapter: str,
    questions: List[Dict[str, Any]],
    student_answers: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """批改作业"""
    print(f"[作业批改] 开始批改 {student_name} 的作业...")
    
    total_score = sum(q.get("score", 0) for q in questions)
    
    answers = []
    for q in questions:
        sa = next((a for a in student_answers if a["question_id"] == q["question_id"]), None)
        if sa is None:
            continue
        
        if q["question_type"] in ["choice", "judge", "fill", "multiple"]:
            is_correct = sa["student_answer"] == q["correct_answer"]
            earned_score = q["score"] if is_correct else 0
            feedback = "回答正确" if is_correct else "回答错误"
            error_analysis = f"正确答案是: {q['correct_answer']}" if not is_correct else ""
        else:
            subjective_result = grade_subjective_question(
                subject, q["content"], q["correct_answer"], sa["student_answer"], q["score"]
            )
            earned_score = subjective_result["earned_score"]
            is_correct = earned_score == q["score"]
            feedback = subjective_result["feedback"]
            error_analysis = subjective_result["error_analysis"]
        
        answers.append(StudentAnswer(
            question_id=q["question_id"],
            student_answer=sa["student_answer"],
            is_correct=is_correct,
            earned_score=earned_score,
            feedback=feedback,
            error_analysis=error_analysis
        ))
    
    earned_score = sum(a.earned_score for a in answers)
    score_rate = round(earned_score / total_score * 100, 1) if total_score > 0 else 0
    
    question_results = ""
    for a in answers:
        q = next((q for q in questions if q["question_id"] == a.question_id), None)
        if q:
            question_results += f"- {q['question_id']}: {a.earned_score}/{q['score']}分\n"
    
    comment = generate_overall_comment(subject, student_name, total_score, earned_score, question_results)
    
    result = GradingResult(
        result_id=str(uuid.uuid4()),
        student_id=student_id,
        student_name=student_name,
        subject=subject,
        chapter=chapter,
        total_score=total_score,
        earned_score=earned_score,
        score_rate=score_rate,
        answers=answers,
        grade=comment["grade"],
        overall_comment=comment["overall_comment"],
        improvement_suggestions=comment["improvement_suggestions"],
        status="completed",
        created_at=datetime.now().isoformat()
    )
    
    print(f"[作业批改] 批改完成，得分: {earned_score}/{total_score}")
    
    return {
        "result_id": result.result_id,
        "student_id": student_id,
        "student_name": student_name,
        "subject": subject,
        "chapter": chapter,
        "total_score": total_score,
        "earned_score": earned_score,
        "score_rate": score_rate,
        "grade": comment["grade"],
        "overall_comment": comment["overall_comment"],
        "improvement_suggestions": comment["improvement_suggestions"],
        "answers": [a.dict() for a in answers],
        "status": result.status,
        "created_at": result.created_at
    }


def get_grading_result(result_id: str) -> Dict[str, Any]:
    """获取批改结果"""
    return {"error": "批改结果不存在", "result_id": result_id}


def delete_grading_result(result_id: str) -> Dict[str, Any]:
    """删除批改结果"""
    return {"success": True, "result_id": result_id}


if __name__ == "__main__":
    questions = [
        {
            "question_id": "q1",
            "content": "勾股定理的表达式是什么？",
            "question_type": "fill",
            "correct_answer": "a² + b² = c²",
            "score": 5
        },
        {
            "question_id": "q2",
            "content": "判断：直角三角形中，斜边一定大于直角边",
            "question_type": "judge",
            "correct_answer": "正确",
            "score": 3
        },
        {
            "question_id": "q3",
            "content": "请详细阐述勾股定理的证明方法",
            "question_type": "essay",
            "correct_answer": "1. 面积法：通过正方形面积证明\n2. 相似三角形法\n3. 向量法",
            "score": 12
        }
    ]
    
    student_answers = [
        {"question_id": "q1", "student_answer": "a² + b² = c²"},
        {"question_id": "q2", "student_answer": "正确"},
        {"question_id": "q3", "student_answer": "勾股定理可以用面积法证明，通过构造正方形来推导"}
    ]
    
    result = grade_assignment(
        student_id="s001",
        student_name="张三",
        subject="数学",
        chapter="勾股定理",
        questions=questions,
        student_answers=student_answers
    )
    
    print("\n========== 作业批改结果 ==========")
    print(f"学生: {result['student_name']}")
    print(f"学科: {result['subject']}")
    print(f"章节: {result['chapter']}")
    print(f"得分: {result['earned_score']}/{result['total_score']} ({result['score_rate']}%)")
    print(f"等级: {result['grade']}")
    print(f"\n📝 评语: {result['overall_comment']}")
    print(f"\n💡 改进建议:")
    for i, suggestion in enumerate(result['improvement_suggestions'], 1):
        print(f"  {i}. {suggestion}")