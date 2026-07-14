"""创建学习规划所需的两个大模型适配器。

本文件只负责“怎样调用模型并得到合格的结构化结果”：

* planner_agent：根据学科、天数和薄弱点生成 PlanOutput；
* reflector_agent：根据历史表现生成 ReflectorOutput。

真实模式使用 ChatTongyi 普通消息调用，再经 ``json.loads`` 和 Pydantic 校验。
没有使用 ToolStrategy，是因为当前通义接口仅接受 tool_choice=auto/none。
fake 模式则使用确定性的 Python 规则，方便本地测试且不会产生模型费用。
"""
import json
import re

from langchain.messages import HumanMessage, SystemMessage
from ...core.llm import get_chat_model, get_chat_model_name

# 读取当前模型名称，仅用于日志记录；真正的模型实例由 LLMGateway 创建。
model_name = get_chat_model_name()

# Build the client without making a paid network request during application
# import. Real connectivity is checked on the first actual Agent invocation.
try:
    # 多日计划的嵌套 JSON 明显超过全局默认的 512 tokens。
    # 单独为规划模块申请足够的输出预算，避免 7/14 天计划被截断。
    llm = get_chat_model(max_tokens=4096)
    USE_SIMULATION = bool(getattr(llm, "is_simulated", False))
    from ...core.logging import get_logger
    get_logger(__name__).bind(
        model=model_name, is_simulated=USE_SIMULATION
    ).info("planner_llm_ready")
except Exception as e:
    USE_SIMULATION = True
    from ...core.logging import get_logger
    get_logger(__name__).bind(error=str(e)).warning("planner_simulation_enabled")

from .prompts import (
    PLANNER_SYSTEM_PROMPT,
    REFLECTOR_SYSTEM_PROMPT
)
from .schemas import (
    PlanOutput,
    ReflectorOutput,
    DailyTask,
    Task,
    Phase
)


def _extract_json(text: str) -> dict:
    """从模型回复文本中提取第一个完整 JSON 对象。

    模型偶尔会包裹 ```json 代码围栏或添加少量说明，因此先清理围栏，再截取
    第一个 ``{`` 到最后一个 ``}``。这里只负责语法解析，业务字段由 Pydantic 校验。
    """
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("模型没有返回 JSON 对象")
    return json.loads(cleaned[start:end + 1], strict=False)

# 模拟规划器响应（已修复：支持 subject、total_days、weak_points）
def create_simulation_plan(total_days, subject, weak_points=None): #不调模型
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
                if "total_days" in input_data:
                    result = create_simulation_plan(
                        int(input_data["total_days"]),
                        str(input_data.get("subject") or "未知学科"),
                        input_data.get("weak_points") or [],
                    )
                    return {"structured_response": result}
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
    
    class TongyiPlannerAgent:
        """使用普通 ChatTongyi 调用，并由 Pydantic 校验结构化结果。"""

        def invoke(self, input_data):
            # graph.planner 以字典传入业务参数；在此统一补默认值并构造用户提示词。
            total_days = int(input_data["total_days"])
            subject = str(input_data.get("subject") or "未知学科")
            weak_points = input_data.get("weak_points") or []
            knowledge_graph = input_data.get("knowledge_graph") or {}
            user_prompt = f"""请根据以下信息生成学习计划：
- 学科：{subject}
- 总学习天数：{total_days}
- 薄弱知识点：{json.dumps(weak_points, ensure_ascii=False)}
- 知识图谱：{json.dumps(knowledge_graph, ensure_ascii=False)}

只输出合法 JSON，不要输出 Markdown 代码围栏或额外说明。JSON 必须包含：
- phases：数组，每项包含 name、days
- daily_tasks：数组，必须恰好包含 {total_days} 天；每项包含 day、goal、tasks
- tasks 中每项包含 desc、minutes、nodes、type，type 只能是 new、review 或 exam
"""
            # 这里才真正发起通义千问网络请求。
            response = llm.invoke([
                SystemMessage(content=PLANNER_SYSTEM_PROMPT),
                HumanMessage(content=user_prompt),
            ])
            # 两步校验：先确认是合法 JSON，再确认字段满足 PlanOutput。
            result = PlanOutput.model_validate(_extract_json(str(response.content)))
            return {"structured_response": result}

    return TongyiPlannerAgent()

