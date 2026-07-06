<template>
  <div class="min-h-screen bg-white">
    <!-- 顶部导航 -->
    <TopNav />

    <!-- 步骤条 -->
    <StepBar />

    <!-- 主体内容区 -->
    <main class="max-w-4xl mx-auto px-6 pb-12">
      <DataSourceSelector />
      <FileUploader />
      <BottomActions />
    </main>
  </div>
</template>

<script setup>
import TopNav from '../components/knowledgebase/NavTop.vue';
import StepBar from '../components/knowledgebase/StepBar.vue';
import DataSourceSelector from '../components/knowledgebase/DatasourceSelect.vue';
import FileUploader from '../components/knowledgebase/FileUpload.vue';
import BottomActions from '../components/knowledgebase/BottomActions.vue';
</script>
