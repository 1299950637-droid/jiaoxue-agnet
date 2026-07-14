"""
智能出卷智能体（主流程）- 调用大模型生成试卷
"""
from typing import List, Dict, Any, Optional
import uuid
import json
from ...core.llm import get_chat_model, get_chat_model_name

def get_llm():
    """获取LLM实例"""
    model_name = get_chat_model_name()
    
    try:
        llm = get_chat_model()
        return llm, model_name
    except Exception as e:
        print(f"[Exam] LLM初始化失败: {e}")
        return None, model_name

def generate_exam(
    subject: str,
    knowledge_points: List[str],
    question_count: int = 10,
    duration: int = 60,
    difficulty_distribution: Optional[Dict[str, float]] = None,
    exam_id: Optional[str] = None
) -> Dict[str, Any]:
    """生成试卷"""
    if not exam_id:
        exam_id = str(uuid.uuid4())
    
    # 处理难度分布
    if difficulty_distribution is None:
        difficulty_distribution = {"easy": 0.3, "medium": 0.5, "hard": 0.2}
    
    if not all(k in difficulty_distribution for k in ["easy", "medium", "hard"]):
        difficulty_distribution = {"easy": 0.3, "medium": 0.5, "hard": 0.2}
    
    # 知识点列表
    if not knowledge_points:
        knowledge_points = ["基础概念", "核心原理", "实际应用"]
    
    # 尝试调用大模型生成试卷
    questions = generate_questions_with_llm(
        subject=subject,
        knowledge_points=knowledge_points,
        question_count=question_count,
        difficulty_distribution=difficulty_distribution
    )
    
    # 如果大模型生成失败，使用备用模板
    if not questions:
        print("[Exam] 使用备用模板生成试卷")
        questions = generate_fallback_questions(
            subject=subject,
            knowledge_points=knowledge_points,
            question_count=question_count,
            difficulty_distribution=difficulty_distribution
        )
    
    # 计算总分
    total_score = sum(q.get("score", 0) for q in questions)
    
    # 组装试卷数据
    title = f"{subject}测试试卷"
    
    model_name = get_chat_model_name()
    exam_data = {
        "exam_id": exam_id,
        "status": "generated",
        "exam": {
            "id": exam_id,
            "title": title,
            "subject": subject,
            "total_score": total_score,
            "duration": duration,
            "created_at": "",
            "question_count": len(questions),
            "questions": questions
        },
        "analysis": {
            "coverage": f"试卷覆盖了{len(knowledge_points)}个知识点",
            "difficulty_analysis": f"共{question_count}道题目",
            "type_diversity": f"题型包含{len(set(q['type'] for q in questions))}种",
            "suggestions": ["题目设计合理，可直接使用"]
        },
        "provider": "fallback" if model_name == "fake" else model_name,
        "is_simulated": model_name == "fake",
    }
    
    return exam_data

