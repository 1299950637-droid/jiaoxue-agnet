<template>
  <div class="min-h-screen bg-slate-50 py-8">
    <div class="mx-auto max-w-7xl px-4">
      <header class="mb-8">
        <button @click="$router.back()" class="mb-4 text-sm text-slate-500 hover:text-blue-600">← 返回功能列表</button>
        <div class="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1 class="text-3xl font-bold text-slate-900">AI 教学大纲工作台</h1>
            <p class="mt-2 text-slate-500">LangGraph 多 Agent 分层生成 · 自动存档 · 多格式导出</p>
          </div>
          <div class="rounded-full bg-blue-50 px-4 py-2 text-sm text-blue-700">
            调度器 → 章节 → 小节 → 知识点 → 质量检查
          </div>
        </div>
      </header>

      <div class="grid gap-6 lg:grid-cols-[380px_1fr]">
        <section class="h-fit rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
          <h2 class="mb-5 text-lg font-semibold">个性化课程参数</h2>
          <form class="space-y-4" @submit.prevent="handleGenerate">
            <label class="block text-sm font-medium text-slate-700">
              课程名称
              <input v-model="form.course_name" required minlength="2" class="field" placeholder="例如：Python 编程入门" />
            </label>
            <label class="block text-sm font-medium text-slate-700">
              课程描述
              <textarea v-model="form.course_description" required minlength="2" rows="3" class="field" placeholder="课程目标、主要内容和应用方向"></textarea>
            </label>
            <div class="grid grid-cols-2 gap-3">
              <label class="text-sm font-medium text-slate-700">
                难度
                <select v-model="form.difficulty_level" class="field" required>
                  <option value="入门">入门</option><option value="中级">中级</option>
                  <option value="高级">高级</option><option value="专家">专家</option>
                </select>
              </label>
              <label class="text-sm font-medium text-slate-700">
                总学时
                <input v-model.number="form.total_hours" type="number" min="4" max="1000" class="field" />
              </label>
            </div>
            <label class="block text-sm font-medium text-slate-700">
              目标受众
              <input v-model="form.target_audience" required minlength="2" class="field" placeholder="例如：高职一年级学生" />
            </label>
            <div class="grid grid-cols-2 gap-3">
              <label class="text-sm font-medium text-slate-700">
                章节数量
                <input v-model.number="form.chapter_count" type="number" min="1" max="20" class="field" />
              </label>
              <label class="text-sm font-medium text-slate-700">
                知识点密度
                <select v-model="form.knowledge_density" class="field">
                  <option value="compact">精简</option><option value="standard">标准</option><option value="detailed">详细</option>
                </select>
              </label>
            </div>
            <label class="block text-sm font-medium text-slate-700">
              教学场景
              <select v-model="form.teaching_scenario" class="field">
                <option value="general">常规教学</option><option value="vocational">职业教育</option>
                <option value="postgraduate">考研备考</option><option value="exam">应试强化</option>
                <option value="corporate">企业培训</option>
              </select>
            </label>
            <button :disabled="loading" class="w-full rounded-xl bg-blue-600 py-3 font-medium text-white hover:bg-blue-700 disabled:opacity-60">
              {{ loading ? '多 Agent 协作生成中…' : '生成并自动存档' }}
            </button>
            <button type="button" @click="handleClear" class="w-full rounded-xl bg-slate-100 py-3 text-slate-700 hover:bg-slate-200">清空</button>
          </form>
        </section>

        <section class="min-h-[620px] rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
          <div class="mb-5 flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
            <div>
              <h2 class="text-lg font-semibold">大纲结果</h2>
              <p v-if="result" class="mt-1 text-xs text-slate-500">资源编号 {{ result.outline_id }} · v{{ result.version }}</p>
            </div>
            <div v-if="result" class="flex flex-wrap gap-2">
              <button class="action" @click="handleCopy">{{ copySuccess ? '已复制' : '复制' }}</button>
              <button class="action" @click="saveVersion">保存版本</button>
              <button v-for="format in ['json', 'xlsx', 'docx']" :key="format" class="action" @click="handleExport(format)">
                导出 {{ format.toUpperCase() }}
              </button>
            </div>
          </div>

          <div v-if="loading" class="grid h-96 place-items-center text-blue-600">正在生成章节、小节与知识点，请稍候…</div>
          <div v-else-if="error" class="rounded-xl bg-red-50 p-4 text-red-700">{{ error }}</div>
          <div v-else-if="!result" class="grid h-96 place-items-center text-slate-400">填写左侧参数后生成课程大纲</div>

          <div v-else id="resultContent" class="max-h-[760px] space-y-6 overflow-y-auto pr-2">
            <div v-if="result.is_simulated" class="rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-700">
              当前为{{ result.provider === 'fallback' ? '模型降级' : '本地测试' }}结果
            </div>
            <div class="grid gap-3 sm:grid-cols-3">
              <div class="stat"><span>质量评分</span><strong>{{ result.quality_report?.score ?? '-' }}</strong></div>
              <div class="stat"><span>章节数量</span><strong>{{ result.chapters.length }}</strong></div>
              <div class="stat"><span>总学时</span><strong>{{ result.total_hours }}</strong></div>
            </div>
            <div>
              <h3 class="text-2xl font-bold text-slate-900">{{ result.course_name }}</h3>
              <p class="mt-2 text-slate-600">{{ result.course_description }}</p>
            </div>
            <article v-for="(chapter, chapterIndex) in result.chapters" :key="chapterIndex" class="rounded-xl border border-slate-200">
              <div class="rounded-t-xl bg-blue-50 p-4">
                <h4 class="font-bold text-slate-900">第{{ chapterIndex + 1 }}章 · {{ chapter.name }}</h4>
                <p class="mt-1 text-sm text-slate-600">{{ chapter.description }}（{{ chapter.estimated_hours }} 学时）</p>
              </div>
              <div class="space-y-4 p-4">
                <section v-for="(section, sectionIndex) in chapter.sections" :key="sectionIndex">
                  <h5 class="font-semibold text-blue-700">{{ chapterIndex + 1 }}.{{ sectionIndex + 1 }} {{ section.name }}</h5>
                  <p class="my-1 text-sm text-slate-500">{{ section.description }}</p>
                  <ul class="ml-5 list-disc space-y-1 text-sm text-slate-700">
                    <li v-for="point in section.knowledge_points" :key="point.name">
                      <span class="font-medium">{{ point.name }}</span>
                      <span class="ml-2 text-xs text-slate-400">{{ point.difficulty_level }} · {{ point.estimated_time_minutes }}分钟</span>
                    </li>
                  </ul>
                </section>
              </div>
            </article>
          </div>
        </section>
      </div>

      <section class="mt-6 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <div class="mb-4 flex items-center justify-between">
          <div><h2 class="text-lg font-semibold">课程资源库</h2><p class="text-sm text-slate-500">历史大纲、版本回溯与一键复用</p></div>
          <button class="action" @click="fetchHistory">刷新</button>
        </div>
        <div v-if="!history.length" class="py-8 text-center text-slate-400">暂无历史记录</div>
        <div v-else class="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          <div v-for="item in history" :key="item.outline_id" class="rounded-xl border border-slate-200 p-4">
            <h3 class="font-semibold text-slate-800">{{ item.course_name }}</h3>
            <p class="mt-1 text-xs text-slate-400">v{{ item.version }} · {{ formatTime(item.updated_at) }}</p>
            <div class="mt-3 flex gap-2"><button class="action" @click="loadHistory(item)">查看</button><button class="action" @click="reuseHistory(item)">复用</button></div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import axios from 'axios'

