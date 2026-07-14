import axios from 'axios';

const API_BASE_URL = '/api';

// 创建axios实例
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  // 真实大模型生成计划通常需要数十秒。
  timeout: 240000,
});

// 学习计划API
export const learningPlanApi = {
  /** 创建学习计划 */
  createPlan(data) {
    return api.post('/plan/create', data);
  },
  
  /** 获取计划状态 */
  getPlanStatus(threadId) {
    return api.get(`/plan/status/${threadId}`);
  },
  
  /** 执行当日任务 */
  executeDailyTasks(data) {
    return api.post('/plan/execute', data);
  },
  
  /** 获取完整计划详情 */
  getFullPlan(threadId) {
    return api.get(`/plan/full/${threadId}`);
  },
  
  /** 获取学习表现历史 */
  getPerformanceHistory(threadId) {
    return api.get(`/plan/performance/${threadId}`);
  },
};

export default learningPlanApi;