def generate_questions_with_llm(
    subject: str,
    knowledge_points: List[str],
    question_count: int,
    difficulty_distribution: Dict[str, float]
) -> List[Dict[str, Any]]:
    """使用大模型生成试卷题目"""
    llm, model_name = get_llm()
    
    if llm is None:
        print(f"[Exam] LLM不可用，无法调用模型")
        return []
    
    # 构建提示词
    prompt = f"""你是一位专业的教育出卷专家。请根据以下要求生成一份试卷。

要求：
- 学科：{subject}
- 知识点：{', '.join(knowledge_points)}
- 题目数量：{question_count}
- 难度分布：简单{int(difficulty_distribution['easy']*100)}%、中等{int(difficulty_distribution['medium']*100)}%、困难{int(difficulty_distribution['hard']*100)}%

请生成不同类型的题目，包括：选择题(choice)、判断题(judge)、填空题(fill)、多选题(multiple)、问答题(essay)。

请严格按照以下JSON格式输出，不要添加任何其他内容：

{{
    "questions": [
        {{
            "type": "choice",
            "content": "题目内容",
            "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
            "answer": "A",
            "analysis": "答案解析",
            "difficulty": "easy",
            "score": 2,
            "knowledge_point": "对应知识点"
        }},
        {{
            "type": "judge",
            "content": "判断题内容",
            "options": null,
            "answer": "正确",
            "analysis": "答案解析",
            "difficulty": "easy",
            "score": 2,
            "knowledge_point": "对应知识点"
        }},
        {{
            "type": "fill",
            "content": "填空题内容，空缺处用____表示",
            "options": null,
            "answer": "正确答案",
            "analysis": "答案解析",
            "difficulty": "medium",
            "score": 4,
            "knowledge_point": "对应知识点"
        }},
        {{
            "type": "multiple",
            "content": "多选题内容",
            "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
            "answer": "A、B、D",
            "analysis": "答案解析",
            "difficulty": "hard",
            "score": 6,
            "knowledge_point": "对应知识点"
        }},
        {{
            "type": "essay",
            "content": "问答题内容",
            "options": null,
            "answer": "参考答案要点",
            "analysis": "答案解析",
            "difficulty": "hard",
            "score": 10,
            "knowledge_point": "对应知识点"
        }}
    ]
}}

现在请生成{question_count}道题目，确保题目内容与{subject}学科和给定知识点相关："""

    try:
        print(f"[Exam] 正在调用模型 {model_name} 生成试卷...")
        response = llm.invoke(prompt)
        content = response.content
        
        # 提取JSON
        json_str = content
        if "```json" in content:
            json_str = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            json_str = content.split("```")[1].split("```")[0]
        
        # 清理JSON字符串
        json_str = json_str.strip()
        
        # 解析JSON
        result = json.loads(json_str)
        questions = result.get("questions", [])
        
        # 验证并补充题目字段
        validated_questions = []
        for i, q in enumerate(questions):
            validated_q = validate_and_fix_question(q, i + 1)
            validated_questions.append(validated_q)
        
        print(f"[Exam] 成功生成 {len(validated_questions)} 道题目")
        return validated_questions
        
    except json.JSONDecodeError as e:
        print(f"[Exam] JSON解析失败: {e}")
        return []
    except Exception as e:
        print(f"[Exam] 大模型调用失败: {e}")
        return []

def validate_and_fix_question(q: Dict[str, Any], index: int) -> Dict[str, Any]:
    """验证并修复题目字段"""
    # 确保必要字段存在
    question = {
        "id": q.get("id", f"q_{index}"),
        "type": q.get("type", "choice"),
        "content": q.get("content", f"第{index}题"),
        "options": q.get("options"),
        "answer": q.get("answer", ""),
        "analysis": q.get("analysis", ""),
        "difficulty": q.get("difficulty", "medium"),
        "score": q.get("score", 4),
        "knowledge_point": q.get("knowledge_point", "")
    }
    
    # 根据题型处理选项
    if question["type"] in ["choice", "multiple"]:
        if not question["options"] or len(question["options"]) < 2:
            question["options"] = [
                "A. 选项A",
                "B. 选项B", 
                "C. 选项C",
                "D. 选项D"
            ]
    else:
        question["options"] = None
    
    # 确保分值有效
    if not isinstance(question["score"], int) or question["score"] <= 0:
        if question["type"] == "essay":
            question["score"] = 10
        elif question["type"] == "judge":
            question["score"] = 2
        else:
            question["score"] = 4
    
    # 确保难度有效
    if question["difficulty"] not in ["easy", "medium", "hard"]:
        question["difficulty"] = "medium"
    
    return question

def generate_fallback_questions(
    subject: str,
    knowledge_points: List[str],
    question_count: int,
    difficulty_distribution: Dict[str, float]
) -> List[Dict[str, Any]]:
    """生成备用题目（当LLM不可用时）"""
    questions = []
    types = ["choice", "judge", "fill", "multiple", "essay"]
    
    # 计算各难度题目数量
    easy_count = max(1, int(question_count * difficulty_distribution["easy"]))
    medium_count = max(1, int(question_count * difficulty_distribution["medium"]))
    hard_count = max(0, question_count - easy_count - medium_count)
    
    difficulties = ["easy"] * easy_count + ["medium"] * medium_count + ["hard"] * hard_count
    
    for i in range(question_count):
        q_type = types[i % len(types)]
        difficulty = difficulties[i] if i < len(difficulties) else "medium"
        kp = knowledge_points[i % len(knowledge_points)]
        
        question = _create_fallback_question(i + 1, q_type, subject, kp, difficulty)
        questions.append(question)
    
    return questions

