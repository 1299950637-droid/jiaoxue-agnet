<template>
  <div class="min-h-screen bg-slate-50 py-8">
    <main class="mx-auto max-w-[1200px] space-y-6 px-4 md:px-6">
      <button class="flex items-center gap-1 text-sm text-slate-500 hover:text-slate-800" @click="$router.back()">
        <span aria-hidden="true">←</span> 返回功能列表
      </button>

      <section class="flex flex-col gap-2 md:flex-row md:items-end md:justify-between">
        <div>
          <p class="text-sm font-semibold text-indigo-600">AI STUDY PLANNER</p>
          <h1 class="mt-1 text-3xl font-bold text-slate-900">个性学习规划</h1>
          <p class="mt-2 text-slate-500">围绕你的目标和薄弱点，生成可执行、可跟踪的每日学习安排。</p>
        </div>
        <span v-if="plan" class="w-fit rounded-full bg-emerald-50 px-3 py-1.5 text-sm font-medium text-emerald-700">
          {{ statusText }}
        </span>
      </section>

      <section class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-6">
        <div class="grid grid-cols-1 gap-4 md:grid-cols-2">
          <label class="space-y-1.5 text-sm font-medium text-slate-700">
            <span>学习目标 / 学科</span>
            <input v-model.trim="form.subject" class="field" placeholder="例如：高三数学 · 函数与导数专题" />
          </label>
          <label class="space-y-1.5 text-sm font-medium text-slate-700">
            <span>计划周期</span>
            <div class="relative">
              <input v-model.number="form.totalDays" class="field pr-12" type="number" min="1" max="365" />
              <span class="absolute right-4 top-3.5 text-sm text-slate-400">天</span>
            </div>
          </label>
          <label class="space-y-1.5 text-sm font-medium text-slate-700 md:col-span-2">
            <span>薄弱知识点 <span class="font-normal text-slate-400">（用逗号分隔）</span></span>
            <input v-model="form.weakPoints" class="field" placeholder="例如：立体几何，导数，三角函数" />
          </label>
        </div>
        <button class="primary-button mt-5 w-full md:w-auto md:min-w-52" :disabled="loading" @click="createLearningPlan">
          {{ loading ? '通义千问正在规划…' : plan ? '重新生成计划' : '生成学习计划' }}
        </button>
      </section>

      <div v-if="errorMessage" class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
        {{ errorMessage }}
      </div>
      <div v-if="notice" class="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700">
        {{ notice }}
      </div>

      <section v-if="reflection" class="overflow-hidden rounded-2xl border shadow-sm" :class="reflection.plan_changes.length ? 'border-amber-200 bg-amber-50/40' : 'border-indigo-200 bg-white'">
        <div class="flex flex-col gap-3 border-b border-black/5 px-5 py-4 md:flex-row md:items-center md:justify-between">
          <div>
            <p class="text-xs font-bold tracking-wider text-indigo-600">REFLECTOR · AI 学习复盘</p>
            <h2 class="mt-1 text-lg font-bold text-slate-900">{{ reflection.summary }}</h2>
          </div>
          <span class="w-fit rounded-full px-3 py-1 text-xs font-semibold" :class="reflection.plan_changes.length ? 'bg-amber-100 text-amber-800' : 'bg-indigo-50 text-indigo-700'">
            {{ reflection.plan_changes.length ? `计划已升级至 V${reflection.new_version}` : '继续观察学习趋势' }}
          </span>
        </div>
        <div class="grid gap-5 px-5 py-4 md:grid-cols-2">
          <div>
            <h3 class="text-sm font-semibold text-slate-700">判断依据</h3>
            <ul class="mt-2 space-y-2 text-sm text-slate-600">
              <li v-for="item in reflection.evidence" :key="item" class="flex gap-2"><span class="text-indigo-500">●</span>{{ item }}</li>
            </ul>
          </div>
          <div>
            <h3 class="text-sm font-semibold text-slate-700">计划调整</h3>
            <ul v-if="reflection.plan_changes.length" class="mt-2 space-y-2 text-sm text-amber-800">
              <li v-for="item in reflection.plan_changes" :key="item" class="flex gap-2"><span>↳</span>{{ item }}</li>
            </ul>
            <p v-else class="mt-2 text-sm text-slate-500">本次没有修改后续计划，继续积累真实学习数据。</p>
          </div>
        </div>
      </section>

      <section v-if="loading && !plan" class="rounded-2xl border border-slate-200 bg-white p-12 text-center shadow-sm">
        <div class="mx-auto h-8 w-8 animate-spin rounded-full border-4 border-indigo-100 border-t-indigo-600"></div>
        <p class="mt-4 font-medium text-slate-700">正在设计你的学习路径</p>
        <p class="mt-1 text-sm text-slate-400">通义千问正在拆分知识点和每日任务，请稍候</p>
      </section>

      <template v-if="plan">
        <section class="grid grid-cols-2 gap-3 md:grid-cols-4">
          <article class="metric-card">
            <span class="metric-label">计划周期</span><strong>{{ plan.original_total_days }} 天</strong>
          </article>
          <article class="metric-card">
            <span class="metric-label">已完成</span><strong>{{ completedDays }} 天</strong>
          </article>
          <article class="metric-card">
            <span class="metric-label">学习任务</span><strong>{{ taskCount }} 项</strong>
          </article>
          <article class="metric-card">
            <span class="metric-label">计划版本</span><strong>V{{ plan.plan_version }}</strong>
          </article>
        </section>

        <section v-if="plan.phases?.length" class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-6">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-xs font-bold tracking-wider text-indigo-600">PLANNER · AI 规划路径</p>
              <h2 class="mt-1 text-lg font-bold text-slate-900">规划器如何拆分这段学习</h2>
            </div>
          </div>
          <div class="mt-4 grid gap-3 md:grid-cols-3">
            <div v-for="(phase, index) in plan.phases" :key="`${phase.name}-${index}`" class="rounded-xl bg-slate-50 p-4">
              <span class="text-xs font-semibold text-indigo-500">阶段 {{ index + 1 }}</span>
              <h3 class="mt-1 font-bold text-slate-800">{{ phase.name }}</h3>
              <p class="mt-1 text-sm text-slate-500">安排 {{ phase.days }} 天</p>
            </div>
          </div>
          <p class="mt-4 text-sm text-slate-500">规划依据：学习目标“{{ form.subject }}”及薄弱知识点 {{ parseWeakPoints().join('、') || '暂无' }}。</p>
        </section>

        <section class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-6">
          <div class="flex items-center justify-between gap-4">
            <div>
              <h2 class="text-lg font-bold text-slate-900">学习进度</h2>
              <p class="mt-1 text-sm text-slate-500">{{ progressDescription }}</p>
            </div>
            <strong class="text-2xl text-indigo-600">{{ progressPercent }}%</strong>
          </div>
          <div class="mt-4 h-2.5 overflow-hidden rounded-full bg-slate-100">
            <div class="h-full rounded-full bg-indigo-600 transition-all duration-500" :style="{ width: `${progressPercent}%` }"></div>
          </div>

          <div v-if="!isCompleted" class="mt-6 rounded-xl border border-indigo-100 bg-indigo-50/60 p-4">
            <h3 class="font-semibold text-slate-800">完成今日学习后，记录真实表现</h3>
            <div class="mt-3 grid grid-cols-1 gap-3 md:grid-cols-[1fr_1fr_auto] md:items-end">
              <label class="space-y-1 text-sm text-slate-600">
                <span>掌握正确率：{{ feedback.accuracy }}%</span>
                <input v-model.number="feedback.accuracy" class="w-full accent-indigo-600" type="range" min="0" max="100" step="5" />
              </label>
              <label class="space-y-1 text-sm text-slate-600">
                <span>实际用时</span>
                <select v-model.number="feedback.timeRatio" class="field py-2.5">
                  <option :value="0.75">比预计少约 25%</option>
                  <option :value="1">与预计基本一致</option>
                  <option :value="1.25">比预计多约 25%</option>
                  <option :value="1.5">比预计多约 50%</option>
                  <option :value="2">超过预计一倍</option>
                </select>
              </label>
              <button class="success-button" :disabled="loading" @click="executeDailyTask">
                {{ loading ? '提交中…' : `完成第 ${nextDayNumber} 天` }}
              </button>
            </div>
          </div>
        </section>

        <section>
          <div class="mb-4 flex items-end justify-between">
            <div>
              <h2 class="text-xl font-bold text-slate-900">每日学习安排</h2>
              <p class="mt-1 text-sm text-slate-500">每项任务都包含预计用时、学习类型和关联知识点。</p>
            </div>
          </div>

          <div class="space-y-4">
            <article
              v-for="day in plan.days"
              :key="day.day_index"
              class="overflow-hidden rounded-2xl border bg-white shadow-sm"
              :class="day.status === 'completed' ? 'border-emerald-200' : day.day_index === nextDayNumber ? 'border-indigo-300 ring-2 ring-indigo-50' : 'border-slate-200'"
            >
              <header class="flex flex-col gap-3 border-b border-slate-100 px-5 py-4 md:flex-row md:items-center md:justify-between">
                <div class="flex items-start gap-3">
                  <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl font-bold" :class="day.status === 'completed' ? 'bg-emerald-100 text-emerald-700' : 'bg-indigo-50 text-indigo-700'">
                    {{ day.status === 'completed' ? '✓' : day.day_index }}
                  </span>
                  <div>
                    <h3 class="font-bold text-slate-900">第 {{ day.day_index }} 天 · {{ day.daily_goal }}</h3>
                    <p class="mt-1 text-xs text-slate-400">{{ formatDate(day.date) }} · {{ day.tasks.length }} 项任务 · 约 {{ dayMinutes(day) }} 分钟</p>
                  </div>
                </div>
                <span class="day-badge" :class="day.status === 'completed' ? 'bg-emerald-50 text-emerald-700' : day.day_index === nextDayNumber ? 'bg-indigo-50 text-indigo-700' : 'bg-slate-100 text-slate-500'">
                  {{ day.status === 'completed' ? '已完成' : day.day_index === nextDayNumber ? '今日计划' : '待开始' }}
                </span>
              </header>

              <div class="divide-y divide-slate-100 px-5">
                <div v-for="task in day.tasks" :key="task.task_id" class="grid gap-3 py-4 md:grid-cols-[1fr_auto] md:items-center">
                  <div>
                    <div class="flex flex-wrap items-center gap-2">
                      <span class="task-type" :class="taskTypeClass(task.task_type)">{{ taskTypeText(task.task_type) }}</span>
                      <span v-if="task.task_id.startsWith('replan_')" class="rounded-md bg-amber-100 px-2 py-1 text-xs font-semibold text-amber-800">AI 动态调整</span>
                      <h4 class="font-medium text-slate-800">{{ task.description }}</h4>
                    </div>
                    <p v-if="task.knowledge_nodes?.length" class="mt-2 text-xs text-slate-400">
                      关联知识点：{{ task.knowledge_nodes.join(' · ') }}
                    </p>
                  </div>
                  <div class="text-sm text-slate-500 md:text-right">
                    <p>预计 {{ task.estimated_minutes }} 分钟</p>
                    <p v-if="task.completed" class="mt-1 text-emerald-600">正确率 {{ Math.round((task.accuracy || 0) * 100) }}%</p>
                  </div>
                </div>
              </div>
            </article>
          </div>
        </section>
      </template>
    </main>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import learningPlanApi from '../api/plan.js'

