"""学习规划 LangGraph 工作流和对外业务函数。

文件分为三层：

1. 节点函数：planner / executor / reflector / replanner；
2. 图定义：连接节点，并由 should_continue 决定下一步；
3. 业务入口：创建、查询、执行计划，供 api/planner.py 调用。

共享状态是 state.AgentState。MemorySaver 根据 thread_id 保存每个计划的状态快照，
因此后续 HTTP 请求只要携带相同 thread_id，就能继续操作原来的学习计划。
"""
from datetime import date, timedelta
from typing import Literal, Optional, Dict, Any, List
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate

from .state import AgentState, DailyPlan, Task
from .prompts import PLANNER_SYSTEM_PROMPT, REFLECTOR_SYSTEM_PROMPT
from .nodes import planner_agent, reflector_agent

def planner(state: AgentState) -> dict:
    """
    规划器：生成完整学习计划
    1. 从 state 读取用户要求
    2. 调用 nodes.py 中的 planner_agent
    3. 得到通义千问生成的 PlanOutput
    4. 转换成系统内部的 DailyPlan 和 Task
    5. 写回 state 并返回给 LangGraph
    """
    print("[规划器] 开始生成学习计划...")
    state.runtime_info.start_time = date.today().isoformat()
    
    # 从共享状态读取 API 创建计划时写入的原始需求。
    total_days = state.student_model.initial_requirements.get("total_days", 12)
    state.plan_library.original_total_days = total_days
    
    # 构造 LangChain 消息；真实业务参数也会作为独立字段传给 nodes.py 的适配器。
    planner_template = ChatPromptTemplate.from_template(PLANNER_SYSTEM_PROMPT)#提示词 创建提示词模板
    prompts = planner_template.invoke({
        "knowledge_graph": state.student_model.knowledge_graph,
        "total_days": total_days,
        "subject": state.student_model.initial_requirements.get("subject", "")
    })
    
    _response = planner_agent.invoke({
        "messages": [HumanMessage(content=prompts.to_string())],
        "total_days": total_days,
        "subject": state.student_model.initial_requirements.get("subject", ""),
        "weak_points": state.student_model.weak_points,
        "knowledge_graph": state.student_model.knowledge_graph,
    })
    
    # structured_response 已经由 PlanOutput 完成 Pydantic 校验。
    results = _response["structured_response"]
    
    daily_plans = []
    # 将“模型交卷格式”(schemas.py) 转成“内部运行格式”(state.py)。
    if results.daily_tasks:
        for daily_task in results.daily_tasks:
            tasks = []
            for task in daily_task.tasks:
                tasks.append(Task(
                    task_id=f"d{daily_task.day}_t{len(tasks)+1}",
                    description=task.desc,
                    estimated_minutes=task.minutes,
                    knowledge_nodes=task.nodes,
                    task_type=task.type,
                    required_accuracy=0.8
                ))
            daily_plans.append(DailyPlan(
                day_index=daily_task.day,
                tasks=tasks,
                daily_goal=daily_task.goal,
                status="pending",
                date=(date.today() + timedelta(days=daily_task.day-1)).isoformat()
            ))
    else:
        # 默认生成计划（简化版）
        for i in range(total_days):
            tasks = []
            if i == 0:
                tasks.append(Task(
                    task_id=f"d{i+1}_t1",
                    description="学习第一章基础概念",
                    estimated_minutes=30,
                    knowledge_nodes=["ch1.1"],
                    task_type="new",
                    required_accuracy=0.8
                ))
                tasks.append(Task(
                    task_id=f"d{i+1}_t2",
                    description="完成第一章课后习题",
                    estimated_minutes=20,
                    knowledge_nodes=["ch1.1"],
                    task_type="new",
                    required_accuracy=0.8
                ))
            elif i % 3 == 0:
                tasks.append(Task(
                    task_id=f"d{i+1}_review",
                    description=f"复习第{i-2}到{i}天内容",
                    estimated_minutes=20,
                    knowledge_nodes=[f"ch{i-2}", f"ch{i-1}", f"ch{i}"],
                    task_type="review",
                    required_accuracy=0.9
                ))
            else:
                tasks.append(Task(
                    task_id=f"d{i+1}_t1",
                    description=f"学习第{i+1}章核心内容",
                    estimated_minutes=35,
                    knowledge_nodes=[f"ch{i+1}.1"],
                    task_type="new",
                    required_accuracy=0.8
                ))
            
            daily_plans.append(DailyPlan(
                day_index=i+1,
                tasks=tasks,
                daily_goal=f"第{i+1}天：完成第{i+1}章学习",
                status="pending",
                date=(date.today() + timedelta(days=i)).isoformat()
            ))
    
    state.plan_library.full_plan = daily_plans
    # phases 原本只存在于模型结果中；保存后前端才能展示规划器的阶段设计。
    state.plan_library.phases = [phase.model_dump() for phase in results.phases]
    state.plan_library.current_day_index = 0
    state.runtime_info.status = "executing"
    print(f"[规划器] 学习计划生成完成，共{total_days}天")
    
    return {"plan_library": state.plan_library, "runtime_info": state.runtime_info}

