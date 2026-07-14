"""
学习规划智能体组件
    - 规划器智能体
    - 反思器智能体
"""
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.messages import HumanMessage
from utils.rag_model import get_chat_model, get_chat_model_name

# 加载环境变量
model_name = get_chat_model_name()

# 尝试初始化真实 LLM，如果失败则使用模拟模式
try:
    llm = get_chat_model()
    # 测试连接
    llm.invoke("Hello")
    USE_SIMULATION = False
    print(f"[Planner Agents] 使用真实 LLM: {model_name}")
except Exception as e:
    USE_SIMULATION = True
    print(f"[Planner Agents] LLM 连接失败，使用模拟模式: {e}")

from .prompts.planner import (
    PLANNER_SYSTEM_PROMPT,
    REFLECTOR_SYSTEM_PROMPT
)
from .structured.planner import (
    PlanOutput,
    ReflectorOutput,
    DailyTask,
    Task,
    Phase
)

# 模拟规划器响应（已修复：支持 subject、total_days、weak_points）
def create_simulation_plan(total_days, subject, weak_points=None):
    """生成模拟学习计划 —— 完全根据前端输入动态生成"""
    if weak_points is None:
        weak_points = []

    phases = []
    if total_days > 7:
        phases.append(Phase(name="基础阶段", days=int(total_days*0.4)))
        phases.append(Phase(name="进阶阶段", days=int(total_days*0.4)))
        phases.append(Phase(name="复习阶段", days=total_days - int(total_days*0.8)))
    else:
        phases.append(Phase(name="学习阶段", days=total_days))
    
    daily_tasks = []
    for day in range(1, total_days + 1):
        tasks = []
        if day == 1:
            tasks.append(Task(desc=f"学习{subject}基础概念", minutes=30, nodes=["ch1.1"], type="new"))
            tasks.append(Task(desc=f"完成{subject}入门练习", minutes=20, nodes=["ch1.1"], type="new"))
            # 加入薄弱知识点
            if weak_points:
                tasks.append(Task(desc=f"薄弱点专项：{weak_points[0]}", minutes=25, nodes=["weak"], type="review"))
        elif day % 3 == 0:
            tasks.append(Task(desc=f"复习第{day-2}到{day-1}天{subject}内容", minutes=20, nodes=[f"ch{day-2}", f"ch{day-1}"], type="review"))
            tasks.append(Task(desc=f"学习{subject}第{day}章", minutes=35, nodes=[f"ch{day}.1"], type="new"))
        else:
            tasks.append(Task(desc=f"学习{subject}第{day}章核心内容", minutes=35, nodes=[f"ch{day}.1"], type="new"))
            tasks.append(Task(desc=f"完成{subject}第{day}章习题", minutes=20, nodes=[f"ch{day}.1"], type="exam"))
        
        daily_tasks.append(DailyTask(day=day, goal=f"第{day}天：完成{subject}学习任务", tasks=tasks))
    
    return PlanOutput(phases=phases, daily_tasks=daily_tasks)

def create_planner_agent():
    """
    定义规划器智能体
    用于生成学习计划
    """
    if USE_SIMULATION:
        # 模拟智能体（已修复：支持解析前端传入的 天数、科目、薄弱点）
        class SimulationPlannerAgent:
            def invoke(self, input_data):
                messages = input_data.get("messages", [])
                content = messages[0].content if messages else ""
                
                import re
                # 匹配天数
                total_days_match = re.search(r"total_days.*?(\d+)", content)
                # 匹配科目
                subject_match = re.search(r"subject.*?([^\n]+)", content)
                # 匹配薄弱点
                weak_match = re.search(r"weak_points.*?\[([^\]]+)\]", content)

                total_days = int(total_days_match.group(1)) if total_days_match else 7
                subject = subject_match.group(1).strip() if subject_match else "未知学科"
                weak_points = []
                
                if weak_match:
                    weak_str = weak_match.group(1).replace('"', '').replace("'", "")
                    weak_points = [w.strip() for w in weak_str.split(",") if w.strip()]

                result = create_simulation_plan(total_days, subject, weak_points)
                return {"structured_response": result}
        
        return SimulationPlannerAgent()
    
    _agent = create_agent(
        model=llm,
        system_prompt=PLANNER_SYSTEM_PROMPT,
        response_format=ToolStrategy(PlanOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent

# 规划器智能体实例
planner_agent = create_planner_agent()

#-------------------------------------------------------

# 模拟反思器响应
def create_simulation_reflection(history, current_day):
    """生成模拟反思结果"""
    if len(history) < 2:
        return ReflectorOutput(deviation_type="none", action="none", params={})
    
    avg_accuracy = sum(h.get("accuracy", 0.9) for h in history) / len(history)
    
    if avg_accuracy < 0.7:
        return ReflectorOutput(
            deviation_type="poor_accuracy",
            action="insert_review",
            params={"days": "3"}
        )
    elif avg_accuracy > 0.95:
        return ReflectorOutput(
            deviation_type="underload",
            action="increase_tasks",
            params={"ratio": "1.2"}
        )
    
    return ReflectorOutput(deviation_type="none", action="none", params={})

def create_reflector_agent():
    """
    定义反思器智能体
    用于分析学习偏差并建议调整
    """
    if USE_SIMULATION:
        # 模拟智能体
        class SimulationReflectorAgent:
            def invoke(self, input_data):
                messages = input_data.get("messages", [])
                content = messages[0].content if messages else ""
                
                import re
                history_match = re.search(r"history.*?(\[.*?\])", content, re.DOTALL)
                history = []
                if history_match:
                    try:
                        import json
                        history = json.loads(history_match.group(1))
                    except:
                        pass
                
                result = create_simulation_reflection(history, 0)
                return {"structured_response": result}
        
        return SimulationReflectorAgent()
    
    _agent = create_agent(
        model=llm,
        system_prompt=REFLECTOR_SYSTEM_PROMPT,
        response_format=ToolStrategy(ReflectorOutput),
        tools=[],
        middleware=[],
        state_schema=None,
        checkpointer=None,
        context_schema=None,
        store=None,
    )
    return _agent

# 反思器智能体实例
reflector_agent = create_reflector_agent()
