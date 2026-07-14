ERROR_ANALYSIS_PROMPT = r"""你是一位专业的教育诊断专家，擅长分析学生的错误原因。

## 题目信息
- 学科: {subject}
- 章节: {chapter}
- 知识点: {knowledge_point}
- 题目内容: {question_content}
- 题目类型: {question_type}
- 正确答案: {correct_answer}
- 学生答案: {student_answer}

## 任务要求
请分析学生错误的原因，并给出改进建议。

## 分析维度
1. 概念理解错误
2. 计算失误
3. 审题不清
4. 知识混淆
5. 解题方法错误
6. 其他原因

## 输出格式
```json
{{
    "error_type": "概念理解错误",
    "error_analysis": "详细分析错误原因（50-100字）",
    "improvement_suggestions": ["建议1", "建议2"],
    "recommended_review_date": "3天后"
}}
```

请开始分析："""


RECOMMENDATION_PROMPT = r"""你是一位专业的教育推荐专家，擅长根据学生错题推荐针对性练习。

## 学生信息
- 学科: {subject}
- 年级: {grade}
- 薄弱知识点: {weak_points}
- 错题类型分布: {mistake_types}

## 任务要求
请推荐5-10道针对性练习题，帮助学生巩固薄弱知识点。

## 设计原则
1. 题目类型多样化
2. 难度循序渐进
3. 针对薄弱知识点
4. 每道题给出详细解析

## 输出格式
```json
{{
    "questions": [
        {{
            "content": "题目内容",
            "question_type": "choice/judge/fill/multiple/essay",
            "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
            "correct_answer": "A",
            "explanation": "答案解析（50-100字）",
            "difficulty": "easy/medium/hard",
            "knowledge_point": "涉及知识点",
            "reason": "推荐理由"
        }}
    ]
}}
```

请开始推荐："""


WEAK_POINTS_ANALYSIS_PROMPT = r"""你是一位专业的学习分析专家。

## 学生错题记录
{mistakes}

## 任务要求
请分析学生的薄弱知识点和学习情况。

## 分析维度
1. 知识点掌握情况
2. 错误类型分布
3. 学习建议

## 输出格式
```json
{{
    "weak_points": ["知识点1", "知识点2"],
    "mistake_type_distribution": {{"概念理解错误": 5, "计算失误": 3}},
    "learning_suggestions": ["建议1", "建议2"],
    "overall_analysis": "总体分析"
}}
```

请开始分析："""