def executor(state: AgentState) -> dict:
    """
    执行器：推送当日任务并收集反馈
    """
    current_idx = state.plan_library.current_day_index
    
    if current_idx >= len(state.plan_library.full_plan):
        state.runtime_info.status = "completed"
        state.runtime_info.end_time = date.today().isoformat()
        print("[执行器] 所有学习任务已完成！")
        return {"runtime_info": state.runtime_info}
    
    today_plan = state.plan_library.full_plan[current_idx]
    print(f"[执行器] 推送第{today_plan.day_index}天任务")
    print(f"  当日目标：{today_plan.daily_goal}")
    print(f"  任务列表：{[t.description for t in today_plan.tasks]}")
    
    # 节点先完成状态推进；execute_daily_tasks 随后会用前端提交的真实数据
    # 覆盖这里的默认正确率和实际用时。
    completed_ids = [t.task_id for t in today_plan.tasks]
    
    # 更新任务状态
    for task in today_plan.tasks:
        task.completed = True
        task.actual_minutes = task.estimated_minutes
        task.accuracy = 0.9  # 默认正确率90%
    
    today_plan.status = "completed"
    
    # 记录历史表现
    state.student_model.performance_history.append({
        "date": date.today().isoformat(),
        "day_index": today_plan.day_index,
        "tasks_completed": len(completed_ids),
        "total_tasks": len(today_plan.tasks),
        "accuracy": 0.9,
        "actual_time_spent": sum(t.estimated_minutes for t in today_plan.tasks) / 60
    })
    
    # 推进到下一日
    state.plan_library.current_day_index += 1
    if state.plan_library.current_day_index >= len(state.plan_library.full_plan):
        state.runtime_info.status = "completed"
        state.runtime_info.end_time = date.today().isoformat()
    
    # 设置今日完成标记（用于路由判断）
    state.execution_feedback.today_tasks_completed = completed_ids
    state.execution_feedback.today_accuracy = 0.9
    
    print(f"[执行器] 第{today_plan.day_index}天任务完成")
    return {
        "plan_library": state.plan_library,
        "student_model": state.student_model,
        "execution_feedback": state.execution_feedback,
        "runtime_info": state.runtime_info,
    }

def reflector(state: AgentState) -> dict:
    """
    反思器：检测偏差并决定是否重规划
    """
    print("[反思器] 分析最近学习反馈...")
    history = state.student_model.performance_history
    
    if len(history) < 2:
        print("[反思器] 历史数据不足（需要至少2天），跳过偏差检测")
        state.execution_feedback.today_tasks_completed = []
        state.execution_feedback.deviation_detected = False
        state.execution_feedback.deviation_type = "none"
        state.execution_feedback.replan_triggered = False
        state.reflector_state.suggested_action = "collect_more_data"
        state.reflector_state.last_summary = "目前只有一天学习数据，再完成一天后我会分析学习趋势并动态调整计划。"
        state.reflector_state.evidence = ["已记录 1 天学习表现", "趋势判断至少需要 2 天数据"]
        state.reflector_state.last_reflected_day = len(history)
        state.reflector_state.last_plan_changes = []
        return {
            "execution_feedback": state.execution_feedback,
            "reflector_state": state.reflector_state,
        }
    
    # 至少累计两天记录后，才调用反思模型分析趋势，避免单日数据误判。
    reflector_template = ChatPromptTemplate.from_template(REFLECTOR_SYSTEM_PROMPT)
    prompts = reflector_template.invoke({
        "history": history,
        "current_day": state.plan_library.current_day_index
    })
    
    _response = reflector_agent.invoke({
        "messages": [HumanMessage(content=prompts.to_string())],
        "history": history,
        "current_day": state.plan_library.current_day_index,
    })
    
    results = _response["structured_response"]
    state.reflector_state.last_summary = results.summary
    state.reflector_state.evidence = results.evidence
    state.reflector_state.last_reflected_day = len(history)
    state.reflector_state.suggested_adjustments = results.params
    state.reflector_state.last_plan_changes = []
    
    # 根据智能体建议更新状态
    if results.deviation_type != "none":
        state.execution_feedback.deviation_detected = True
        state.execution_feedback.deviation_type = results.deviation_type
        state.reflector_state.suggested_action = results.action
        state.execution_feedback.replan_triggered = True
        print(f"[反思器] 检测到{results.deviation_type}，触发重规划")
    else:
        state.execution_feedback.deviation_detected = False
        state.execution_feedback.deviation_type = "none"
        state.reflector_state.suggested_action = "none"
        state.execution_feedback.replan_triggered = False
        print("[反思器] 无显著偏差，继续执行原计划")
    
    # 清空今日反馈标记
    state.execution_feedback.today_tasks_completed = []
    
    return {
        "execution_feedback": state.execution_feedback,
        "reflector_state": state.reflector_state
    }

