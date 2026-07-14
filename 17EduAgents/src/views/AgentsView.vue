<template>
  <main class="min-h-screen bg-gray-50">
    <div class="mx-auto max-w-[1400px] px-8 pt-2">
      <!-- 页面标题区 -->
      <div class="mb-2 w-full">
          <h1 class="text-2xl font-bold text-gray-900 text-center" >教学智能体应用精选</h1>
          <p class="mt-1 text-gray-300 text-center">为您的教学寻找AI解决方案，快速构建工作流。</p>
      </div>
      <div class="flex items-center my-4">
          <div class="flex-1 h-px bg-gray-300"></div>
          <div class="mx-2 text-gray-400">●</div>
          <div class="flex-1 h-px bg-gray-300"></div>
      </div>
      <!-- 分类过滤器 Tabs -->
      <div class="mb-2 flex items-center gap-2 overflow-x-auto pb-2 scrollbar-hide">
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

      <!-- 卡片网格布局 -->
      <p v-if="loading" class="py-16 text-center text-gray-400">正在加载应用...</p>
      <div v-else-if="loadError" class="my-10 rounded-xl border border-red-100 bg-red-50 p-5 text-center text-red-600">
        {{ loadError }}
        <button class="ml-3 underline" @click="fetchAgentsData">重新加载</button>
      </div>
      <div class="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        <AppCard
          v-for="app in filteredApps"
          :key="app.id"
          :title="app.title"
          :description="app.description"
          :tag="app.tag"
          :icon="app.icon"
          :icon-bg-class="app.iconBg"
          :tag-color-class="app.tagColor"
          :show-action="app.showAction"
          :redirect-url="app.redirect_url"

        />
      </div>
    </div>
  </main>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import AppCard from '../components/Card.vue';
import {AppsApi} from '@/api/index.js';


const currentCategory = ref('所有');
const categories = ['所有', '教学前', '教学中', '教学后', '其他'];

const apps = ref([]);
const loading = ref(false);
const loadError = ref('');

const fetchAgentsData = async () =>{     // async function() {    // 老的语法
  loading.value = true;
  loadError.value = '';
  try {
    const response = await AppsApi.get_agentapps({});
    apps.value = response.data || response || [];
  } catch (error) {
    apps.value = [];
    loadError.value = error?.response?.data?.error?.message || '应用列表加载失败，请确认后端已在 8000 端口启动。';
  } finally {
    loading.value = false;
  }
};

onMounted(fetchAgentsData);


const filteredApps = computed(() => {
  const list = apps.value || [];
  // 点击「所有」时，显示全部
  if (currentCategory.value === '所有') {
    return list;
  }
  // 按当前选中的阶段过滤
  return list.filter(app => app.stage === currentCategory.value);
});
</script>
