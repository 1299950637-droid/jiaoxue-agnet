<template>
  <main class="min-h-screen bg-gray-50 py-8">
    <div class="mx-auto max-w-6xl px-6">
      <button class="mb-4 text-sm text-gray-600 hover:text-indigo-600" @click="$router.back()">← 返回功能列表</button>
      <h1 class="text-3xl font-bold text-gray-900">智能错题分析</h1>
      <p class="mt-2 text-gray-500">比较学生答案与正确答案，分析错误原因并给出复习建议。</p>

      <div class="mt-8 grid gap-6 lg:grid-cols-2">
        <form class="space-y-4 rounded-2xl border bg-white p-6 shadow-sm" @submit.prevent="analyze">
          <div class="grid grid-cols-2 gap-3">
            <label class="text-sm font-medium">学科<input v-model.trim="form.subject" required class="mt-1 w-full rounded-lg border px-3 py-2" /></label>
            <label class="text-sm font-medium">章节<input v-model.trim="form.chapter" required class="mt-1 w-full rounded-lg border px-3 py-2" /></label>
          </div>
          <label class="block text-sm font-medium">知识点<input v-model.trim="form.knowledge_point" required class="mt-1 w-full rounded-lg border px-3 py-2" /></label>
          <label class="block text-sm font-medium">题型
            <select v-model="form.question_type" class="mt-1 w-full rounded-lg border px-3 py-2">
              <option>选择题</option><option>填空题</option><option>解答题</option><option>作文</option>
            </select>
          </label>
          <label class="block text-sm font-medium">题目内容<textarea v-model.trim="form.question_content" required rows="3" class="mt-1 w-full rounded-lg border px-3 py-2" /></label>
          <label class="block text-sm font-medium">正确答案<textarea v-model.trim="form.correct_answer" required rows="2" class="mt-1 w-full rounded-lg border px-3 py-2" /></label>
          <label class="block text-sm font-medium">学生答案<textarea v-model.trim="form.student_answer" required rows="2" class="mt-1 w-full rounded-lg border px-3 py-2" /></label>
          <button :disabled="loading" class="w-full rounded-lg bg-indigo-600 py-3 font-medium text-white disabled:bg-indigo-300">{{ loading ? '正在分析...' : '开始分析' }}</button>
          <p v-if="error" class="rounded-lg bg-red-50 p-3 text-sm text-red-600">{{ error }}</p>
        </form>

        <section class="rounded-2xl border bg-white p-6 shadow-sm">
          <h2 class="text-xl font-semibold">诊断结果</h2>
          <p v-if="!result && !loading" class="mt-16 text-center text-gray-400">提交错题后显示诊断结果</p>
          <div v-if="result?.is_simulated" class="mt-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-700">当前为测试模拟结果</div>
          <div v-if="result?.error_analysis" class="mt-5 space-y-5">
            <div><h3 class="font-semibold text-red-600">{{ result.error_type }}</h3><p class="mt-2 text-gray-700">{{ result.error_analysis }}</p></div>
            <div><h3 class="font-semibold">改进建议</h3><ul class="mt-2 list-disc space-y-1 pl-5 text-gray-700"><li v-for="item in result.improvement_suggestions" :key="item">{{ item }}</li></ul></div>
            <p class="rounded-lg bg-indigo-50 p-3 text-indigo-700">建议复习时间：{{ result.recommended_review_date }}</p>
          </div>
          <pre v-else-if="result?.result" class="mt-5 whitespace-pre-wrap text-sm leading-7">{{ result.result }}</pre>
        </section>
      </div>
    </div>
  </main>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { AppsApi } from '../api/index.js'

const form = reactive({ subject: '', chapter: '', knowledge_point: '', question_content: '', question_type: '解答题', correct_answer: '', student_answer: '' })
const loading = ref(false)
const error = ref('')
const result = ref(null)

const analyze = async () => {
  loading.value = true
  error.value = ''
  result.value = null
  try {
    const response = await AppsApi.mistakeAnalysis({ ...form })
    result.value = response.data ?? response
  } catch (err) {
    error.value = err.response?.data?.error?.message || err.message || '分析失败'
  } finally {
    loading.value = false
  }
}
</script>
