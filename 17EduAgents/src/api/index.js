// 根据业务，对request.js进行二次封装。

import { get, post, uploadFile } from './request.js'
import endpointConfig from './endpoints.js'

const { endpoints } = endpointConfig

// ==================== 智能体应用模块 ====================
export const AppsApi = {
  // 代码应用
  get_agentapps: (data) => {
    return post(endpoints.agentsapp.apps, data).then(response => response.data ?? response)
  },

   // 实时答疑
  qa: (data) => {
    return post(endpoints.agentsapp.qa, data);
  },

  // 专业辅导
  tutoring: (data) => {
    return post(endpoints.agentsapp.tutoring, data);
  },

  // 知识点讲解
  knowledgePoint: (data) => {
    return post(endpoints.agentsapp.knowledgePoint, data);
  },

  // 课件制作辅助
  pptAssistant: (data) => {
    return post(endpoints.agentsapp.pptAssistant, data);
  },

  // 作业批改与评分
  grading: (data) => {
    return post(endpoints.agentsapp.grading, data);
  },

  // 个性化预习内容
  prep: (data) => {
    return post(endpoints.agentsapp.prep, data);
  },

  // 智能出卷
  paperGenerator: (data) => {
    return post(endpoints.agentsapp.paperGenerator, data);
  },
  // 大纲生成
  generateOutline: (data) => {
    return post(endpoints.agentsapp.courseOutline, data);
  },
  classroom: (data) => {
    return post(endpoints.agentsapp.classroom, data);
  },
  mistakeAnalysis: (data) => {
    return post(endpoints.agentsapp.mistakeAnalysis, data);
  },
}

// ==================== 工作流模块 ====================

// ==================== 工具模块 ====================

// ==================== 其他模块 ====================

// 统一导出所有API
export default {
  agents: AppsApi,
}
