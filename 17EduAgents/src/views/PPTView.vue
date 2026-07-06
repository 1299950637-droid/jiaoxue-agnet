<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-[1200px] mx-auto px-4 md:px-6 space-y-6">
      <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-gray-800 mb-4">
        <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
        </svg>
        返回功能列表
      </button>

      <h1 class="text-2xl font-bold text-gray-800">📝 课件制作辅助</h1>
      <div class="bg-white rounded-2xl shadow border p-5 h-[600px] flex flex-col">
        <input v-model="topic" placeholder="输入课件主题（如：初中数学-勾股定理）" class="border rounded-xl px-4 py-3 mb-3" />
        <button @click="generate" class="bg-indigo-600 text-white py-3 rounded-xl mb-4">生成课件大纲</button>
        <div class="flex-1 bg-gray-50 rounded-xl p-4 overflow-y-auto whitespace-pre-line">{{ result }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { AppsApi } from '../api/index'
const topic = ref('')
const result = ref('等待生成...')
const generate = async () => {
  const res = await AppsApi.pptAssistant({ topic: topic.value })
  result.value = res.data?.outline || '生成失败'
}
</script>