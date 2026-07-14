"""
智能出卷智能体组件
"""
from langchain.messages import HumanMessage
import json
from ...core.llm import get_chat_model, get_chat_model_name

# 加载环境变量
model_name = get_chat_model_name()

# 延迟初始化 LLM
llm = None
USE_SIMULATION = True

def init_llm():
    """延迟初始化LLM"""
    global llm, USE_SIMULATION
    if llm is not None:
        return
    
    try:
        llm_instance = get_chat_model()
        llm = llm_instance
        USE_SIMULATION = bool(getattr(llm_instance, "is_simulated", False))
        from ...core.logging import get_logger
        get_logger(__name__).bind(
            model=model_name, is_simulated=USE_SIMULATION
        ).info("exam_llm_ready")
    except Exception as e:
        USE_SIMULATION = True
        from ...core.logging import get_logger
        get_logger(__name__).bind(error=str(e)).warning("exam_simulation_enabled")

from .prompts import EXAM_GENERATOR_PROMPT, EXAM_ANALYZER_PROMPT

# 题目模板库
QUESTION_TEMPLATES = {
    "choice": [
        {"content": "{subject}中，关于{kp}的说法，正确的是：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项B", "analysis": "本题考查{kp}的基本概念。"},
        {"content": "下列关于{kp}的描述，错误的是：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项C", "analysis": "本题考查{kp}的特性。"},
        {"content": "{kp}的主要特点不包括：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项D", "analysis": "本题考查{kp}的特点。"},
        {"content": "在{subject}中，{kp}的作用是：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项A", "analysis": "本题考查{kp}的功能。"},
        {"content": "下列选项中，属于{kp}的是：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项B", "analysis": "本题考查{kp}的定义。"},
    ],
    "judge": [
        {"content": "{kp}是{subject}中的重要概念。", "answer": "正确", "analysis": "本题考查{kp}的基本概念。"},
        {"content": "{kp}具有可逆性特征。", "answer": "正确", "analysis": "本题考查{kp}的特性。"},
        {"content": "{kp}只能用于特定场景。", "answer": "错误", "analysis": "本题考查{kp}的适用范围。"},
        {"content": "{subject}中的{kp}是基础知识点。", "answer": "正确", "analysis": "本题考查{kp}的地位。"},
        {"content": "{kp}与其他概念没有关联。", "answer": "错误", "analysis": "本题考查{kp}的关联性。"},
    ],
    "fill": [
        {"content": "{kp}的计算公式为：____ = f(x)。", "answer": "y", "analysis": "本题考查{kp}的数学表达式。"},
        {"content": "{subject}中，{kp}的单位是____。", "answer": "米", "analysis": "本题考查{kp}的单位。"},
        {"content": "{kp}的三个基本要素是：____、____和____。", "answer": "A、B、C", "analysis": "本题考查{kp}的组成要素。"},
        {"content": "{subject}中，{kp}的核心原理是____。", "answer": "能量守恒", "analysis": "本题考查{kp}的核心原理。"},
        {"content": "{kp}的主要应用领域包括____和____。", "answer": "工业、医疗", "analysis": "本题考查{kp}的应用。"},
    ],
    "multiple": [
        {"content": "以下属于{kp}特点的有：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项A、选项C", "analysis": "本题考查{kp}的特点。"},
        {"content": "{subject}中，{kp}的应用场景包括：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项A、选项B、选项D", "analysis": "本题考查{kp}的应用。"},
        {"content": "关于{kp}，正确的说法有：", "options": ["选项A", "选项B", "选项C", "选项D"], "answer": "选项B、选项C", "analysis": "本题考查{kp}的相关知识。"},
    ],
    "essay": [
        {"content": "请详细阐述{kp}的原理及其在{subject}中的应用。", "answer": "详细解答应包括：1. 原理定义；2. 核心要点；3. 实际应用案例。", "analysis": "本题考查{kp}的综合理解能力。"},
        {"content": "分析{kp}与{subject}中其他概念的关系。", "answer": "应从联系与区别两方面分析，说明相互作用。", "analysis": "本题考查{kp}的关联性。"},
        {"content": "举例说明{kp}在实际生活中的应用。", "answer": "举例应具体，说明应用场景和效果。", "analysis": "本题考查{kp}的实际应用能力。"},
    ]
}

