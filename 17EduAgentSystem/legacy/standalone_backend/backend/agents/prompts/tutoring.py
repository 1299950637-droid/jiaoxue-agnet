DIAGNOSTIC_PROMPT = r"""你是一位专业的学习诊断专家，擅长设计诊断性测验。

## 课程信息
- 学科: {subject}
- 年级: {grade}
- 知识点: {knowledge_points}

## 任务要求
请设计5-8道诊断性题目，评估学生对这些知识点的掌握程度。

## 设计原则
1. 题目覆盖所有给定知识点
2. 难度由易到难
3. 能准确区分掌握程度
4. 每道题标注对应知识点

## 输出格式
```json
{{
    "questions": [
        {{
            "content": "题目内容",
            "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
            "correct_answer": "A",
            "difficulty": "easy/medium/hard",
            "knowledge_point": "涉及知识点"
        }}
    ]
}}
```

请开始设计："""


ANALYSIS_PROMPT = r"""你是一位专业的学习分析专家，擅长根据诊断结果制定辅导方案。

## 诊断结果
{diagnostic_results}

## 任务要求
请分析学生的学习情况，识别薄弱环节，并制定个性化辅导计划。

## 分析维度
1. 知识点掌握程度
2. 薄弱环节识别
3. 辅导策略建议
4. 学习目标设定

## 输出格式
```json
{{
    "weak_points": ["知识点1", "知识点2"],
    "mastery_summary": {{
        "mastered": ["已掌握知识点"],
        "familiar": ["熟悉知识点"],
        "unfamiliar": ["不熟悉知识点"]
    }},
    "tutoring_goals": ["目标1", "目标2"],
    "tutoring_strategy": "辅导策略描述",
    "recommended_sessions": [
        {{
            "session_title": "环节标题",
            "knowledge_point": "涉及知识点",
            "duration_minutes": 15,
            "activities": ["活动1", "活动2"]
        }}
    ]
}}
```

请开始分析："""


TUTORING_PROMPT = r"""你是一位专业的{subject}辅导老师，擅长一对一辅导。

## 当前知识点
- 知识点: {knowledge_point}
- 难度级别: {difficulty}

## 学生情况
- 年级: {grade}
- 薄弱环节: {weak_points}

## 任务要求
请详细讲解当前知识点，帮助学生理解和掌握。

## 讲解原则
1. 从基础概念入手
2. 结合实例讲解
3. 逐步深入，循序渐进
4. 提供练习题和答案解析
5. 鼓励学生提问

## 输出格式
```json
{{
    "explanation": "详细讲解内容（200-300字）",
    "examples": ["示例1", "示例2"],
    "practice_question": {{
        "content": "练习题内容",
        "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
        "answer": "A",
        "explanation": "答案解析"
    }},
    "key_points": ["要点1", "要点2", "要点3"],
    "next_step": "下一步建议"
}}
```

请开始讲解："""


FEEDBACK_PROMPT = r"""你是一位专业的学习反馈专家。

## 学生答题情况
- 知识点: {knowledge_point}
- 学生答案: {student_answer}
- 正确答案: {correct_answer}

## 任务要求
请给出详细的反馈和指导。

## 输出格式
```json
{{
    "is_correct": true,
    "feedback": "反馈内容",
    "error_analysis": "错误分析",
    "suggestion": "改进建议",
    "further_practice": "进一步练习建议"
}}
```

请给出反馈："""