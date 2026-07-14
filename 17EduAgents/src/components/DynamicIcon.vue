<!-- components/DynamicIcon.vue -->
<template>
  <component
    v-if="iconComponent"
    :is="iconComponent"
    v-bind="$attrs"
  />
  <div v-else class="inline-block">
    <AlertCircle v-bind="$attrs" />
  </div>
</template>

<script setup>
import { computed } from 'vue';
import {
  AlertCircle, BookOpen, BrainCircuit, FileCheck, FileText,
  Headset, MessageCircle, Microscope, PenTool, ScanFace, Users,
} from '@lucide/vue';

const icons = {
  AlertCircle, BookOpen, BrainCircuit, FileCheck, FileText,
  Headset, MessageCircle, Microscope, PenTool, ScanFace, Users,
};

// 完全不校验类型，接收任何东西
const props = defineProps(['name']);

const iconComponent = computed(() => {
  // 🔥 最强防御：只有是字符串才处理！否则直接返回 null
  if (typeof props.name !== 'string') {
    return null;
  }

  const name = props.name.trim();
  if (!name) return null;

  try {
    const iconName = name
      .split('-')
      .map(part => part.charAt(0).toUpperCase() + part.slice(1))
      .join('');

    return icons[iconName] || null;
  } catch (e) {
    return null;
  }
});
</script>

<style scoped>
.inline-block {
  display: inline-block;
}
</style>