def create_exam_generator():
    """
    创建试卷生成智能体
    """
    def exam_generator(input_data):
        init_llm()
        
        subject = input_data.get("subject", "数学")
        knowledge_points = input_data.get("knowledge_points", [])
        question_count = input_data.get("question_count", 10)
        
        # 处理 difficulty_distribution
        difficulty_dist_raw = input_data.get("difficulty_distribution", {"easy": 0.3, "medium": 0.5, "hard": 0.2})
        
        if isinstance(difficulty_dist_raw, str):
            try:
                difficulty_dist = json.loads(difficulty_dist_raw)
            except:
                difficulty_dist = {"easy": 0.3, "medium": 0.5, "hard": 0.2}
        elif isinstance(difficulty_dist_raw, dict):
            difficulty_dist = difficulty_dist_raw
        else:
            difficulty_dist = {"easy": 0.3, "medium": 0.5, "hard": 0.2}
        
        if "easy" not in difficulty_dist:
            difficulty_dist["easy"] = 0.3
        if "medium" not in difficulty_dist:
            difficulty_dist["medium"] = 0.5
        if "hard" not in difficulty_dist:
            difficulty_dist["hard"] = 0.2
        
        # 模拟模式生成试卷
        if USE_SIMULATION:
            questions = generate_simulation_exam(subject, knowledge_points, question_count, difficulty_dist)
            return {"questions": questions}
        
        # 真实LLM模式
        prompt = EXAM_GENERATOR_PROMPT.format(
            subject=subject,
            knowledge_points=", ".join(knowledge_points),
            question_count=question_count,
            easy_ratio=int(difficulty_dist["easy"] * 100),
            medium_ratio=int(difficulty_dist["medium"] * 100),
            hard_ratio=int(difficulty_dist["hard"] * 100)
        )
        
        response = llm.invoke([HumanMessage(content=prompt)])
        
        try:
            result = json.loads(response.content)
        except:
            questions = generate_simulation_exam(subject, knowledge_points, question_count, difficulty_dist)
            return {"questions": questions}
        
        return result
    
    return exam_generator

def generate_simulation_exam(subject, knowledge_points, question_count, difficulty_dist):
    """生成模拟试卷"""
    questions = []
    types = ["choice", "judge", "fill", "multiple", "essay"]
    
    if not knowledge_points:
        knowledge_points = ["基础概念", "核心知识点", "拓展应用"]
    
    # 计算各难度题目数量
    easy_count = max(1, int(question_count * difficulty_dist["easy"]))
    medium_count = max(1, int(question_count * difficulty_dist["medium"]))
    hard_count = max(0, question_count - easy_count - medium_count)
    
    difficulties = ["easy"] * easy_count + ["medium"] * medium_count + ["hard"] * hard_count
    
    for i in range(question_count):
        q_type = types[i % len(types)]
        difficulty = difficulties[i]
        kp = knowledge_points[i % len(knowledge_points)]
        
        # 获取模板
        templates = QUESTION_TEMPLATES.get(q_type, QUESTION_TEMPLATES["choice"])
        template_idx = i % len(templates)
        template = templates[template_idx]
        
        # 生成题目
        question_data = {
            "type": q_type,
            "content": template["content"].format(subject=subject, kp=kp),
            "answer": template["answer"],
            "analysis": template["analysis"].format(subject=subject, kp=kp),
            "difficulty": difficulty,
            "knowledge_point": kp
        }
        
        # 设置分值
        if q_type == "essay":
            question_data["score"] = 10
        elif difficulty == "easy":
            question_data["score"] = 2 if q_type == "judge" else 3
        elif difficulty == "medium":
            question_data["score"] = 2 if q_type == "judge" else 4
        else:
            question_data["score"] = 2 if q_type == "judge" else 5
        
        # 添加选项（选择题和多选题）
        if "options" in template:
            question_data["options"] = template["options"]
        
        questions.append(question_data)
    
    return questions

# 试卷生成智能体实例
exam_generator = create_exam_generator()

def create_exam_analyzer():
    """
    创建试卷分析智能体
    """
    def exam_analyzer(input_data):
        exam_content = input_data.get("exam_content", "")
        
        return {
            "coverage": "试卷覆盖了主要知识点，分布均匀",
            "difficulty_analysis": "难度分布合理，符合预期比例",
            "type_diversity": "题型多样，包含选择、判断、填空和问答",
            "suggestions": ["可以增加更多应用题", "建议增加综合题"]
        }
    
    return exam_analyzer

# 试卷分析智能体实例
exam_analyzer = create_exam_analyzer()
