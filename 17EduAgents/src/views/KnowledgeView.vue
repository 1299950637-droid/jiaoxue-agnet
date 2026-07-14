<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 py-8">
    <div class="max-w-4xl mx-auto px-4 md:px-6">
      <!-- 返回按钮 -->
      <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-indigo-600 transition-colors mb-6 group">
        <svg class="w-5 h-5 mr-1 group-hover:translate-x-[-2px] transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
        </svg>
        返回功能列表
      </button>

      <!-- 头部标题区 -->
      <div class="bg-white rounded-2xl shadow-lg border border-gray-100 p-8 text-center mb-8">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-2xl mb-4">
          <i class="fas fa-book-open text-white text-2xl"></i>
        </div>
        <h1 class="text-2xl md:text-3xl font-extrabold text-gray-800 mb-2">知识点智能讲解</h1>
        <p class="text-gray-500">输入知识点，获取结构化、易懂的详细讲解</p>
      </div>

      <!-- 输入区域 -->
      <div class="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 mb-8">
        <div class="flex flex-col md:flex-row gap-4">
          <input 
            v-model="question" 
            @keyup.enter="explainKnowledge"
            placeholder="输入你想学习的知识点，如：牛顿第二定律、光合作用等" 
            class="flex-1 border border-gray-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-indigo-200 focus:border-indigo-500 transition-all"
          />
          <select 
            v-model="difficulty" 
            class="px-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-200 focus:border-indigo-500"
          >
            <option value="beginner">初级难度</option>
            <option value="intermediate">中级难度</option>
            <option value="advanced">高级难度</option>
          </select>
          <button 
            @click="explainKnowledge" 
            :disabled="loading || !question.trim()"
            class="px-6 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-xl hover:from-indigo-700 hover:to-purple-700 transition-all flex items-center justify-center gap-2 disabled:bg-gray-300 disabled:cursor-not-allowed"
          >
            <i v-if="loading" class="fas fa-spinner animate-spin"></i>
            <i v-else class="fas fa-lightbulb"></i>
            {{ loading ? '讲解中...' : '开始讲解' }}
          </button>
        </div>
      </div>

      <!-- 讲解结果区域 -->
      <div v-if="explanation" class="bg-white rounded-2xl shadow-lg border border-gray-100 overflow-hidden">
        <div class="bg-gradient-to-r from-indigo-600 to-purple-600 px-6 py-4">
          <h2 class="text-lg font-semibold text-white flex items-center">
            <i class="fas fa-graduation-cap mr-2"></i>
            {{ question }}
            <span class="ml-2 px-2 py-0.5 bg-white/20 rounded text-xs">
              {{ difficultyText }}
            </span>
          </h2>
        </div>
        <div class="p-6">
          <div class="prose prose-indigo max-w-none">
            <div v-html="formattedExplanation"></div>
          </div>
        </div>
      </div>

      <!-- 示例知识点 -->
      <div v-if="!explanation" class="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <h3 class="font-semibold text-gray-800 mb-4">热门知识点</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          <button 
            v-for="item in sampleTopics" 
            :key="item"
            @click="selectTopic(item)"
            class="px-4 py-3 bg-gray-50 hover:bg-indigo-50 border border-gray-200 hover:border-indigo-300 rounded-xl text-left transition-all group"
          >
            <div class="flex items-center justify-between">
              <span class="text-gray-700 group-hover:text-indigo-600">{{ item }}</span>
              <i class="fas fa-arrow-right text-gray-400 group-hover:text-indigo-500"></i>
            </div>
          </button>
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="flex justify-center py-12">
        <div class="flex flex-col items-center">
          <div class="w-12 h-12 border-4 border-indigo-200 rounded-full border-t-indigo-600 animate-spin"></div>
          <p class="mt-4 text-gray-500">正在生成知识点讲解...</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const question = ref('')
const difficulty = ref('intermediate')
const explanation = ref('')
const loading = ref(false)

const sampleTopics = [
  '牛顿第二定律',
  '光合作用',
  '勾股定理',
  '一元二次方程',
  '细胞分裂',
  '三角函数',
  '化学反应方程式',
  '概率统计',
  '文言文翻译'
]

