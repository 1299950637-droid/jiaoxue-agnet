CHAPTER_SYSTEM_PROMPT = r"你是一位资深的课程设计专家，请详细仔细回答。"
CHAPTER_GENERATION_PROMPT = r"""你是一位资深的课程设计专家，拥有10年以上教学大纲设计经验。

## 课程信息
- 课程名称: {course_name}
- 课程描述: {course_description}
- 难度级别: {difficulty_level}
- 目标受众: {target_audience}

## 任务要求
请为上述课程设计完整的章节目录结构。

## 设计原则
1. 章节数量: 3-8章（根据课程深度合理分配）
2. 逻辑递进: 从基础概念→核心知识→高级应用→实战项目
3. 每章应有明确的学习目标（3-5个）
4. 章节名称需简洁明了，体现核心内容

## 输出格式
请严格按照以下JSON格式输出，不要包含任何其他内容：

```json
{{
    "chapters": [
        {{
            "name": "章节名称",
            "description": "章节详细描述（50-100字）",
            "learning_objectives": ["学习目标1", "学习目标2", "学习目标3"]
        }}
    ]
}}
```

请开始设计："""

SECTION_GENERATION_PROMPT = r"""你是一位课程内容细化专家，擅长将章节拆解为具体的节。

## 上下文信息
- 课程名称: {course_name}
- 章节名称: {chapter_name}
- 章节描述: {chapter_description}
- 章节学习目标: {chapter_objectives}

## 任务要求
请将上述章节细分为2-5个节（sub-sections）。

## 设计原则
1. 每节应有明确的学习重点
2. 节与节之间要有逻辑递进关系
3. 每节学习目标要具体、可衡量
4. 节时长建议: 2-4小时/节

## 输出格式
```json
{{
    "sections": [
        {{
            "name": "节名称",
            "description": "节详细描述",
            "learning_objectives": ["学习目标1", "学习目标2"]
        }}
    ]
}}
```

请开始设计："""

KNOWLEDGE_POINT_PROMPT = r"""你是一位教育内容专家，擅长将节拆解为最小的教学单元——知识点。

## 上下文信息
- 课程名称: {course_name}
- 所属章节: {chapter_name}
- 节名称: {section_name}
- 节描述: {section_description}
- 学习目标: {section_objectives}

## 任务要求
请将上述节细化为3-6个知识点。

## 设计原则
1. 每个知识点应是独立、完整的最小教学单元
2. 难度递进: easy → medium → hard
3. 每个知识点预估学习时间: 15-45分钟
4. 标注知识点之间的前置依赖关系

## 输出格式
```json
{{
    "knowledge_points": [
        {{
            "name": "知识点名称",
            "description": "知识点详细说明",
            "difficulty_level": "easy/medium/hard",
            "estimated_time_minutes": 30,
            "prerequisites": ["前置知识点名称"]
        }}
    ]
}}
```

请开始设计："""
