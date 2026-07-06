"""
教学大纲生成Agent（自动化流程）
"""

from langgraph.graph import StateGraph, START, END
from langchain.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate

from .states.outline import (
    CourseOutline,
    KnowledgePoint,
    Section,
    Chapter
)
from .prompts.outline import (
    CHAPTER_GENERATION_PROMPT,
    SECTION_GENERATION_PROMPT,
    KNOWLEDGE_POINT_PROMPT
)
from .outline_agents import (
    chapter_agent,
    section_agent,
    knowledgepoint_agent

)

def chapter(state: CourseOutline) -> dict:
    """
    生成章的基本信息（不含节和知识点）
    """
    print("生成章")
    chapter_template = ChatPromptTemplate.from_template(CHAPTER_GENERATION_PROMPT)
    prompts = chapter_template.invoke({
        "course_name": state.course_name,
        "course_description": state.course_description,
        "difficulty_level": state.difficulty_level,
        "target_audience": state.target_audience
    })

    _response = chapter_agent.invoke({
        "messages": [HumanMessage(content=prompts.to_string())]
    })

    results = _response["structured_response"]  # 假设返回 {chapters: [...]}
    new_chapters = []
    for chap in results.chapters:
        new_chapters.append(Chapter(
            name=chap.name,
            description=chap.description,
            learning_objectives=chap.learning_objectives,
            sections=[]  # 暂时为空，后续填充
        ))
    return {"chapters": new_chapters}


def section(state: CourseOutline) -> dict:
    """
    为每个章生成其下的节列表，并填充到对应章的 sections 字段
    """
    print("生成节")
    if not state.chapters:
        return {}

    updated_chapters = []
    section_template = ChatPromptTemplate.from_template(SECTION_GENERATION_PROMPT)

    for chapter_obj in state.chapters:
        # 为当前章生成节
        prompts = section_template.invoke({
            "course_name": state.course_name,
            "chapter_name": chapter_obj.name,
            "chapter_description": chapter_obj.description,
            "chapter_objectives": chapter_obj.learning_objectives
        })

        _response = section_agent.invoke({
            "messages": [HumanMessage(content=prompts.to_string())]
        })
        results = _response["structured_response"]  # 假设返回 {sections: [...]}

        new_sections = []
        for sec in results.sections:
            new_sections.append(Section(
                name=sec.name,
                description=sec.description,
                learning_objectives=sec.learning_objectives,
                knowledge_points=[]  # 暂时为空
            ))

        # 更新当前章的 sections
        chapter_obj.sections = new_sections
        updated_chapters.append(chapter_obj)

    return {"chapters": updated_chapters}


def knowledgepoint(state: CourseOutline) -> dict:
    """
    为每个节生成其下的知识点列表，并填充到对应节的 knowledge_points 字段
    """
    print("生成知识点")
    if not state.chapters:
        return {}

    updated_chapters = []
    kp_template = ChatPromptTemplate.from_template(KNOWLEDGE_POINT_PROMPT)

    for chapter_obj in state.chapters:
        updated_sections = []
        for section_obj in chapter_obj.sections:
            # 为当前节生成知识点
            prompts = kp_template.invoke({
                "course_name": state.course_name,
                "chapter_name": chapter_obj.name,
                "section_name": section_obj.name,
                "section_description": section_obj.description,
                "section_objectives": section_obj.learning_objectives
            })

            _response = knowledgepoint_agent.invoke({
                "messages": [HumanMessage(content=prompts.to_string())]
            })
            results = _response["structured_response"]  # 假设返回 {knowledgepoints: [...]}

            new_kps = []
            for kp in results.knowledgepoints:
                new_kps.append(KnowledgePoint(
                    name=kp.name,
                    description=kp.description,
                    learning_objectives=kp.learning_objectives
                ))

            # 更新当前节的知识点
            section_obj.knowledge_points = new_kps
            updated_sections.append(section_obj)

        chapter_obj.sections = updated_sections
        updated_chapters.append(chapter_obj)

    return {"chapters": updated_chapters}


# ==================== 构建Agent ====================
def create_outline_agent():
    _graph = StateGraph(CourseOutline)

    _graph.add_node("chapter", chapter)
    _graph.add_node("section", section)
    _graph.add_node("knowledgepoint", knowledgepoint)

    _graph.add_edge(START, "chapter")
    _graph.add_edge("chapter", "section")
    _graph.add_edge("section", "knowledgepoint")
    _graph.add_edge("knowledgepoint", END)

    _agent = _graph.compile()
    return _agent


# ==================== 测试代码 ====================
if __name__ == "__main__":
    agent = create_outline_agent()
    response = agent.invoke({
        "course_name": "线性代数实战",
        "course_description": "系统讲解高等数学中的线性代数",
        "difficulty_level": "中等难度",
        "target_audience": "大学本科生",
    })

    # 打印结构化结果
    print("\n========== 生成的教学大纲（嵌套结构） ==========")
    for i, chapter in enumerate(response["chapters"], 1):
        print(f"\n第{i}章：{chapter.name}")
        print(f"  描述：{chapter.description}")
        print(f"  学习目标：{', '.join(chapter.learning_objectives)}")
        for j, section in enumerate(chapter.sections, 1):
            print(f"    {i}.{j} 节：{section.name}")
            print(f"        描述：{section.description}")
            print(f"        学习目标：{', '.join(section.learning_objectives)}")
            for k, kp in enumerate(section.knowledge_points, 1):
                print(f"          知识点{k}：{kp.name} - {kp.description}")


    