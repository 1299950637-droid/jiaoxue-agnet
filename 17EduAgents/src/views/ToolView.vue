<template>
  <main class="min-h-screen bg-gray-50 pb-20">
    <div class="mx-auto max-w-[1200px] px-6 pt-8">
      <h1 class="text-3xl font-bold">教学工具箱</h1>
      <p class="mt-2 text-gray-500">这里展示的是当前已经接入后端、可以直接使用的工具。</p>
      <div class="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <router-link v-for="tool in tools" :key="tool.title" :to="tool.to" class="group rounded-2xl border bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:border-indigo-300 hover:shadow-md">
          <div class="text-3xl">{{ tool.icon }}</div>
          <div class="mt-4 flex items-center justify-between"><h2 class="text-lg font-semibold">{{ tool.title }}</h2><span class="rounded-full bg-green-50 px-2 py-1 text-xs text-green-600">已接入</span></div>
          <p class="mt-2 text-sm leading-6 text-gray-500">{{ tool.description }}</p>
          <p class="mt-4 text-sm font-medium text-indigo-600">打开工具 →</p>
        </router-link>
      </div>
    </div>
  </main>
</template>

<script setup>
const tools = [
  { icon: '📄', title: '课程大纲生成', description: '生成章节、教学目标、知识点和课程结构。', to: '/modules/course-outline' },
  { icon: '💬', title: '实时答疑', description: '建立会话并针对学生问题进行连续问答。', to: '/modules/qa' },
  { icon: '🔎', title: '知识点讲解', description: '按学习难度生成讲解、示例和练习建议。', to: '/modules/knowledge-point' },
  { icon: '🖥️', title: '课件制作', description: '生成逐页课件结构和讲解内容。', to: '/modules/ppt-assistant' },
  { icon: '📝', title: '智能出卷', description: '按学科、知识点和题量生成试卷。', to: '/modules/paper-generator' },
  { icon: '✅', title: '作业批改', description: '给出诊断性评分、评语和改进建议。', to: '/modules/grading' },
  { icon: '🎯', title: '课堂互动', description: '生成测验、投票与分组讨论活动。', to: '/modules/classroom' },
  { icon: '📕', title: '错题分析', description: '分析错误原因并给出针对性复习建议。', to: '/modules/mistake-book' }
]
</script>
