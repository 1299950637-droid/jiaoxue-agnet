<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-7xl mx-auto px-4">
      <!-- 头部（加返回按钮） -->
      <header class="mb-8">
        <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-gray-800 mb-4">
          <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          返回功能列表
        </button>
        <h1 class="text-3xl font-bold text-gray-800 mb-2">
          <i class="fa fa-book text-blue-600 mr-2"></i>
          AI 教学大纲生成器
        </h1>
        <p class="text-gray-500">基于智能体 Agent 自动生成专业课程大纲</p>
      </header>

      <!-- 主内容区 -->
      <div class="grid md:grid-cols-2 gap-8">
        <!-- 左侧表单 -->
        <div class="bg-white rounded-xl shadow p-6">
          <h2 class="text-lg font-semibold mb-4">课程信息配置</h2>

          <form @submit.prevent="handleGenerate" class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">课程名称 *</label>
              <input
                v-model="form.course_name"
                type="text"
                class="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                placeholder="例如：Python 编程入门"
                required
              />
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">课程描述 *</label>
              <textarea
                v-model="form.course_description"
                rows="3"
                class="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                placeholder="描述课程目标、内容、价值"
                required
              ></textarea>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">难度等级 *</label>
              <select
                v-model="form.difficulty_level"
                class="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                required
              >
                <option value="">请选择难度</option>
                <option value="入门">入门</option>
                <option value="中级">中级</option>
                <option value="高级">高级</option>
                <option value="专家">专家</option>
              </select>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">目标受众 *</label>
              <input
                v-model="form.target_audience"
                type="text"
                class="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                placeholder="例如：零基础学习者"
                required
              />
            </div>

            <button
              type="submit"
              :disabled="loading"
              class="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-medium flex items-center justify-center gap-2"
            >
              <i class="fa fa-magic"></i>
              <span v-if="!loading">生成教学大纲</span>
              <span v-else>生成中...</span>
            </button>

            <button
              type="button"
              @click="handleClear"
              class="w-full bg-gray-200 hover:bg-gray-300 text-gray-700 py-3 rounded-lg font-medium"
            >
              清空表单
            </button>
          </form>
        </div>

        <!-- 右侧结果 -->
        <div class="bg-white rounded-xl shadow p-6">
          <div class="flex justify-between items-center mb-4">
            <h2 class="text-lg font-semibold">大纲结果</h2>
            <button
              @click="handleCopy"
              :disabled="!result"
              class="text-blue-600 hover:text-blue-800 text-sm flex items-center gap-1"
            >
              <i class="fa fa-copy"></i>
              {{ copySuccess ? '复制成功' : '复制大纲' }}
            </button>
          </div>

          <!-- 空状态 -->
          <div v-if="!loading && !result && !error" class="h-96 flex flex-col items-center justify-center text-gray-400">
            <i class="fa fa-file-text-o text-4xl mb-3"></i>
            <p>填写信息后点击生成即可查看大纲</p>
          </div>

          <!-- 加载中 -->
          <div v-if="loading" class="h-96 flex flex-col items-center justify-center text-blue-600">
            <i class="fa fa-spinner fa-spin text-2xl mb-3"></i>
            <p>AI 智能生成中，请稍候...</p>
          </div>

          <!-- 错误 -->
          <div v-if="error" class="h-96 flex flex-col items-center justify-center text-red-500">
            <i class="fa fa-exclamation-circle text-2xl mb-3"></i>
            <p>{{ error }}</p>
          </div>

          <!-- 结果 -->
          <div v-if="result" id="resultContent" class="max-h-[700px] overflow-y-auto pr-2 space-y-6">
            <div class="border-b pb-3 mb-3">
              <h3 class="text-xl font-bold">{{ result.course_name }}</h3>
            </div>

            <div v-for="(chapter, idx) in result.chapters" :key="idx" class="mb-6">
              <div class="bg-blue-50 p-3 rounded-lg flex items-start">
                <span class="bg-blue-600 text-white w-6 h-6 rounded-full flex items-center justify-center text-xs mr-2 mt-0.5">
                  {{ idx + 1 }}
                </span>
                <div>
                  <h4 class="font-bold">{{ chapter.name }}</h4>
                  <p class="text-sm text-gray-600 mt-1">{{ chapter.description }}</p>
                </div>
              </div>

              <div v-for="(sec, secIdx) in chapter.sections" :key="secIdx" class="ml-8 mt-3">
                <div class="flex items-center">
                  <span class="text-blue-600 font-medium mr-2">{{ idx + 1 }}.{{ secIdx + 1 }}</span>
                  <h5 class="font-medium">{{ sec.name }}</h5>
                </div>
                <p class="text-sm text-gray-500 ml-7 mt-1">{{ sec.description }}</p>

                <div class="ml-7 mt-2">
                  <span class="text-xs bg-gray-100 px-2 py-1 rounded text-gray-500">知识点</span>
                  <ul class="mt-1 space-y-1">
                    <li v-for="(kp, kpIdx) in sec.knowledge_points" :key="kpIdx" class="text-sm text-gray-600">
                      <span class="text-blue-600 mr-1">•</span>{{ kp.name }}
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import axios from 'axios'

// 表单数据
const form = reactive({
  course_name: '',
  course_description: '',
  difficulty_level: '',
  target_audience: ''
})

// 状态
const loading = ref(false)
const result = ref(null)
const error = ref(null)
const copySuccess = ref(false)

// 提交生成（直接对接你的FastAPI后端）
const handleGenerate = async () => {
  loading.value = true
  error.value = null
  result.value = null

  try {
    // ✅ 直接调用你的后端接口
    const res = await axios.post('http://localhost:8000/api/generate-outline', {
      course_name: form.course_name,
      course_description: form.course_description,
      difficulty_level: form.difficulty_level,
      target_audience: form.target_audience
    })

    // ✅ 适配后端返回结构
    if (res.data.success) {
      result.value = res.data.data
    } else {
      error.value = '生成失败：' + res.data.detail
    }
  } catch (err) {
    console.error('接口错误：', err)
    error.value = err.response?.data?.detail || '请求失败，请检查后端是否启动'
  } finally {
    loading.value = false
  }
}

// 清空
const handleClear = () => {
  form.course_name = ''
  form.course_description = ''
  form.difficulty_level = ''
  form.target_audience = ''
  result.value = null
  error.value = null
}

// 复制
const handleCopy = async () => {
  if (!result.value) return
  const contentEl = document.getElementById('resultContent')
  await navigator.clipboard.writeText(contentEl.innerText)
  copySuccess.value = true
  setTimeout(() => (copySuccess.value = false), 2000)
}
</script>

<style scoped>
/* 自定义样式 */
</style>