def replanner(state: AgentState) -> dict:
    """
    重规划节点：根据反馈调整剩余计划
    """
    print("[重规划器] 开始调整剩余学习计划...")
    current_idx = state.plan_library.current_day_index
    remaining_plans = state.plan_library.full_plan[current_idx:]
    
    deviation_type = state.execution_feedback.deviation_type
    changes: List[str] = []
    
    if deviation_type == "poor_accuracy":
        # 为后续3天每天增加一个复习任务
        for plan in remaining_plans[:3]:
            if not any(t.task_type == "review" for t in plan.tasks):
                plan.tasks.insert(0, Task(
                    task_id=f"replan_review_{plan.day_index}",
                    description="追加复习薄弱知识点",
                    estimated_minutes=15,
                    knowledge_nodes=state.student_model.weak_points,
                    task_type="review",
                    required_accuracy=0.85
                ))
                changes.append(f"第 {plan.day_index} 天增加 15 分钟薄弱知识点复习")
        print("[重规划器] 已为后续3天增加复习任务")
    
    elif deviation_type == "time_overrun":
        # 减少后续每天的新任务数量
        for plan in remaining_plans:
            new_tasks = [t for t in plan.tasks if t.task_type == "new"]
            if len(new_tasks) > 1:
                removed_count = len(new_tasks) - 1
                plan.tasks = [t for t in plan.tasks if t.task_type != "new" or t == new_tasks[0]]
                changes.append(f"第 {plan.day_index} 天减少 {removed_count} 项新学任务，降低用时压力")
        print("[重规划器] 已减少后续每天的新任务数量")

    elif deviation_type == "underload":
        # 掌握度持续较高时，为接下来两天增加综合挑战，而不是机械增加普通任务。
        for plan in remaining_plans[:2]:
            task_id = f"replan_challenge_{plan.day_index}"
            if not any(t.task_id == task_id for t in plan.tasks):
                plan.tasks.append(Task(
                    task_id=task_id,
                    description="完成一道跨知识点综合挑战并总结解题策略",
                    estimated_minutes=20,
                    knowledge_nodes=state.student_model.weak_points or ["综合应用"],
                    task_type="exam",
                    required_accuracy=0.85,
                ))
                changes.append(f"第 {plan.day_index} 天增加 20 分钟综合挑战任务")

    if changes:
        state.plan_library.plan_version += 1
    state.reflector_state.last_plan_changes = changes
    state.execution_feedback.replan_triggered = False
    print(f"[重规划器] 计划调整完成，当前版本：v{state.plan_library.plan_version}")
    
    return {
        "plan_library": state.plan_library,
        "execution_feedback": state.execution_feedback,
        "reflector_state": state.reflector_state,
    }

def should_continue(state: AgentState) -> Literal["executor", "reflector", "replanner", "__end__"]:
    """根据共享状态选择下一节点，相当于工作流中的交通指挥器。"""
    if state.runtime_info.status == "completed":
        return "__end__"
    if state.execution_feedback.replan_triggered:
        return "replanner"
    if state.execution_feedback.today_tasks_completed:
        return "reflector"
    return "executor"

