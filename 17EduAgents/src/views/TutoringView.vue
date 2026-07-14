<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-[1200px] mx-auto px-4 md:px-6 space-y-6">
      
      <!-- 返回按钮 -->
      <header>
        <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-gray-800 mb-4">
          <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          返回功能列表
        </button>

        <h1 class="text-2xl font-bold text-gray-800">
          🎓 专业辅导智能体
        </h1>
        <p class="text-gray-500 text-sm">针对学科问题进行深度讲解、步骤拆解、举一反三</p>
      </header>

      <!-- 聊天主体 -->
      <div class="bg-white rounded-2xl shadow border flex flex-col h-[600px]">
        <!-- 头部 -->
        <div class="border-b px-5 py-3 bg-gray-50 rounded-t-2xl">
          <div class="flex items-center gap-2">
            <i class="fas fa-user-graduate text-indigo-600"></i>
            <span class="font-semibold">专业辅导老师</span>
            <span class="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full">在线</span>
          </div>
        </div>

        <!-- 消息区 -->
        <div class="flex-1 overflow-y-auto p-5 space-y-4">
          <div class="flex justify-start">
            <div class="bg-gray-100 rounded-2xl rounded-bl-none px-4 py-2 text-sm">
              你好！请告诉我你需要辅导的学科、题目或知识点，我会为你详细讲解。
            </div>
          </div>

          <div
            v-for="(msg, index) in messages"
            :key="index"
            class="flex"
            :class="msg.role === 'user' ? 'justify-end' : 'justify-start'"
          >
            <div
              class="rounded-2xl px-4 py-2 max-w-[80%] text-sm"
              :class="msg.role === 'user' 
                ? 'bg-indigo-600 text-white rounded-br-none' 
                : 'bg-gray-100 text-gray-800 rounded-bl-none'"
            >
              {{ msg.content }}
            </div>
          </div>

          <!-- 加载中 -->
          <div v-if="loading" class="flex justify-start">
            <div class="bg-gray-100 rounded-2xl rounded-bl-none px-4 py-2 text-sm">
              正在思考解答...
            </div>
          </div>
        </div>

        <!-- 输入框 -->
        <div class="border-t p-3 flex gap-2">
          <input
            v-model="question"
            @keyup.enter="sendQuestion"
            placeholder="请输入你需要辅导的问题..."
            class="flex-1 border rounded-xl px-4 py-2 text-sm focus:ring-2 focus:ring-indigo-200"
          />
          <button
            @click="sendQuestion"
            class="bg-indigo-600 hover:bg-indigo-700 text-white px-5 py-2 rounded-xl"
          >
            <i class="fas fa-paper-plane"></i>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
// 引入你已经写好的接口
import { AppsApi } from '../api/index'

const messages = ref([])
const question = ref('')
const loading = ref(false)

// 发送问题
const sendQuestion = async () => {
  const q = question.value.trim()
  if (!q) return

  // 用户消息
  messages.value.push({ role: 'user', content: q })
  question.value = ''
  loading.value = true

  try {
    // 调用后端专业辅导接口
    const res = await AppsApi.tutoring({ question: q })
    messages.value.push({
      role: 'assistant',
      content: res.data?.data?.answer || res.data?.answer || '老师正在努力解答，请稍后再试。'
    })
  } catch (e) {
    messages.value.push({
      role: 'assistant',
      content: `辅导失败：${e.response?.data?.error?.message || e.message}`
    })
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 样式完全和你的项目统一 */
</style>
