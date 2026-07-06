<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-[1200px] mx-auto px-4 md:px-6 space-y-6">
      <!-- 返回按钮 -->
      <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-gray-800 mb-4">
        <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
        </svg>
        返回功能列表
      </button>

      <!-- 标题 -->
      <h1 class="text-2xl font-bold text-gray-800">🔍 个性学习规划</h1>

      <!-- 主容器 -->
      <div class="bg-white rounded-2xl shadow border p-5 h-[600px] flex flex-col">
        <!-- 表单区域 -->
        <div class="space-y-4 mb-4">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">学习学科</label>
              <input 
                v-model="form.subject" 
                class="w-full border rounded-xl px-4 py-3" 
                placeholder="例如：数学+高三函数" 
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">总学习天数</label>
              <input 
                v-model.number="form.totalDays" 
                type="number" 
                min="1" 
                class="w-full border rounded-xl px-4 py-3" 
                placeholder="输入天数（如7）" 
              />
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">薄弱知识点（可选，逗号分隔）</label>
            <input 
              v-model="form.weakPoints" 
              class="w-full border rounded-xl px-4 py-3" 
              placeholder="例如：三角函数,导数应用" 
            />
          </div>

          <div class="flex gap-3">
            <button 
              @click="createLearningPlan" 
              class="flex-1 bg-indigo-600 text-white py-3 rounded-xl hover:bg-indigo-700 transition"
              :disabled="loading"
            >
              <span v-if="loading">生成中...</span>
              <span v-else>生成学习计划</span>
            </button>
            
            <button 
              v-if="threadId" 
              @click="executeDailyTask" 
              class="flex-1 bg-green-600 text-white py-3 rounded-xl hover:bg-green-700 transition"
              :disabled="loading"
            >
              执行今日任务
            </button>
          </div>
        </div>

        <!-- 结果展示区域 -->
        <div class="flex-1 bg-gray-50 rounded-xl p-4 whitespace-pre-line overflow-auto text-gray-800">
          <div v-if="loading" class="flex items-center justify-center h-full text-gray-500">
            <span>加载中，请稍候...</span>
          </div>
          <div v-else-if="!output" class="flex items-center justify-center h-full text-gray-400">
            <span>请输入信息并点击生成学习计划</span>
          </div>
          <div v-else>{{ output }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

// 初始化 API 实例（对接你的 FastAPI 后端）
const api = axios.create({
  baseURL: 'http://localhost:8001', // 后端地址保持不变
  headers: {
    'Content-Type': 'application/json'
  }
})

// 响应式数据
const form = ref({
  subject: '',
  totalDays: 7,
  weakPoints: ''
})
const output = ref('')
const loading = ref(false)
const threadId = ref('')

// 1. 创建学习计划（对接后端 planner 智能体）
const createLearningPlan = async () => {
  if (!form.value.subject) {
    output.value = '❌ 请输入学习学科'
    return
  }
  if (!form.value.totalDays || form.value.totalDays < 1) {
    output.value = '❌ 请输入有效的总学习天数（≥1）'
    return
  }

  loading.value = true
  output.value = ''
  
  try {
    const reqData = {
      total_days: form.value.totalDays,
      subject: form.value.subject,
      weak_points: form.value.weakPoints 
        ? form.value.weakPoints.split(',').map(item => item.trim()) 
        : [],
      thread_id: threadId.value || undefined
    }

    // 调用后端创建计划接口
    const res = await api.post('/api/plan/create', reqData)
    
    if (res.data.success) {
      threadId.value = res.data.data.thread_id || threadId.value
      output.value = `✅ 学习计划创建成功！\n\n`
      output.value += `计划ID：${threadId.value}\n`
      output.value += `总天数：${form.value.totalDays}\n`
      output.value += `学科：${form.value.subject}\n\n`
      output.value += `📋 计划详情：\n${JSON.stringify(res.data.data, null, 2)}`

      // 自动获取完整计划
      setTimeout(async () => {
        await getPlanDetail()
      }, 500)
    }
  } catch (err) {
    output.value = `❌ 生成失败：${err.response?.data?.detail || err.message}`
  } finally {
    loading.value = false
  }
}

// 2. 获取计划详情
const getPlanDetail = async () => {
  if (!threadId.value) return
  
  try {
    const res = await api.post('/api/plan/detail', { thread_id: threadId.value })
    if (res.data.success) {
      output.value += `\n\n✅ 最新计划详情：\n${JSON.stringify(res.data.data, null, 2)}`
    }
  } catch (err) {
    output.value += `\n⚠️ 获取详情失败：${err.response?.data?.detail || err.message}`
  }
}

// 3. 执行每日任务（对接反思器/执行器智能体）
const executeDailyTask = async () => {
  if (!threadId.value) {
    output.value = '❌ 请先创建学习计划'
    return
  }

  loading.value = true
  
  try {
    const res = await api.post('/api/plan/execute', {
      thread_id: threadId.value,
      accuracy: 0.9,
      actual_time_ratio: 1.0
    })
    
    if (res.data.success) {
      output.value = `✅ 今日任务执行成功！\n\n`
      output.value += `📝 执行结果：\n${JSON.stringify(res.data.data, null, 2)}`

      setTimeout(async () => {
        await getPlanStatus()
      }, 500)
    }
  } catch (err) {
    output.value = `❌ 任务执行失败：${err.response?.data?.detail || err.message}`
  } finally {
    loading.value = false
  }
}

// 4. 获取计划状态
const getPlanStatus = async () => {
  if (!threadId.value) return
  
  try {
    const res = await api.post('/api/plan/status', { thread_id: threadId.value })
    if (res.data.success) {
      output.value += `\n\n📊 当前计划状态：\n${JSON.stringify(res.data.data, null, 2)}`
    }
  } catch (err) {
    output.value += `\n⚠️ 获取状态失败：${err.response?.data?.detail || err.message}`
  }
}
</script>

<style scoped>
/* 自定义滚动条 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}
::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}
::-webkit-scrollbar-thumb {
  background: #c5c5c5;
  border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>