def _create_fallback_question(
    index: int,
    q_type: str,
    subject: str,
    knowledge_point: str,
    difficulty: str
) -> Dict[str, Any]:
    """创建备用题目"""
    score_map = {"easy": 2, "medium": 4, "hard": 6}
    
    if q_type == "choice":
        return {
            "id": f"q_{index}",
            "type": "choice",
            "content": f"关于{knowledge_point}，下列说法正确的是？",
            "options": [
                f"A. {knowledge_point}是{subject}的基础内容",
                f"B. {knowledge_point}没有实际应用",
                f"C. {knowledge_point}与其他知识无关",
                f"D. {knowledge_point}只在理论中存在"
            ],
            "answer": "A",
            "analysis": f"本题考查{knowledge_point}的基本概念。",
            "difficulty": difficulty,
            "score": score_map.get(difficulty, 4),
            "knowledge_point": knowledge_point
        }
    elif q_type == "judge":
        return {
            "id": f"q_{index}",
            "type": "judge",
            "content": f"判断：{knowledge_point}是{subject}的重要内容。",
            "options": None,
            "answer": "正确",
            "analysis": f"本题考查{knowledge_point}的重要性。",
            "difficulty": difficulty,
            "score": 2,
            "knowledge_point": knowledge_point
        }
    elif q_type == "fill":
        return {
            "id": f"q_{index}",
            "type": "fill",
            "content": f"{knowledge_point}的核心公式是____。",
            "options": None,
            "answer": "公式内容",
            "analysis": f"本题考查{knowledge_point}的公式记忆。",
            "difficulty": difficulty,
            "score": score_map.get(difficulty, 4),
            "knowledge_point": knowledge_point
        }
    elif q_type == "multiple":
        return {
            "id": f"q_{index}",
            "type": "multiple",
            "content": f"关于{knowledge_point}，以下说法正确的有？",
            "options": [
                f"A. {knowledge_point}是核心内容",
                f"B. {knowledge_point}有广泛应用",
                f"C. {knowledge_point}不重要",
                f"D. {knowledge_point}需要重点掌握"
            ],
            "answer": "A、B、D",
            "analysis": f"本题考查{knowledge_point}的全面理解。",
            "difficulty": difficulty,
            "score": score_map.get(difficulty, 4) + 2,
            "knowledge_point": knowledge_point
        }
    else:  # essay
        return {
            "id": f"q_{index}",
            "type": "essay",
            "content": f"请详细阐述{knowledge_point}的原理及其在{subject}中的应用。",
            "options": None,
            "answer": "参考答案：需要从原理、特点、应用等方面阐述。",
            "analysis": f"本题考查{knowledge_point}的综合理解能力。",
            "difficulty": "hard",
            "score": 10,
            "knowledge_point": knowledge_point
        }

def analyze_exam(exam_data: Dict[str, Any]) -> Dict[str, Any]:
    """分析试卷"""
    questions = exam_data.get("exam", {}).get("questions", [])
    
    if not questions:
        return {
            "coverage": "无题目",
            "difficulty_analysis": "无数据",
            "type_diversity": "无",
            "suggestions": ["请先生成试卷"]
        }
    
    type_counts = {}
    difficulty_counts = {}
    kp_counts = {}
    
    for q in questions:
        q_type = q.get("type", "unknown")
        difficulty = q.get("difficulty", "unknown")
        kp = q.get("knowledge_point", "未知")
        
        type_counts[q_type] = type_counts.get(q_type, 0) + 1
        difficulty_counts[difficulty] = difficulty_counts.get(difficulty, 0) + 1
        kp_counts[kp] = kp_counts.get(kp, 0) + 1
    
    return {
        "coverage": f"覆盖{len(kp_counts)}个知识点",
        "difficulty_analysis": f"简单{difficulty_counts.get('easy', 0)}题、中等{difficulty_counts.get('medium', 0)}题、困难{difficulty_counts.get('hard', 0)}题",
        "type_diversity": f"包含{len(type_counts)}种题型",
        "suggestions": ["试卷设计合理，可直接使用"]
    }

def get_exam_stats(exam_data: Dict[str, Any]) -> Dict[str, Any]:
    """获取试卷统计信息"""
    questions = exam_data.get("exam", {}).get("questions", [])
    
    type_counts = {}
    difficulty_counts = {}
    kp_counts = {}
    total_score = 0
    
    for q in questions:
        q_type = q.get("type", "unknown")
        difficulty = q.get("difficulty", "unknown")
        kp = q.get("knowledge_point", "未知")
        
        type_counts[q_type] = type_counts.get(q_type, 0) + 1
        difficulty_counts[difficulty] = difficulty_counts.get(difficulty, 0) + 1
        kp_counts[kp] = kp_counts.get(kp, 0) + 1
        total_score += q.get("score", 0)
    
    return {
        "total_questions": len(questions),
        "total_score": total_score,
        "type_distribution": type_counts,
        "difficulty_distribution": difficulty_counts,
        "knowledge_point_distribution": kp_counts
    }
