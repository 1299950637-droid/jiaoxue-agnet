<template>
  <div class="flex items-center justify-center gap-4 py-4">
    <!-- 步骤1（激活态） -->
    <div class="flex items-center gap-2">
      <div class="bg-blue-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm font-bold">
        STEP 1
      </div>
      <span class="text-blue-600 font-medium">选择数据源</span>
    </div>

    <!-- 连接虚线 -->
    <div class="w-12 h-[1px] bg-gray-300"></div>

    <!-- 步骤2（未激活） -->
    <div class="flex items-center gap-2">
      <div class="border border-gray-300 rounded-full w-6 h-6 flex items-center justify-center text-sm text-gray-500">
        2
      </div>
      <span class="text-gray-500">文本分段与清洗</span>
    </div>

    <!-- 连接虚线 -->
    <div class="w-12 h-[1px] bg-gray-300"></div>

    <!-- 步骤3（未激活） -->
    <div class="flex items-center gap-2">
      <div class="border border-gray-300 rounded-full w-6 h-6 flex items-center justify-center text-sm text-gray-500">
        3
      </div>
      <span class="text-gray-500">处理并完成</span>
    </div>
  </div>
</template>

<script setup>
// 无额外逻辑，纯静态展示
</script>
