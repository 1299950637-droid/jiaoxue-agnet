<template>
  <section class="mt-8">
    <h2 class="text-base font-semibold text-gray-800 mb-4">选择数据源</h2>
    <div class="flex gap-4">
      <!-- 导入已有文本（激活态） -->
      <button class="flex items-center gap-2 px-4 py-2 border-2 border-blue-500 rounded-lg bg-white hover:bg-blue-50 transition-colors">
        <FileText class="w-5 h-5 text-blue-600" />
        <span class="text-gray-700">导入已有文本</span>
      </button>

      <!-- 同步自 Notion 内容 -->
      <button class="flex items-center gap-2 px-4 py-2 border border-gray-200 rounded-lg bg-white hover:bg-gray-50 transition-colors">
        <NotepadText class="w-5 h-5 text-gray-600" />
        <span class="text-gray-700">同步自 Notion 内容</span>
      </button>

      <!-- 同步自 Web 站点 -->
      <button class="flex items-center gap-2 px-4 py-2 border border-gray-200 rounded-lg bg-white hover:bg-gray-50 transition-colors">
        <Globe class="w-5 h-5 text-blue-600" />
        <span class="text-gray-700">同步自 Web 站点</span>
      </button>
    </div>
  </section>
</template>

<script setup>
import { FileText, NotepadText, Globe } from '@lucide/vue';
</script>
