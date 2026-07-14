# 教育辅助平台

基于前后端分离架构构建的全流程智能教育平台，覆盖教学前、教学中和教学后场景。平台提供课程大纲、学习规划、实时答疑、知识点辅导、课件制作、作业批改、智能出卷、个性化预习等核心智能体，并扩展课堂设计、错题分析和共享知识库能力。

## 技术栈

- 前端：Vue 3、Vue Router、Tailwind CSS、Axios、Vite
- 后端：Python 3.11、FastAPI、Pydantic、SQLite
- AI：LangChain、LangGraph、Ollama 本地 Qwen / DashScope 通义千问
- 文档：OpenPyXL、python-docx
- 工程：统一异常、请求 ID、结构化日志、Fake LLM、Pytest

## 系统架构

```text
Vue3 + TailwindCSS
        │ HTTP /api/v1
        ▼
FastAPI 应用工厂
├── api/                 路由与参数校验
├── services/            业务、存储、导出
├── agents/              智能体与 LangGraph
├── llm/                 Ollama / Tongyi / Fake 网关
└── core/                配置、日志、异常、中间件
```

课程大纲核心工作流：

```text
用户个性化参数
      ↓
总调度器 coordinator
      ↓
章节 Agent
      ↓
小节 Agent
      ↓
知识点 Agent
      ↓
质量检查 Agent
      ↓
自动存档 → 版本管理 → JSON / Excel / Word
```

大纲 State 会贯穿课程难度、受众、总学时、章节数量、知识点密度和教学场景；每个节点通过 `execution_trace` 记录交接轨迹，质量节点返回结构完整性评分。

## 目录

```text
agent-shizhan/
├── 17EduAgents/                  # Vue3 前端
└── 17EduAgentSystem/             # FastAPI 后端
    ├── backend/app/
    │   ├── agents/outline/       # 大纲 LangGraph 与子 Agent
    │   ├── api/                  # v1 与兼容接口
    │   ├── services/             # 持久化、版本、导出
    │   ├── llm/                  # 模型网关
    │   └── main.py               # 统一入口
    ├── data/                     # SQLite 运行数据（Git 忽略）
    ├── teaching_materials/
    └── tests/
```

## 启动

### 1. 后端

```powershell
cd D:\pycharm\PyCharmMiscProject\agent-shizhan\17EduAgentSystem
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn backend.app.main:app --reload --port 8000
```

API 文档：<http://127.0.0.1:8000/docs>

### 2. Ollama 本地 Qwen

```powershell
ollama pull qwen2.5:7b
ollama serve
```

`.env`：

```env
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5:7b
OLLAMA_BASE_URL=http://127.0.0.1:11434
```

没有本地模型时可以使用 `LLM_PROVIDER=fake` 运行完整演示和测试。

### 3. 前端

```powershell
cd D:\pycharm\PyCharmMiscProject\agent-shizhan\17EduAgents
npm install
npm run dev
```

前端地址：<http://127.0.0.1:5173>

## 大纲 API

| 方法 | 地址 | 用途 |
|---|---|---|
| POST | `/api/v1/outlines` | 多 Agent 生成并自动存档 |
| GET | `/api/v1/outlines` | 历史资源库 |
| GET | `/api/v1/outlines/{id}` | 查看指定大纲/版本 |
| GET | `/api/v1/outlines/{id}/versions` | 版本记录 |
| POST | `/api/v1/outlines/{id}/versions` | 保存新版本 |
| POST | `/api/v1/outlines/{id}/reuse` | 复用历史版本 |
| GET | `/api/v1/outlines/{id}/export?format=xlsx` | JSON/Excel/Word 导出 |

## 验证

```powershell
python -m pytest -q
```

测试覆盖统一 API、参数校验、五段大纲工作流、资源存档、版本回溯、历史复用和三种格式导出。前端使用 `npm run build` 验证生产构建。