# 规划器智能体实例
planner_agent = create_planner_agent()

#-------------------------------------------------------

# 模拟反思器响应
def create_simulation_reflection(history, current_day):
    """生成模拟反思结果"""
    if len(history) < 2:
        return ReflectorOutput(
            deviation_type="none",
            action="none",
            params={},
            summary="目前只有一天学习数据，继续积累后再判断趋势。",
            evidence=[f"已记录 {len(history)} 天学习表现"],
        )
    
    avg_accuracy = sum(h.get("accuracy", 0.9) for h in history) / len(history)
    
    if avg_accuracy < 0.7:
        return ReflectorOutput(
            deviation_type="poor_accuracy",
            action="insert_review",
            params={"days": "3"},
            summary="近期正确率偏低，需要先巩固薄弱知识点再继续推进。",
            evidence=[f"最近 {len(history)} 天平均正确率为 {avg_accuracy:.0%}"],
        )
    elif avg_accuracy > 0.95:
        return ReflectorOutput(
            deviation_type="underload",
            action="increase_tasks",
            params={"ratio": "1.2"},
            summary="近期任务完成质量很高，可以适度增加综合挑战。",
            evidence=[f"最近 {len(history)} 天平均正确率为 {avg_accuracy:.0%}"],
        )
    
    return ReflectorOutput(
        deviation_type="none",
        action="none",
        params={},
        summary="当前学习节奏和掌握情况稳定，建议继续执行原计划。",
        evidence=[f"最近 {len(history)} 天平均正确率为 {avg_accuracy:.0%}"],
    )

def create_reflector_agent():
    """
    定义反思器智能体
    用于分析学习偏差并建议调整
    """
    if USE_SIMULATION:
        # 模拟智能体
        class SimulationReflectorAgent:
            def invoke(self, input_data):
                # 新调用约定会直接传入结构化历史，优先使用，避免从文本反向解析。
                if "history" in input_data:
                    result = create_simulation_reflection(
                        input_data.get("history") or [],
                        int(input_data.get("current_day") or 0),
                    )
                    return {"structured_response": result}

                # 保留文本解析仅用于兼容旧调用方。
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

    class TongyiReflectorAgent:
        """使用普通 ChatTongyi 调用生成反思结果。"""

        def invoke(self, input_data):
            # 历史记录来自 StudentModel.performance_history。
            history = input_data.get("history") or []
            current_day = int(input_data.get("current_day") or 0)
            user_prompt = f"""请分析学习表现：
- 当前学习日：{current_day}
- 历史表现：{json.dumps(history, ensure_ascii=False)}

只输出合法 JSON，不要输出 Markdown 代码围栏或额外说明。JSON 必须包含：
- deviation_type：none、poor_accuracy、time_overrun 或 underload
- action：none、insert_review、reduce_tasks 或 increase_tasks
- params：字符串键值组成的对象
- summary：用一两句话向学生解释本次学习表现和判断
- evidence：字符串数组，列出平均正确率、用时等判断依据
"""
            # 反思器仍使用同一个真实通义模型，但提示词和输出 Schema 不同。
            response = llm.invoke([
                SystemMessage(content=REFLECTOR_SYSTEM_PROMPT),
                HumanMessage(content=user_prompt),
            ])
            result = ReflectorOutput.model_validate(
                _extract_json(str(response.content))
            )
            return {"structured_response": result}

    return TongyiReflectorAgent()

# 反思器智能体实例
reflector_agent = create_reflector_agent()
