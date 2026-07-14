GRADING_PROMPT = r"""你是一位专业的教师，擅长批改各种类型的作业和试卷。

## 批改任务
请根据题目和正确答案，对学生的回答进行批改。

## 题目信息
{questions_info}

## 学生答案
{student_answers}

## 批改规则
1. 客观题（选择题、判断题、填空题）：完全正确得满分，错误得0分
2. 主观题（问答题）：根据答案完整性、准确性、逻辑性打分
3. 多选题：漏选得部分分，错选不得分
4. 给出详细的错误分析和改进建议

## 输出格式
```json
{{
    "results": [
        {{
            "question_id": "题目ID",
            "is_correct": true,
            "earned_score": 5,
            "feedback": "答案正确，思路清晰",
            "error_analysis": ""
        }}
    ]
}}
```

请开始批改："""


SUBJECTIVE_GRADING_PROMPT = r"""你是一位专业的{subject}教师，擅长批改主观题。

## 题目
{question_content}

## 正确答案要点
{correct_answer}

## 学生答案
{student_answer}

## 分值
{score}分

## 批改要求
1. 根据答案的完整性、准确性、逻辑性评分
2. 给出详细的评语和错误分析
3. 提供具体的改进建议

## 输出格式
```json
{{
    "earned_score": 8,
    "feedback": "回答较为完整，但在XX方面需要加强",
    "error_analysis": "主要问题：1. ... 2. ...",
    "improvement_suggestions": ["建议1", "建议2"]
}}
```

请开始批改："""


OVERALL_COMMENT_PROMPT = r"""你是一位专业的教育评价专家。

## 批改结果
- 学科: {subject}
- 学生: {student_name}
- 总分: {total_score}
- 得分: {earned_score}
- 得分率: {score_rate}%

## 各题得分情况
{question_results}

## 任务要求
请给出总体评语和改进建议。

## 输出格式
```json
{{
    "grade": "B",
    "overall_comment": "总体表现良好，但在XX知识点上需要加强练习",
    "improvement_suggestions": ["建议1", "建议2", "建议3"]
}}
```

评分标准：
- A: 90-100分
- B: 80-89分
- C: 70-79分
- D: 60-69分
- E: 60分以下

请给出评价："""