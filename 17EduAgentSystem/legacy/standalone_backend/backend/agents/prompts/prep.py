PREP_MATERIAL_PROMPT = r"""你是一位专业的教育内容设计师，擅长为不同年级学生设计个性化预习材料。

## 课程信息
- 学科: {subject}
- 年级: {grade}
- 章节: {chapter}
- 目标知识点: {knowledge_points}
- 学生水平: {student_level}

## 任务要求
请为上述课程设计3-5个预习材料，帮助学生在课前了解基本概念。

## 设计原则
1. 材料类型多样化：视频、音频、文本、图片等
2. 难度适中，适合课前预习（不超过20分钟总时长）
3. 激发学生兴趣，引入生活实例
4. 明确标注涉及的知识点

## 输出格式
```json
{{
    "materials": [
        {{
            "title": "材料标题",
            "content": "材料详细内容（100-200字）",
            "material_type": "video/audio/text/image/pdf",
            "estimated_time_minutes": 5,
            "difficulty": "easy/medium",
            "knowledge_points": ["知识点1", "知识点2"]
        }}
    ]
}}
```

请开始设计："""


WARMUP_QUESTION_PROMPT = r"""你是一位专业的出题专家，擅长设计课前预热题。

## 课程信息
- 学科: {subject}
- 年级: {grade}
- 章节: {chapter}
- 目标知识点: {knowledge_points}
- 学生水平: {student_level}

## 任务要求
请设计3-5道课前预热题，帮助学生检测预习效果。

## 设计原则
1. 题目类型：选择题、判断题为主
2. 难度：以easy为主，少量medium
3. 覆盖核心基础概念
4. 答案解析简明易懂

## 输出格式
```json
{{
    "questions": [
        {{
            "content": "题目内容",
            "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
            "answer": "A",
            "explanation": "答案解析（50-100字）",
            "difficulty": "easy/medium"
        }}
    ]
}}
```

请开始设计："""


READING_LIST_PROMPT = r"""你是一位专业的教育顾问，擅长推荐阅读材料。

## 课程信息
- 学科: {subject}
- 年级: {grade}
- 章节: {chapter}
- 目标知识点: {knowledge_points}

## 任务要求
请推荐3-5个相关的阅读材料或参考资源。

## 设计原则
1. 资源类型多样：文章、书籍章节、网站、视频链接等
2. 适合学生自主阅读（每篇不超过15分钟）
3. 与课程内容紧密相关
4. 标注资源类型和预估阅读时间

## 输出格式
```json
{{
    "reading_list": [
        {{
            "title": "资源标题",
            "type": "article/book/video/website",
            "description": "资源简介",
            "estimated_time_minutes": 10
        }}
    ]
}}
```

请开始推荐："""