<template>
  <section class="mt-8">
    <h2 class="text-base font-semibold text-gray-800 mb-4">上传文本文件</h2>
    <div
      class="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-500 transition-colors cursor-pointer"
      @dragover.prevent
      @drop.prevent="handleDrop"
    >
      <div class="flex items-center justify-center gap-2 mb-2">
        <UploadCloud class="w-6 h-6 text-gray-500" />
        <span class="text-gray-600">拖拽文件或文件夹至此，或者</span>
        <a href="#" class="text-blue-600 hover:underline">选择文件</a>
      </div>
      <p class="text-sm text-gray-500 mt-2">
        已支持 MARKDOWN、PDF、HTM、XLSX、CSV、TXT、HTML、PROPERTIES、XLS、DOCX、VTT、MDX、MD，每批最多 5 个文件，每个文件不超过 15 MB。
      </p>
    </div>
  </section>
</template>

<script setup>
import { UploadCloud } from '@lucide/vue';

// 拖拽释放事件处理（可扩展为实际上传逻辑）
const handleDrop = (e) => {
  console.log('拖拽的文件：', e.dataTransfer.files);
};
</script>