# ==================== 构建Agent ====================
def create_learning_agent():
    """注册节点和边，编译成可执行、可保存状态的 LangGraph。"""
    _graph = StateGraph(AgentState)
    
    _graph.add_node("planner", planner)
    _graph.add_node("executor", executor)
    _graph.add_node("reflector", reflector)
    _graph.add_node("replanner", replanner)
    
    # 固定边：创建会话后一定先规划；重规划完成后回到执行器。
    _graph.add_edge(START, "planner")
    _graph.add_edge("planner", "executor")
    # 条件边：运行时调用 should_continue 动态决定下一站。
    _graph.add_conditional_edges("executor", should_continue)
    _graph.add_conditional_edges("reflector", should_continue)
    _graph.add_edge("replanner", "executor")
    
    # Creating a plan must not execute every daily task immediately. The graph
    # pauses after planning and after each reflection/replan cycle.
    _agent = _graph.compile(
        checkpointer=MemorySaver(),
        interrupt_after=["planner", "reflector", "replanner"],
    )
    return _agent

# ==================== 业务接口 ====================

# 全局智能体实例
_learning_agent = create_learning_agent()

def create_learning_plan(
    total_days: int,
    subject: str,
    knowledge_graph: Optional[Dict[str, str]] = None,
    weak_points: Optional[List[str]] = None,
    thread_id: Optional[str] = None
) -> Dict[str, Any]:
    """创建新会话、运行 planner 节点，并返回计划概要。"""
    import uuid
    # thread_id 是计划会话的唯一编号，也是 MemorySaver 查找状态的键。
    if not thread_id:
        thread_id = str(uuid.uuid4())
    
    from .state import StudentModel, AgentState
    
    # 只需显式填写学生输入，其余子状态由 default_factory 自动初始化。
    initial_state = AgentState(
        student_model=StudentModel(
            initial_requirements={"total_days": total_days, "subject": subject},
            knowledge_graph=knowledge_graph or {},
            weak_points=weak_points or []
        )
    )
    
    # LangGraph 约定把会话编号放在 configurable.thread_id 中。
    config = {"configurable": {"thread_id": thread_id}}
    final_state = _learning_agent.invoke(initial_state, config=config)
    
    return {
        "thread_id": thread_id,
        "total_days": total_days,
        "subject": subject,
        "plan_version": final_state["plan_library"].plan_version,
        "status": final_state["runtime_info"].status,
        "current_day": final_state["plan_library"].current_day_index + 1,
        "message": "学习计划创建成功"
    }

def get_plan_status(thread_id: str) -> Dict[str, Any]:
    """从检查点读取会话，返回进度、版本和平均正确率。"""
    config = {"configurable": {"thread_id": thread_id}}
    try:
        state = _learning_agent.get_state(config)
        if not state.values or "plan_library" not in state.values:
            return {"error": "学习计划不存在", "thread_id": thread_id}

        current_state = AgentState.model_validate(state.values)
        plan_lib = current_state.plan_library
        student = state.values["student_model"]
        runtime = state.values["runtime_info"]
        
        return {
            "thread_id": thread_id,
            "status": runtime.status,
            "current_day": plan_lib.current_day_index,
            "total_days": len(plan_lib.full_plan),
            "plan_version": plan_lib.plan_version,
            "days_completed": len(student.performance_history),
            "avg_accuracy": sum(h["accuracy"] for h in student.performance_history) / len(student.performance_history) 
                           if student.performance_history else 0.0
        }
    except Exception as e:
        return {"error": str(e), "thread_id": thread_id}