const form = ref({ subject: '', totalDays: 7, weakPoints: '' })
const feedback = ref({ accuracy: 85, timeRatio: 1 })
const threadId = ref('')
const plan = ref(null)
const status = ref(null)
const loading = ref(false)
const errorMessage = ref('')
const notice = ref('')
const reflection = ref(null)

const completedDays = computed(() => plan.value?.days.filter(day => day.status === 'completed').length || 0)
const taskCount = computed(() => plan.value?.days.reduce((sum, day) => sum + day.tasks.length, 0) || 0)
const nextDayNumber = computed(() => Math.min((plan.value?.current_day_index || 0) + 1, plan.value?.original_total_days || 1))
const isCompleted = computed(() => status.value?.status === 'completed' || completedDays.value >= (plan.value?.original_total_days || Infinity))
const progressPercent = computed(() => plan.value ? Math.round((completedDays.value / plan.value.original_total_days) * 100) : 0)
const statusText = computed(() => isCompleted.value ? '计划已完成' : `正在进行 · 第 ${nextDayNumber.value} 天`)
const progressDescription = computed(() => isCompleted.value
  ? `你已经完成全部 ${plan.value.original_total_days} 天学习任务。`
  : `已完成 ${completedDays.value} 天，接下来进行第 ${nextDayNumber.value} 天。`)

