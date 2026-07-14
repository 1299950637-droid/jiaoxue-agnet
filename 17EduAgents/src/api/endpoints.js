// 配置所有业务的Web Service URL：endpoint
// api/endpoint.js
// 远程API端点配置文件

// 根据不同环境配置API基础地址
const env = import.meta.env.MODE || 'development'

const config = {
  development: {
    baseURL: 'http://127.0.0.1:9999',  // 远程 web Service Root
    // 大模型生成通常需要 10～60 秒，统一客户端超时不能只给 10 秒。
    timeout: 120000,

    outlineAgentBaseURL: 'http://127.0.0.1:8000',
    outlineAgentTimeout: 120000,
  },
}

// 定义所有API端点
const endpoints = {
  // 智能体应用模块
  agentsapp: {
    apps: '/apps',     // FastAPI提供的URL
    courseOutline: '/course-outline',
    qa: '/qa',                 // 实时答疑
    tutoring: '/tutoring',     // 专业辅导
    knowledgePoint: '/knowledge-point', // 知识点讲解
    pptAssistant: '/ppt-assistant',     // 课件制作辅助
    grading: '/grading',               // 作业批改与评分
    prep: '/prep',                     // 个性化预习内容
    paperGenerator: '/paper-generator', // 智能出卷
    classroom: '/classroom',             // 课堂互动
    mistakeAnalysis: '/mistake-analysis', // 错题分析
  },

  // 工具与MCP模块
  tools: {

  },
  // 工作流配置模块
  workflow: {
  },
  // 其他模块
  common: {
  }
}

// 导出配置
export default {
  ...config[env],
  endpoints,
  // 请求头配置
  headers: {
    'Content-Type': 'application/json',
    'X-Requested-With': 'XMLHttpRequest'
  }
}
