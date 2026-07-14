<template>
  <main class="min-h-screen bg-gray-50 py-8">
    <div class="mx-auto max-w-6xl px-6">
      <button class="mb-4 text-sm text-gray-600 hover:text-indigo-600" @click="$router.back()">← 返回功能列表</button>
      <h1 class="text-3xl font-bold text-gray-900">课堂互动活动设计</h1>
      <p class="mt-2 text-gray-500">根据课程内容生成随堂测验、投票和分组讨论方案。</p>

      <div class="mt-8 grid gap-6 lg:grid-cols-2">
        <form class="space-y-4 rounded-2xl border bg-white p-6 shadow-sm" @submit.prevent="generate">
          <label class="block text-sm font-medium">学科
            <input v-model.trim="form.subject" required class="mt-1 w-full rounded-lg border px-3 py-2" placeholder="例如：数学" />
          </label>
          <label class="block text-sm font-medium">年级
            <input v-model.trim="form.grade" required class="mt-1 w-full rounded-lg border px-3 py-2" placeholder="例如：初二" />
          </label>
          <label class="block text-sm font-medium">章节
            <input v-model.trim="form.chapter" required class="mt-1 w-full rounded-lg border px-3 py-2" placeholder="例如：一次函数" />
          </label>
          <label class="block text-sm font-medium">知识点（用逗号分隔）
            <input v-model.trim="knowledgeText" required class="mt-1 w-full rounded-lg border px-3 py-2" placeholder="函数图像, 正比例函数" />
          </label>
          <label class="block text-sm font-medium">课堂时长（分钟）
            <input v-model.number="form.duration_minutes" type="number" min="10" max="180" required class="mt-1 w-full rounded-lg border px-3 py-2" />
          </label>
          <button :disabled="loading" class="w-full rounded-lg bg-indigo-600 py-3 font-medium text-white disabled:bg-indigo-300">
            {{ loading ? '正在设计...' : '生成互动方案' }}
          </button>
          <p v-if="error" class="rounded-lg bg-red-50 p-3 text-sm text-red-600">{{ error }}</p>
        </form>

        <section class="rounded-2xl border bg-white p-6 shadow-sm">
          <h2 class="text-xl font-semibold">活动方案</h2>
          <p v-if="!result && !loading" class="mt-16 text-center text-gray-400">填写课程信息后生成方案</p>
          <div v-if="result?.is_simulated" class="mt-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-700">当前为测试模拟结果</div>
          <div v-if="result?.activities" class="mt-5 space-y-4">
            <article v-for="(item, index) in result.activities" :key="index" class="rounded-xl border p-4">
              <div class="flex items-center justify-between">
                <h3 class="font-semibold">{{ item.title }}</h3>
                <span class="text-xs text-indigo-600">{{ item.duration_minutes }} 分钟</span>
              </div>
              <p class="mt-2 text-sm text-gray-600">{{ item.description }}</p>
              <p class="mt-2 text-xs text-gray-400">类型：{{ item.activity_type }}</p>
            </article>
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

const form = reactive({ subject: '', grade: '', chapter: '', duration_minutes: 45 })
const knowledgeText = ref('')
const loading = ref(false)
const error = ref('')
const result = ref(null)

const generate = async () => {
  const knowledge_points = knowledgeText.value.split(/[,，]/).map(item => item.trim()).filter(Boolean)
  if (!knowledge_points.length) {
    error.value = '请至少填写一个知识点'
    return
  }
  loading.value = true
  error.value = ''
  result.value = null
  try {
    const response = await AppsApi.classroom({ ...form, knowledge_points })
    result.value = response.data ?? response
  } catch (err) {
    error.value = err.response?.data?.error?.message || err.message || '生成失败'
  } finally {
    loading.value = false
  }
}
</script>