const parseWeakPoints = () => form.value.weakPoints
  .split(/[,，]/)
  .map(item => item.trim())
  .filter(Boolean)

const apiError = err => err.response?.data?.error?.message || err.response?.data?.detail || err.message || '请求失败，请稍后重试'

const refreshPlan = async () => {
  const [detailRes, statusRes] = await Promise.all([
    learningPlanApi.getFullPlan(threadId.value),
    learningPlanApi.getPlanStatus(threadId.value),
  ])
  plan.value = detailRes.data.data
  status.value = statusRes.data.data
}

const createLearningPlan = async () => {
  errorMessage.value = ''
  notice.value = ''
  if (!form.value.subject) {
    errorMessage.value = '请先填写具体的学习目标或学科。'
    return
  }
  if (!Number.isInteger(form.value.totalDays) || form.value.totalDays < 1 || form.value.totalDays > 365) {
    errorMessage.value = '计划周期请输入 1～365 之间的整数。'
    return
  }

  loading.value = true
  try {
    reflection.value = null
    const res = await learningPlanApi.createPlan({
      total_days: form.value.totalDays,
      subject: form.value.subject,
      weak_points: parseWeakPoints(),
    })
    threadId.value = res.data.data.thread_id
    await refreshPlan()
    notice.value = `已为你生成 ${form.value.totalDays} 天学习计划，请从第 1 天开始。`
  } catch (err) {
    errorMessage.value = apiError(err)
  } finally {
    loading.value = false
  }
}

