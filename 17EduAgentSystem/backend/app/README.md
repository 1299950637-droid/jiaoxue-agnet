# 后端代码阅读指南

新的后端采用“公共分层 + 按功能聚合”的结构：

```text
backend/app/
├── main.py              # 唯一的 FastAPI 启动入口
├── api/                 # HTTP 路由，只负责接收和返回数据
├── core/                # 配置、模型和日志等公共能力
├── models/              # 多个功能共享的 API 数据模型
└── agents/
    ├── outline/         # 课程大纲
    ├── planner/         # 学习规划
    ├── qa/              # 实时答疑
    ├── explainer/       # 知识讲解
    └── exam/            # 智能出卷
```

每个 Agent 功能目录内部遵循相同命名：

```text
state.py      # 业务或 LangGraph 状态
schemas.py    # 大模型结构化输出（需要时才存在）
prompts.py    # 提示词
nodes.py      # 模型节点或模型调用封装
graph.py      # LangGraph 工作流
service.py    # 普通业务流程（尚未使用 LangGraph）
```

推荐先阅读课程大纲：

```text
agents/outline/state.py
→ agents/outline/schemas.py
→ agents/outline/prompts.py
→ agents/outline/nodes.py
→ agents/outline/graph.py
→ api/outline.py
→ main.py
```

统一启动命令：

```powershell
python -m uvicorn backend.app.main:app --reload
```

接口文档地址：<http://127.0.0.1:8000/docs>

旧版 `Fast*.py` 和 `backend/agents` 已统一归档到 `legacy/standalone_backend`，不再作为兼容入口。当前唯一正式后端从 `backend/app` 维护并通过 `backend.app.main:app` 启动。