def execute_daily_tasks(
    thread_id: str,
    accuracy: float = 0.9,
    actual_time_ratio: float = 1.0
) -> Dict[str, Any]:
    """只执行一天任务，写入真实反馈，并运行至多一次反思。"""
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        state = _learning_agent.get_state(config)
        if not state.values or "plan_library" not in state.values:
            return {"error": "学习计划不存在", "thread_id": thread_id}

        current_state = AgentState.model_validate(state.values)
        plan_lib = current_state.plan_library
        
        if plan_lib.current_day_index >= len(plan_lib.full_plan):
            return {
                "thread_id": thread_id,
                "success": False,
                "current_day": plan_lib.current_day_index,
                "total_days": len(plan_lib.full_plan),
                "status": "completed",
                "message": "学习计划已完成"
            }
        
        day_index = plan_lib.current_day_index
        executed_state = executor(current_state)
        
        # 更新真实执行数据
        today_plan = plan_lib.full_plan[day_index]
        for task in today_plan.tasks:
            task.accuracy = accuracy  # 使用前端传入的正确率
            task.actual_minutes = int(task.estimated_minutes * actual_time_ratio)  # 耗时比例
        
        # 更新性能历史
        current_state.student_model.performance_history[-1]["accuracy"] = accuracy
        current_state.student_model.performance_history[-1]["actual_time_spent"] = sum(
            t.actual_minutes for t in today_plan.tasks
        ) / 60
        current_state.execution_feedback.today_accuracy = accuracy
        current_state.execution_feedback.today_actual_time = current_state.student_model.performance_history[-1]["actual_time_spent"]

        # 每天只执行一次反思；若反思器触发调整，立即运行 replanner 并保存真实变更。
        old_version = current_state.plan_library.plan_version
        reflected_state = reflector(current_state)
        replanned_state = {}
        if (
            current_state.execution_feedback.replan_triggered
            and current_state.runtime_info.status != "completed"
        ):
            replanned_state = replanner(current_state)

        updates = {**executed_state, **reflected_state, **replanned_state}
        saved_as_node = "replanner" if replanned_state else "reflector"
        _learning_agent.update_state(config, updates, as_node=saved_as_node)

        reflection = {
            "day": current_state.reflector_state.last_reflected_day,
            "summary": current_state.reflector_state.last_summary,
            "evidence": current_state.reflector_state.evidence,
            "deviation_detected": current_state.execution_feedback.deviation_detected,
            "deviation_type": current_state.execution_feedback.deviation_type,
            "suggested_action": current_state.reflector_state.suggested_action,
            "plan_changes": current_state.reflector_state.last_plan_changes,
            "old_version": old_version,
            "new_version": current_state.plan_library.plan_version,
        }
        
        return {
            "thread_id": thread_id,
            "success": True,
            "current_day": current_state.plan_library.current_day_index,
            "total_days": len(current_state.plan_library.full_plan),
            "status": current_state.runtime_info.status,
            "reflection": reflection,
            "message": "当日任务执行完成"
        }
    except Exception as e:
        return {"error": str(e), "thread_id": thread_id}

def get_full_plan(thread_id: str) -> Dict[str, Any]:
    """把内部 Pydantic 对象整理成适合 API 返回的逐日任务字典。"""
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        state = _learning_agent.get_state(config)
        plan_lib = state.values["plan_library"]
        
        days = []
        for plan in plan_lib.full_plan:
            tasks = []
            for task in plan.tasks:
                tasks.append({
                    "task_id": task.task_id,
                    "description": task.description,
                    "estimated_minutes": task.estimated_minutes,
                    "knowledge_nodes": task.knowledge_nodes,
                    "task_type": task.task_type,
                    "required_accuracy": task.required_accuracy,
                    "completed": task.completed,
                    "actual_minutes": task.actual_minutes,
                    "accuracy": task.accuracy
                })
            
            days.append({
                "day_index": plan.day_index,
                "daily_goal": plan.daily_goal,
                "status": plan.status,
                "date": plan.date,
                "tasks": tasks
            })
        
        return {
            "thread_id": thread_id,
            "phases": plan_lib.phases,
            "plan_version": plan_lib.plan_version,
            "original_total_days": plan_lib.original_total_days,
            "current_day_index": plan_lib.current_day_index,
            "days": days
        }
    except Exception as e:
        return {"error": str(e), "thread_id": thread_id}

def get_performance_history(thread_id: str) -> Dict[str, Any]:
    """返回反思器使用的每日正确率、完成量和实际用时历史。"""
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        state = _learning_agent.get_state(config)
        student = state.values["student_model"]
        
        return {
            "thread_id": thread_id,
            "history": student.performance_history
        }
    except Exception as e:
        return {"error": str(e), "thread_id": thread_id}

# ==================== 测试代码 ====================
if __name__ == "__main__":
    agent = create_learning_agent()
    
    from .state import StudentModel
    
    response = agent.invoke({
        "student_model": StudentModel(
            initial_requirements={"total_days": 3, "subject": "Python编程基础"},
            knowledge_graph={"ch1": "基础语法", "ch2": "条件语句"}
        )
    })
    
    print("\n========== 学习计划执行结果 ==========")
    plan_lib = response["plan_library"]
    print(f"计划版本: v{plan_lib.plan_version}")
    print(f"状态: {response['runtime_info'].status}")
    print(f"完成天数: {len(response['student_model'].performance_history)}")
    
    for plan in plan_lib.full_plan:
        status_icon = "✅" if plan.status == "completed" else "⏳"
        print(f"\n{status_icon} 第{plan.day_index}天: {plan.daily_goal}")
        for task in plan.tasks:
            task_icon = "✅" if task.completed else "⬜"
            print(f"  {task_icon} {task.description} ({task.estimated_minutes}分钟)")
