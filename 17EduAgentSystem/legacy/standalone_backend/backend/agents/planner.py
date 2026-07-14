"""
学习规划智能体（自动化流程）
"""
from datetime import date, timedelta
from typing import Literal, Optional, Dict, Any, List
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate

from .states.planner import AgentState, DailyPlan, Task
from .prompts.planner import PLANNER_SYSTEM_PROMPT, REFLECTOR_SYSTEM_PROMPT
from .planner_agents import planner_agent, reflector_agent

def planner(state: AgentState) -> dict:
    """
    规划器：生成完整学习计划
    """
    print("[规划器] 开始生成学习计划...")
    state.runtime_info.start_time = date.today().isoformat()
    
    # 获取初始需求
    total_days = state.student_model.initial_requirements.get("total_days", 12)
    state.plan_library.original_total_days = total_days
    
    # 使用智能体生成计划
    planner_template = ChatPromptTemplate.from_template(PLANNER_SYSTEM_PROMPT)
    prompts = planner_template.invoke({
        "knowledge_graph": state.student_model.knowledge_graph,
        "total_days": total_days,
        "subject": state.student_model.initial_requirements.get("subject", "")
    })
    
    _response = planner_agent.invoke({
        "messages": [HumanMessage(content=prompts.to_string())]
    })
    
    # 解析响应并生成标准化计划
    results = _response["structured_response"]
    
    daily_plans = []
    # 如果LLM返回了数据，使用LLM结果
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
    
    # 模拟用户执行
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
    
    # 设置今日完成标记（用于路由判断）
    state.execution_feedback.today_tasks_completed = completed_ids
    state.execution_feedback.today_accuracy = 0.9
    
    print(f"[执行器] 第{today_plan.day_index}天任务完成")
    return {
        "plan_library": state.plan_library,
        "student_model": state.student_model,
        "execution_feedback": state.execution_feedback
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
        return {"execution_feedback": state.execution_feedback}
    
    # 使用智能体分析偏差
    reflector_template = ChatPromptTemplate.from_template(REFLECTOR_SYSTEM_PROMPT)
    prompts = reflector_template.invoke({
        "history": history,
        "current_day": state.plan_library.current_day_index
    })
    
    _response = reflector_agent.invoke({
        "messages": [HumanMessage(content=prompts.to_string())]
    })
    
    results = _response["structured_response"]
    
    # 根据智能体建议更新状态
    if results.deviation_type != "none":
        state.execution_feedback.deviation_detected = True
        state.execution_feedback.deviation_type = results.deviation_type
        state.reflector_state.suggested_action = results.action
        state.execution_feedback.replan_triggered = True
        print(f"[反思器] 检测到{results.deviation_type}，触发重规划")
    else:
        state.execution_feedback.deviation_detected = False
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
        print("[重规划器] 已为后续3天增加复习任务")
    
    elif deviation_type == "time_overrun":
        # 减少后续每天的新任务数量
        for plan in remaining_plans:
            new_tasks = [t for t in plan.tasks if t.task_type == "new"]
            if len(new_tasks) > 1:
                plan.tasks = [t for t in plan.tasks if t.task_type != "new" or t == new_tasks[0]]
        print("[重规划器] 已减少后续每天的新任务数量")
    
    state.plan_library.plan_version += 1
    state.execution_feedback.replan_triggered = False
    print(f"[重规划器] 计划调整完成，当前版本：v{state.plan_library.plan_version}")
    
    return {
        "plan_library": state.plan_library,
        "execution_feedback": state.execution_feedback
    }

def should_continue(state: AgentState) -> Literal["executor", "reflector", "replanner", "__end__"]:
    """状态图条件路由"""
    if state.runtime_info.status == "completed":
        return "__end__"
    if state.execution_feedback.replan_triggered:
        return "replanner"
    if state.execution_feedback.today_tasks_completed:
        return "reflector"
    return "executor"

# ==================== 构建Agent ====================
def create_learning_agent():
    """创建学习规划智能体"""
    _graph = StateGraph(AgentState)
    
    _graph.add_node("planner", planner)
    _graph.add_node("executor", executor)
    _graph.add_node("reflector", reflector)
    _graph.add_node("replanner", replanner)
    
    _graph.add_edge(START, "planner")
    _graph.add_edge("planner", "executor")
    _graph.add_conditional_edges("executor", should_continue)
    _graph.add_conditional_edges("reflector", should_continue)
    _graph.add_edge("replanner", "executor")
    
    _agent = _graph.compile(checkpointer=MemorySaver())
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
    """创建学习计划"""
    import uuid
    if not thread_id:
        thread_id = str(uuid.uuid4())
    
    from .states.planner import StudentModel, AgentState
    
    initial_state = AgentState(
        student_model=StudentModel(
            initial_requirements={"total_days": total_days, "subject": subject},
            knowledge_graph=knowledge_graph or {},
            weak_points=weak_points or []
        )
    )
    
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
    """获取计划状态"""
    config = {"configurable": {"thread_id": thread_id}}
    try:
        state = _learning_agent.get_state(config)
        plan_lib = state.values["plan_library"]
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
    """执行当日任务"""
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        state = _learning_agent.get_state(config)
        plan_lib = state.values["plan_library"]
        
        if plan_lib.current_day_index >= len(plan_lib.full_plan):
            return {
                "thread_id": thread_id,
                "success": False,
                "current_day": plan_lib.current_day_index,
                "total_days": len(plan_lib.full_plan),
                "status": "completed",
                "message": "学习计划已完成"
            }
        
        # 手动触发执行器节点（替代原invoke逻辑）
        current_state = state.values
        executed_state = executor(current_state)
        
        # 更新真实执行数据
        today_plan = plan_lib.full_plan[plan_lib.current_day_index]
        for task in today_plan.tasks:
            task.accuracy = accuracy  # 使用前端传入的正确率
            task.actual_minutes = int(task.estimated_minutes * actual_time_ratio)  # 耗时比例
        
        # 更新性能历史
        state.values["student_model"].performance_history[-1]["accuracy"] = accuracy
        state.values["student_model"].performance_history[-1]["actual_time_spent"] = sum(
            t.actual_minutes for t in today_plan.tasks
        ) / 60
        
        # 保存状态并推进流程
        _learning_agent.update_state(config, executed_state)
        final_state = _learning_agent.invoke(None, config=config)
        
        return {
            "thread_id": thread_id,
            "success": True,
            "current_day": final_state["plan_library"].current_day_index,
            "total_days": len(final_state["plan_library"].full_plan),
            "status": final_state["runtime_info"].status,
            "message": "当日任务执行完成"
        }
    except Exception as e:
        return {"error": str(e), "thread_id": thread_id}

def get_full_plan(thread_id: str) -> Dict[str, Any]:
    """获取完整计划详情"""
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
            "plan_version": plan_lib.plan_version,
            "original_total_days": plan_lib.original_total_days,
            "current_day_index": plan_lib.current_day_index,
            "days": days
        }
    except Exception as e:
        return {"error": str(e), "thread_id": thread_id}

def get_performance_history(thread_id: str) -> Dict[str, Any]:
    """获取学习表现历史"""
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
    
    from .states.planner import StudentModel
    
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