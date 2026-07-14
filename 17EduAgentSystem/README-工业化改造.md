# 工业化改造运行说明

本项目正在按《工业级后端架构设计方案》分阶段改造。本轮完成的是应用基础层，不包含数据库、完整 RAG 和后台任务队列。

## 本轮已完成

- `backend/app/main.py` 改为应用工厂；
- 新增 `/api/v1` 版本化接口；
- 保留原有 `/api` 接口，避免现有 Vue 前端立即失效；
- 统一成功响应、错误响应和请求 `request_id`；
- 增加全局异常处理，不向客户端暴露内部堆栈；
- 增加请求耗时日志；
- CORS 改为环境变量配置；
- 增加统一的延迟 LLM Gateway 和 Fake LLM；
- 同步 Agent 工作从 FastAPI 事件循环移到线程池；
- 增加基础接口测试和配置样例。

## Windows 开发环境启动

必须使用项目自己的 `.venv`，不要误用系统 Anaconda：

```powershell
cd D:\pycharm\PyCharmMiscProject\agent-shizhan\17EduAgentSystem
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
python -m uvicorn backend.app.main:app --reload --port 8000
```

浏览器访问：

- API 文档：`http://127.0.0.1:8000/docs`
- 健康检查：`http://127.0.0.1:8000/api/v1/health`

## 运行测试

```powershell
.\.venv\Scripts\python.exe -m pytest
```

测试默认设置 `LLM_PROVIDER=fake`，不会产生真实模型费用。

## 新旧接口示例

| 业务 | 推荐新接口 | 兼容旧接口 |
|---|---|---|
| 健康检查 | `GET /api/v1/health` | `GET /api/health` |
| 创建大纲 | `POST /api/v1/outlines` | `POST /api/generate-outline` |
| 创建计划 | `POST /api/v1/learning-plans` | `POST /api/plan/create` |
| 创建答疑会话 | `POST /api/v1/qa/conversations` | `POST /api/qa/create` |
| 创建讲解会话 | `POST /api/v1/explanations` | `POST /api/explainer/create` |
| 智能出卷 | `POST /api/v1/exams` | `POST /api/exam/generate` |

## 尚未完成

- PostgreSQL、Alembic 和 Repository；
- Redis 与后台任务队列；
- PDF 解析、向量化、检索和引用闭环；
- JWT 用户认证和角色权限；
- 全部旧 Agent 的合并与删除；
- 所有 Agent 节点的结构化日志替换。

这些内容应在本轮代码稳定后继续实施，不能把内存会话误认为已经持久化。