const form = reactive({
  course_name: '', course_description: '', difficulty_level: '入门', target_audience: '',
  total_hours: 32, chapter_count: 5, knowledge_density: 'standard', teaching_scenario: 'general'
})
const loading = ref(false)
const result = ref(null)
const history = ref([])
const error = ref('')
const copySuccess = ref(false)

const unwrap = response => response.data?.data

const fetchHistory = async () => {
  try { history.value = unwrap(await axios.get('/api/v1/outlines')) || [] } catch (err) { console.error(err) }
}

const handleGenerate = async () => {
  loading.value = true; error.value = ''; result.value = null
  try {
    result.value = unwrap(await axios.post('/api/v1/outlines', { ...form }))
    await fetchHistory()
  } catch (err) {
    error.value = err.response?.data?.error?.message || err.message || '生成失败'
  } finally { loading.value = false }
}

const loadHistory = async item => {
  result.value = unwrap(await axios.get(`/api/v1/outlines/${item.outline_id}`))
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const reuseHistory = async item => {
  result.value = unwrap(await axios.post(`/api/v1/outlines/${item.outline_id}/reuse`, {}))
  await fetchHistory()
}

const saveVersion = async () => {
  if (!result.value?.outline_id) return
  result.value = unwrap(await axios.post(`/api/v1/outlines/${result.value.outline_id}/versions`, {
    content: result.value, change_note: '教师前端保存版本'
  }))
  await fetchHistory()
}

const handleExport = async format => {
  if (!result.value?.outline_id) return
  const response = await axios.get(`/api/v1/outlines/${result.value.outline_id}/export`, {
    params: { format, version: result.value.version }, responseType: 'blob'
  })
  const url = URL.createObjectURL(response.data)
  const link = document.createElement('a')
  link.href = url; link.download = `${result.value.course_name}-v${result.value.version}.${format}`; link.click()
  URL.revokeObjectURL(url)
}

const handleCopy = async () => {
  await navigator.clipboard.writeText(document.getElementById('resultContent')?.innerText || '')
  copySuccess.value = true; setTimeout(() => (copySuccess.value = false), 1500)
}

const handleClear = () => {
  Object.assign(form, { course_name: '', course_description: '', difficulty_level: '入门', target_audience: '', total_hours: 32, chapter_count: 5, knowledge_density: 'standard', teaching_scenario: 'general' })
  result.value = null; error.value = ''
}

const formatTime = value => value ? new Date(value).toLocaleString('zh-CN') : '-'
onMounted(fetchHistory)
</script>

<style scoped>
.field { @apply mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-800 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100; }
.action { @apply rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm text-slate-600 hover:border-blue-300 hover:text-blue-600; }
.stat { @apply flex items-center justify-between rounded-xl bg-slate-50 px-4 py-3 text-sm text-slate-500; }
.stat strong { @apply text-lg text-slate-900; }
</style>
