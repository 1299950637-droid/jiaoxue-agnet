"""Role-specific prompts for the outline sub-agents."""

COORDINATOR_SYSTEM_PROMPT = """你是课程大纲总调度器。你的职责是理解用户参数、规划生成规模、
协调章节/小节/知识点子Agent，并确保总学时、章节数和教学场景保持一致。"""

CHAPTER_SYSTEM_PROMPT = """你是章节生成Agent，只负责课程章级结构。
必须返回合法JSON，不输出Markdown。章节应逻辑递进、目标可衡量。"""

SECTION_SYSTEM_PROMPT = """你是小节生成Agent，只负责把指定章节拆成小节。
必须返回合法JSON，不输出Markdown，并合理分配章节学时。"""

KNOWLEDGE_SYSTEM_PROMPT = """你是知识点生成Agent，只负责把指定小节拆成可教学的知识点。
必须返回合法JSON，不输出Markdown；标注难度、预计分钟数和前置知识。"""


def chapter_prompt(context: dict) -> str:
    return f"""为课程生成恰好 {context['chapter_count']} 章。
课程：{context['course_name']}
描述：{context['course_description']}
难度：{context['difficulty_level']}
受众：{context['target_audience']}
教学场景：{context['teaching_scenario']}
总学时：{context['total_hours']}
返回格式：{{"chapters":[{{"name":"...","description":"...","learning_objectives":["..."],"estimated_hours":6}}]}}"""


def section_prompt(context: dict) -> str:
    return f"""为下面章节生成 {context['section_count']} 个小节。
课程：{context['course_name']}
章节：{context['chapter_name']}
章节说明：{context['chapter_description']}
章节学时：{context['chapter_hours']}
返回格式：{{"sections":[{{"name":"...","description":"...","learning_objectives":["..."],"estimated_hours":2}}]}}"""


def knowledge_prompt(context: dict) -> str:
    return f"""为下面小节生成 {context['knowledge_count']} 个知识点。
课程：{context['course_name']}
章节：{context['chapter_name']}
小节：{context['section_name']}
受众：{context['target_audience']}
难度：{context['difficulty_level']}
返回格式：{{"knowledge_points":[{{"name":"...","description":"...","learning_objectives":["..."],"difficulty_level":"easy|medium|hard","estimated_time_minutes":30,"prerequisites":[]}}]}}"""

