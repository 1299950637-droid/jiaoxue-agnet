<template>
  <div class="mt-8 flex justify-end gap-4">
    <!-- 下一步按钮（禁用态） -->
    <button class="px-4 py-2 bg-blue-100 text-blue-400 rounded-lg cursor-not-allowed" disabled>
      下一步 →
    </button>
  </div>

  <div class="mt-4">
    <a href="#" class="flex items-center gap-2 text-blue-600 hover:underline">
      <FolderPlus class="w-5 h-5" />
      <span>创建一个空知识库</span>
    </a>
  </div>
</template>

<script setup>
import { FolderPlus } from '@lucide/vue';
</script>
