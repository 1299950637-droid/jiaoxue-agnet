<template>
  <div class="flex items-center justify-between px-6 py-4 border-b">
    <!-- 左侧返回+标题 -->
    <div class="flex items-center gap-2">
      <ArrowLeft class="w-5 h-5 text-gray-600" />
      <span class="text-lg font-medium text-gray-800">知识库</span>
    </div>
    <!-- 右侧占位（可扩展） -->
    <div></div>
  </div>
</template>

<script setup>
import { ArrowLeft } from '@lucide/vue';
</script>
