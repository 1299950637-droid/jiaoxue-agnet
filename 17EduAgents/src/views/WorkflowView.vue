<template>
  <main class="min-h-screen bg-gray-50 pb-20">
    <div class="mx-auto max-w-[1200px] px-6 pt-8">
      <h1 class="text-3xl font-bold">教学工作室</h1>
      <p class="mt-2 text-gray-500">把已接通的教学能力按常见教学流程组合使用。</p>
      <div class="mt-8 grid gap-6 md:grid-cols-3">
        <article v-for="flow in workflows" :key="flow.title" class="flex flex-col rounded-2xl border bg-white p-6 shadow-sm">
          <div class="text-3xl">{{ flow.icon }}</div>
          <h2 class="mt-4 text-xl font-semibold">{{ flow.title }}</h2>
          <p class="mt-2 flex-1 text-sm leading-6 text-gray-500">{{ flow.description }}</p>
          <ol class="my-5 space-y-2 text-sm text-gray-700">
            <li v-for="(step, index) in flow.steps" :key="step.label" class="flex items-center gap-2">
              <span class="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 text-xs text-indigo-600">{{ index + 1 }}</span>
              {{ step.label }}
            </li>
          </ol>
          <button class="rounded-lg bg-indigo-600 py-2.5 text-white hover:bg-indigo-700" @click="start(flow)">开始此流程</button>
        </article>
      </div>
      <div v-if="active" class="mt-8 rounded-2xl border bg-white p-6 shadow-sm">
        <div class="flex items-center justify-between"><div><h2 class="text-xl font-semibold">{{ active.title }}</h2><p class="mt-1 text-sm text-gray-500">按顺序完成下面步骤，完成后可继续下一项。</p></div><button class="text-sm text-gray-500" @click="active = null">关闭</button></div>
        <div class="mt-5 flex flex-wrap gap-3">
          <button v-for="(step, index) in active.steps" :key="step.label" class="rounded-lg border px-4 py-3 text-left hover:border-indigo-400 hover:bg-indigo-50" @click="$router.push(step.to)">
            <span class="mr-2 text-indigo-600">{{ index + 1 }}.</span>{{ step.label }}
          </button>
        </div>
      </div>
    </div>
  </main>
</template>

<script setup>
import { ref } from 'vue'

const active = ref(null)
const workflows = [
  { icon: '🧑‍🏫', title: '课前备课流程', description: '从课程框架到课件与课堂活动，依次完成一套备课材料。', steps: [
    { label: '生成课程大纲', to: '/modules/course-outline' }, { label: '制作课件结构', to: '/modules/ppt-assistant' }, { label: '设计课堂互动', to: '/modules/classroom' }
  ]},
  { icon: '📚', title: '学生学习流程', description: '根据学习目标安排计划，辅导疑难问题，并对错题进行诊断。', steps: [
    { label: '制定学习规划', to: '/modules/prep' }, { label: '专业辅导', to: '/modules/tutoring' }, { label: '错题分析', to: '/modules/mistake-book' }
  ]},
  { icon: '✅', title: '课后评价流程', description: '生成练习试卷、批改作业并针对错误提出改进建议。', steps: [
    { label: '智能出卷', to: '/modules/paper-generator' }, { label: '作业批改', to: '/modules/grading' }, { label: '错题分析', to: '/modules/mistake-book' }
  ]}
]
const start = flow => { active.value = flow }
</script>
