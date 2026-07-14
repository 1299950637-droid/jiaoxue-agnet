# 旧版独立后端归档

此目录保存工业化改造前的独立 FastAPI 服务，仅用于历史参考，不属于当前正式运行代码。

## 当前唯一正式入口

```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

正式后端只维护：

```text
backend/app/
```

## 归档内容

`standalone_backend/` 保留原来的 `Fast*.py` 和 `backend/agents/` 相对结构。旧入口存在重复路由、宽松 CORS、异常细节泄露和多进程端口冲突等问题，不应与正式服务同时启动，也不参与当前测试和部署。

如需查阅旧实现，请只进行代码阅读。除非专门做迁移验证，不要直接运行这些入口。
