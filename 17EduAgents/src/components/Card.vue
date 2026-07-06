<template>
  <!-- 👇 给整个卡片加上点击跳转 + 鼠标手型 -->
  <div
    class="group relative flex flex-col justify-between rounded-xl border border-gray-200 bg-white p-5 shadow-sm transition-all hover:-translate-y-1 hover:shadow-md cursor-pointer"
    @click="goToPage"  
  >
    <!-- 顶部区域 -->
    <div class="mb-4">
      <!-- 图标与标题行 -->
      <div class="mb-3 flex items-start justify-between">
        <div
          class="flex h-10 w-10 items-center justify-center rounded-lg text-white shadow-sm"
          :class="iconBgClass"
        >
          <DynamicIcon :name="icon" :size="25" stroke-width="3.0" color="white"/>
        </div>
        <span
          class="rounded-md px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wider"
          :class="tagColorClass"
        >
          {{ tag }}
        </span>
      </div>

      <!-- 文本内容 -->
      <h3 class="mb-2 text-base font-bold text-gray-900 group-hover:text-indigo-600 transition-colors">
        {{ title }}
      </h3>
      <p class="line-clamp-2 text-sm leading-relaxed text-gray-500">
        {{ description }}
      </p>
    </div>

    <!-- 底部操作区：点击按钮也跳转 -->
    <div v-if="showAction" class="mt-auto pt-4">
      <button
        @click.stop="goToPage"  
        class="w-full rounded-lg bg-indigo-600 py-2 text-sm font-medium text-white transition-colors hover:bg-indigo-700"
      >
        + 使用模板
      </button>
    </div>
  </div>
</template>

<script setup>
import DynamicIcon from '../components/DynamicIcon.vue';
import { useRouter } from 'vue-router'  // 引入路由

const router = useRouter()

// 接收 props
const props = defineProps({
  title: { type: String, required: true },
  description: { type: String, required: true },
  tag: { type: String, default: 'Workflow' },
  icon: { type: String, required: true },
  iconBgClass: { type: String, default: 'bg-blue-500' },
  tagColorClass: { type: String, default: 'bg-gray-100 text-gray-600' },
  showAction: { type: Boolean, default: false },

  // 👇 新增：跳转地址（从父组件传入）
  redirectUrl: { type: String, default: '' }
});

// 👇 跳转方法
const goToPage = () => {
  if (!props.redirectUrl) return

  // 方案1：Vue 路由跳转（无刷新）
  router.push(props.redirectUrl)

  // 方案2：新开页面跳转（可选）
  // window.open(props.redirectUrl, '_blank')
}
</script>