const difficultyText = computed(() => {
  const map = {
    'beginner': '初级',
    'intermediate': '中级',
    'advanced': '高级'
  }
  return map[difficulty.value] || '中级'
})

const formattedExplanation = computed(() => {
  if (!explanation.value) return ''
  return explanation.value.replace(/\n/g, '<br>')
})

const selectTopic = (topic) => {
  question.value = topic
}

const explainKnowledge = async () => {
  if (!question.value.trim()) return
  
  loading.value = true

  try {
    const createResponse = await fetch('/api/explainer/create', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ difficulty: difficulty.value })
    })
    const created = await createResponse.json()
    if (!createResponse.ok || !created.success) {
      throw new Error(created.error?.message || '创建讲解会话失败')
    }

    const explainResponse = await fetch('/api/explainer/explain', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: created.data.session_id,
        question: question.value.trim(),
        difficulty: difficulty.value
      })
    })
    const explained = await explainResponse.json()
    if (!explainResponse.ok || !explained.success) {
      throw new Error(explained.error?.message || '知识点讲解失败')
    }
    explanation.value = explained.data.explanation
  } catch (error) {
    explanation.value = `讲解失败：${error.message}`
  } finally {
    loading.value = false
  }
  return
  
  // 模拟后端响应
  await new Promise(resolve => setTimeout(resolve, 1500))
  
  // 示例讲解内容
  const explanations = {
    '牛顿第二定律': `## 牛顿第二定律

### 定义
牛顿第二定律描述了力、质量和加速度之间的关系：**F = ma**

### 公式解析
- **F**：作用力（单位：牛顿，N）
- **m**：物体质量（单位：千克，kg）
- **a**：加速度（单位：米/秒²，m/s²）

### 核心概念
1. **力是产生加速度的原因**：只有受到合外力作用，物体才会产生加速度
2. **加速度与力成正比**：力越大，加速度越大
3. **加速度与质量成反比**：质量越大，加速度越小

### 实际应用
- 汽车加速时需要更大的发动机推力
- 质量大的物体更难推动
- 火箭发射需要巨大的推力克服重力

### 例题
一个质量为2kg的物体，受到10N的力，求加速度？

解：a = F/m = 10N / 2kg = 5 m/s²`,
    
    '光合作用': `## 光合作用

### 定义
光合作用是绿色植物利用光能将二氧化碳和水转化为有机物并释放氧气的过程。

### 反应式
6CO₂ + 6H₂O + 光能 → C₆H₁₂O₆ + 6O₂

### 过程
1. **光反应阶段**：在类囊体膜上进行，将光能转化为化学能
2. **暗反应阶段**：在叶绿体基质中进行，固定二氧化碳生成糖类

### 意义
- 为地球上几乎所有生物提供能量
- 维持大气中氧气和二氧化碳的平衡
- 是食物链的基础`,
    
    '勾股定理': `## 勾股定理

### 定义
在直角三角形中，两条直角边的平方和等于斜边的平方：**a² + b² = c²**

### 公式解析
- **a**、**b**：直角边
- **c**：斜边

### 应用场景
- 计算直角三角形的边长
- 距离测量
- 建筑设计中的角度计算

### 例题
已知直角三角形两条直角边分别为3和4，求斜边长度？

解：c = √(3² + 4²) = √(9 + 16) = √25 = 5`,
    
    '默认': `## 知识点讲解

### 概述
${question.value}是一个重要的知识点，涉及多个方面的内容。

### 核心概念
1. **基础定义**：${question.value}的基本概念和定义
2. **核心原理**：相关的理论和原理
3. **实际应用**：在现实生活中的应用场景

### 学习建议
1. 理解基本概念
2. 掌握核心公式和定理
3. 通过例题加深理解
4. 联系实际应用场景

### 扩展阅读
建议参考相关教材和学术资料，深入学习${question.value}的更多内容。`
  }
  
  explanation.value = explanations[question.value] || explanations['默认']
  loading.value = false
}
</script>

<style scoped>
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.explanation {
  animation: fadeIn 0.3s ease;
}
</style>
