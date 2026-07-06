<template>
  <main class="min-h-screen bg-gray-50 pb-20">
    <div class="mx-auto max-w-[1400px] px-6 pt-8">
      <!-- 页面标题区：标题+描述+操作按钮+搜索 -->
      <div class="mb-10 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">我的工具库</h1>
          <p class="mt-1 text-gray-500">管理、使用和自定义你的 AI 工具，提升工作效率。</p>
        </div>
        <div class="flex items-center gap-3 w-full sm:w-auto">
          <!-- 新建/添加工具按钮 -->
          <button
            class="rounded-full bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 transition-colors flex items-center gap-2"
          >
            <Plus size="16" />
            添加工具
          </button>
          <!-- 搜索框 -->
          <div class="relative w-full sm:w-64">
            <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" :size="18" />
            <input
              type="text"
              placeholder="搜索工具..."
              class="w-full rounded-full border border-gray-200 bg-white py-2 pl-10 pr-4 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
            />
          </div>
        </div>
      </div>

      <!-- 工具分类过滤器 Tabs -->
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
      <div v-if="filteredTools.length === 0" class="text-center py-20">
        <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gray-100 mb-4">
          <Wrench size="24" class="text-gray-400" />
        </div>
        <h3 class="text-lg font-medium text-gray-900 mb-1">暂无工具</h3>
        <p class="text-gray-500 mb-6">点击「添加工具」开始配置你的第一个AI工具吧</p>
        <button
          class="rounded-full bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 transition-colors"
        >
          立即添加
        </button>
      </div>

      <!-- 工具卡片网格布局 -->
      <div v-else class="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        <AppCard
          v-for="tool in filteredTools"
          :key="tool.id"
          :title="tool.title"
          :description="tool.description"
          :tag="tool.tag"
          :icon="tool.icon"
          :icon-bg-class="tool.iconBg"
          :tag-color-class="tool.tagColor"
          :show-action="tool.showAction"
          @click="handleCardClick(tool.id)"
        />
      </div>
    </div>
  </main>
</template>

<script setup>
import { ref, computed } from 'vue';
import { Search, Plus, Wrench } from '@lucide/vue';
import AppCard from '../components/Card.vue';

const currentCategory = ref('所有');
const categories = ['所有', '文本处理', '数据分析', '开发工具', '安全工具', '系统工具', '团队协作'];

// ✅ 所有 icon 全部改成 字符串格式（kebab-case）
const tools = [
  {
    id: 1,
    title: '代码生成助手',
    description: '根据自然语言描述自动生成多语言代码，支持Python/Java/JS等主流语言。',
    tag: '开发工具',
    icon: 'code',
    iconBg: 'bg-cyan-500',
    tagColor: 'bg-blue-50 text-blue-600',
    showAction: true,
  },
  {
    id: 2,
    title: '数据可视化工具',
    description: '上传CSV/Excel文件，自动生成交互式图表，支持柱状图/折线图/饼图等。',
    tag: '数据分析',
    icon: 'bar-chart-3',
    iconBg: 'bg-emerald-500',
    tagColor: 'bg-green-50 text-green-600',
    showAction: true,
  },
  {
    id: 3,
    title: '敏感信息脱敏工具',
    description: '自动识别文本/文件中的手机号、身份证、邮箱等敏感信息并进行脱敏处理。',
    tag: '安全工具',
    icon: 'shield',
    iconBg: 'bg-red-500',
    tagColor: 'bg-red-50 text-red-600',
    showAction: true,
  },
  {
    id: 4,
    title: '批量文本处理',
    description: '批量格式化/清洗/翻译文本，支持正则替换、关键词提取、文本摘要等。',
    tag: '文本处理',
    icon: 'download',
    iconBg: 'bg-purple-500',
    tagColor: 'bg-purple-50 text-purple-600',
    showAction: true,
  },
  {
    id: 5,
    title: '数据库查询助手',
    description: '自然语言转SQL语句，自动优化查询性能，支持MySQL/PostgreSQL等数据库。',
    tag: '数据分析',
    icon: 'database',
    iconBg: 'bg-amber-500',
    tagColor: 'bg-green-50 text-green-600',
    showAction: true,
  },
  {
    id: 6,
    title: '工具参数配置',
    description: '统一管理所有工具的全局参数，支持自定义默认值、权限配置等。',
    tag: '系统工具',
    icon: 'settings',
    iconBg: 'bg-gray-500',
    tagColor: 'bg-gray-50 text-gray-600',
    showAction: false,
  },
  {
    id: 7,
    title: '工具共享中心',
    description: '将自定义工具共享给团队成员，支持权限管控和版本管理。',
    tag: '团队协作',
    icon: 'share-2',
    iconBg: 'bg-indigo-500',
    tagColor: 'bg-indigo-50 text-indigo-600',
    showAction: true,
  },
];

const filteredTools = computed(() => {
  if (currentCategory.value === '所有') return tools;
  return tools.filter(tool => {
    if (tool.tag === currentCategory.value) return true;
    return tool.title.includes(currentCategory.value) || false;
  });
});

const handleCardClick = (id) => {
  console.log('点击工具卡片：', id);
};
</script>