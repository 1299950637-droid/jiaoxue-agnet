<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-[1200px] mx-auto px-4 md:px-6 space-y-6">
      <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-gray-800 mb-4">
        <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
        </svg>
        返回功能列表
      </button>

      <h1 class="text-2xl font-bold text-gray-800">✏️ 作业批改与评分</h1>
      <div class="bg-white rounded-2xl shadow border p-5 h-[600px] flex flex-col">
        <textarea v-model="content" class="border rounded-xl px-4 py-3 h-32 mb-3" placeholder="粘贴作业内容"></textarea>
        <button @click="start" :disabled="loading" class="bg-indigo-600 disabled:bg-indigo-300 text-white py-3 rounded-xl mb-4">
          {{ loading ? '正在分析...' : '开始批改' }}
        </button>
        <div class="flex-1 bg-gray-50 rounded-xl p-4 overflow-y-auto whitespace-pre-line">{{ result }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { AppsApi } from '../api/index'
const content = ref('')
const result = ref('评语与得分将显示在这里')
const loading = ref(false)
const start = async () => {
  if (!content.value.trim()) {
    result.value = '请先粘贴需要批改的作业内容'
    return
  }
  loading.value = true
  try {
    const response = await AppsApi.grading({ content: content.value.trim() })
    result.value = response.data?.data?.result || response.data?.result || '未生成有效批改结果'
  } catch (error) {
    result.value = `批改失败：${error.response?.data?.error?.message || error.message}`
  } finally {
    loading.value = false
  }
}
</script>