const executeDailyTask = async () => {
  errorMessage.value = ''
  notice.value = ''
  if (!threadId.value || isCompleted.value) return

  loading.value = true
  try {
    const executingDay = nextDayNumber.value
    const executeRes = await learningPlanApi.executeDailyTasks({
      thread_id: threadId.value,
      accuracy: feedback.value.accuracy / 100,
      actual_time_ratio: feedback.value.timeRatio,
    })
    reflection.value = executeRes.data.data.reflection
    await refreshPlan()
    notice.value = isCompleted.value
      ? '太棒了，你已经完成整个学习计划！'
      : `第 ${executingDay} 天已完成，学习表现已记录。`
  } catch (err) {
    errorMessage.value = apiError(err)
  } finally {
    loading.value = false
  }
}

const dayMinutes = day => day.tasks.reduce((sum, task) => sum + task.estimated_minutes, 0)
const formatDate = value => value ? new Intl.DateTimeFormat('zh-CN', { month: 'long', day: 'numeric', weekday: 'short' }).format(new Date(`${value}T00:00:00`)) : '日期待定'
const taskTypeText = type => ({ new: '新学', review: '复习', exam: '测验' }[type] || type)
const taskTypeClass = type => ({
  new: 'bg-blue-50 text-blue-700',
  review: 'bg-amber-50 text-amber-700',
  exam: 'bg-violet-50 text-violet-700',
}[type] || 'bg-slate-100 text-slate-600')
</script>

<style scoped>
.field { @apply w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-slate-800 outline-none transition placeholder:text-slate-300 focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50; }
.primary-button { @apply rounded-xl bg-indigo-600 px-5 py-3 font-medium text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60; }
.success-button { @apply rounded-xl bg-emerald-600 px-5 py-2.5 font-medium text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-60; }
.metric-card { @apply flex min-h-28 flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm; }
.metric-card strong { @apply text-2xl text-slate-900; }
.metric-label { @apply text-sm text-slate-500; }
.day-badge { @apply w-fit rounded-full px-3 py-1 text-xs font-semibold; }
.task-type { @apply rounded-md px-2 py-1 text-xs font-semibold; }
</style>
