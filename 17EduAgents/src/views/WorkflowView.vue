<template>
  <main class="min-h-screen bg-gray-50 pb-20">
    <div class="mx-auto max-w-[1400px] px-6 pt-8">
      <!-- 页面标题区：标题+描述+操作按钮+搜索 -->
      <div class="mb-10 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">我的工作流</h1>
          <p class="mt-1 text-gray-500">管理、编辑和发布你的 AI 工作流，高效自动化业务流程。</p>
        </div>
        <div class="flex items-center gap-3 w-full sm:w-auto">
          <!-- 新建工作流按钮 -->
          <button
            class="rounded-full bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 transition-colors flex items-center gap-2"
          >
            <Plus size="16" />
            新建工作流
          </button>
          <!-- 搜索框 -->
          <div class="relative w-full sm:w-64">
            <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" :size="18" />
            <input
              type="text"
              placeholder="搜索工作流..."
              class="w-full rounded-full border border-gray-200 bg-white py-2 pl-10 pr-4 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
            />
          </div>
        </div>
      </div>

      <!-- 分类过滤器 Tabs -->
      <div class="mb-8 flex items-center gap-2 overflow-x-auto pb-2 scrollbar-hide">
        <button
          v-for="cat in categories"
          :key="cat"
          class="whitespace-nowrap rounded-full px-4 py-1.5 text-sm font-medium transition-colors"
          :class="
            currentCategory === cat
              ? 'bg-gray-900 text-white'
              : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-100'
          "
          @click="currentCategory = cat"
        >
          {{ cat }}
        </button>
      </div>

      <!-- 空状态提示 -->
      <div v-if="filteredWorkflows.length === 0" class="text-center py-20">
        <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gray-100 mb-4">
          <Workflow size="24" class="text-gray-400" />
        </div>
        <h3 class="text-lg font-medium text-gray-900 mb-1">暂无工作流</h3>
        <p class="text-gray-500 mb-6">点击「新建工作流」开始创建你的第一个AI工作流吧</p>
        <button
          class="rounded-full bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 transition-colors"
        >
          立即创建
        </button>
      </div>

      <!-- 工作流卡片网格布局 -->
      <div v-else class="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        <AppCard
          v-for="workflow in filteredWorkflows"
          :key="workflow.id"
          :title="workflow.title"
          :description="workflow.description"
          :tag="workflow.tag"
          :icon="workflow.icon"
          :icon-bg-class="workflow.iconBg"
          :tag-color-class="workflow.tagColor"
          :show-action="workflow.showAction"
          @click="handleCardClick(workflow.id)"
        />
      </div>
    </div>
  </main>
</template>

<script setup>
import { ref, computed } from 'vue';
import { Search, Plus, Workflow } from '@lucide/vue';
import AppCard from '../components/Card.vue';

// 当前选中的分类
const currentCategory = ref('所有');
const categories = ['所有', '草稿', '已发布', '模板', '团队共享', '我的收藏'];

// ✅ 全部图标改成字符串（适配 DynamicIcon）
const workflows = [
  {
    id: 1,
    title: '文件翻译工作流',
    description: '自动识别文件类型，批量翻译PDF/Word文档，支持20+语言互译。',
    tag: '已发布',
    icon: 'file-text', // 已改
    iconBg: 'bg-yellow-500',
    tagColor: 'bg-green-50 text-green-600',
    showAction: true,
  },
  {
    id: 2,
    title: '个性化记忆助手',
    description: '内置长期记忆模块，在多轮对话中持续记忆用户偏好和关键信息。',
    tag: '草稿',
    icon: 'brain-circuit', // 已改
    iconBg: 'bg-orange-500',
    tagColor: 'bg-yellow-50 text-yellow-600',
    showAction: true,
  },
  {
    id: 3,
    title: '名片识别工作流',
    description: '上传名片图片自动提取联系人信息，同步至通讯录并生成跟进备注。',
    tag: '已发布',
    icon: 'scan-face', // 已改
    iconBg: 'bg-purple-500',
    tagColor: 'bg-green-50 text-green-600',
    showAction: true,
  },
  {
    id: 4,
    title: '深度调研助手',
    description: '自动全网检索信息，多轮验证可信度，生成结构化调研分析报告。',
    tag: '模板',
    icon: 'microscope', // 已改
    iconBg: 'bg-blue-600',
    tagColor: 'bg-blue-50 text-blue-600',
    showAction: false,
  },
  {
    id: 5,
    title: '技术文档改写',
    description: '将英文技术文档转化为符合中文阅读习惯的专业内容，保留技术术语准确性。',
    tag: '团队共享',
    icon: 'pen-tool', // 已改
    iconBg: 'bg-red-500',
    tagColor: 'bg-purple-50 text-purple-600',
    showAction: true,
  },
  {
    id: 6,
    title: '文档摘要提取',
    description: '自动提取长文档核心要点，生成结构化摘要和待办事项清单。',
    tag: '我的收藏',
    icon: 'file-check', // 已改
    iconBg: 'bg-indigo-500',
    tagColor: 'bg-pink-50 text-pink-600',
    showAction: true,
  },
  {
    id: 7,
    title: '智能客服分流',
    description: '识别用户问题意图，自动分流至对应客服组，提升接待效率30%+。',
    tag: '已发布',
    icon: 'headset', // 已改
    iconBg: 'bg-cyan-500',
    tagColor: 'bg-green-50 text-green-600',
    showAction: true,
  },
];

// 根据分类过滤工作流
const filteredWorkflows = computed(() => {
  if (currentCategory.value === '所有') return workflows;
  
  return workflows.filter(workflow => {
    if (workflow.tag === currentCategory.value) return true;
    return workflow.title.includes(currentCategory.value) || false;
  });
});

// 卡片点击事件
const handleCardClick = (id) => {
  console.log('点击工作流卡片：', id);
};
</script>