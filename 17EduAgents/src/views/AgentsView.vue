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
import { ref, computed, onMounted} from 'vue';  // onMounted: Vue加载完毕后的执行动作。
// import axios from 'axios';  // 引入模块 // 不直接调用
import { Search, FileText, BrainCircuit, ScanFace, Microscope, MessageCircle, PenTool, FileCheck, Headset, Database } from '@lucide/vue';
import AppCard from '../components/Card.vue';
import {AppsApi} from '@/api/index.js';


const currentCategory = ref('所有');
const categories = ['所有', '教学前', '教学中', '教学后', '其他'];

// 模拟数据源
const apps = ref([]);

const fetchAgentsData = async () =>{     // async function() {    // 老的语法
  // 调用业务（没有异常处理）
  const result = await AppsApi.get_agentapps({}); // 目前没有提交数据。await就是去Promise对象的数据。
  apps.value = result;
  // console.log(result);
  };
fetchAgentsData();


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