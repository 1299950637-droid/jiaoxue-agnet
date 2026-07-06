<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 py-8">
    <div class="max-w-[1400px] mx-auto px-4 md:px-6 space-y-6">
      <!-- 返回按钮 -->
      <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-indigo-600 transition-colors mb-4 group">
        <svg class="w-5 h-5 mr-1 group-hover:translate-x-[-2px] transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
        </svg>
        返回功能列表
      </button>

      <!-- 头部标题区 -->
      <div class="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h1 class="text-2xl md:text-3xl font-extrabold bg-gradient-to-r from-indigo-700 to-purple-600 bg-clip-text text-transparent">
              <i class="fas fa-file-alt text-indigo-500 mr-2"></i>智能出卷系统
            </h1>
            <p class="text-gray-500 text-sm mt-1">基于AI自动生成高质量试卷，支持多学科、多知识点</p>
          </div>
          <div class="flex items-center gap-2 text-sm text-gray-400">
            <i class="fas fa-lightbulb text-amber-500"></i>
            <span>输入参数即可一键生成专业试卷</span>
          </div>
        </div>
      </div>

      <!-- 主体内容区 -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- 左侧配置面板 -->
        <div class="lg:col-span-1">
          <div class="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 space-y-5">
            <h2 class="font-bold text-gray-800 flex items-center">
              <i class="fas fa-sliders-h text-indigo-500 mr-2"></i> 试卷配置
            </h2>
            
            <!-- 学科选择 -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                <i class="fas fa-book-open mr-1"></i> 学科
              </label>
              <select 
                v-model="subject" 
                class="w-full px-4 py-3 rounded-xl border border-gray-200 focus:ring-2 focus:ring-indigo-200 focus:border-indigo-500 transition-all bg-gray-50 hover:bg-white"
                @change="updateKnowledgePoints"
              >
                <option value="">请选择学科</option>
                <option value="数学">数学</option>
                <option value="语文">语文</option>
                <option value="英语">英语</option>
                <option value="物理">物理</option>
                <option value="化学">化学</option>
                <option value="生物">生物</option>
                <option value="历史">历史</option>
                <option value="地理">地理</option>
                <option value="政治">政治</option>
              </select>
            </div>

            <!-- 知识点选择 -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                <i class="fas fa-tag mr-1"></i> 知识点（多选）
              </label>
              <div v-if="subjectKnowledgePoints.length > 0" class="flex flex-wrap gap-2">
                <button 
                  v-for="kp in subjectKnowledgePoints" 
                  :key="kp"
                  @click="toggleKnowledgePoint(kp)"
                  class="px-3 py-1.5 rounded-full text-xs transition-all"
                  :class="selectedKnowledgePoints.includes(kp) 
                    ? 'bg-indigo-600 text-white' 
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'"
                >
                  {{ kp }}
                </button>
              </div>
              <div v-else class="text-sm text-gray-400">请先选择学科</div>
            </div>

            <!-- 题目数量 -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                <i class="fas fa-list-ol mr-1"></i> 题目数量
              </label>
              <div class="flex items-center gap-3">
                <input 
                  type="range" 
                  v-model="questionCount" 
                  min="5" 
                  max="50" 
                  step="5"
                  class="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-indigo-600"
                />
                <span class="w-12 text-center font-semibold text-indigo-600 bg-indigo-50 px-3 py-1 rounded-lg">
                  {{ questionCount }}
                </span>
              </div>
              <div class="flex justify-between text-xs text-gray-400 mt-1">
                <span>5题</span>
                <span>50题</span>
              </div>
            </div>

            <!-- 考试时长 -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                <i class="fas fa-clock mr-1"></i> 考试时长（分钟）
              </label>
              <div class="flex items-center gap-3">
                <input 
                  type="range" 
                  v-model="duration" 
                  min="30" 
                  max="180" 
                  step="15"
                  class="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-indigo-600"
                />
                <span class="w-16 text-center font-semibold text-indigo-600 bg-indigo-50 px-3 py-1 rounded-lg">
                  {{ duration }}分钟
                </span>
              </div>
              <div class="flex justify-between text-xs text-gray-400 mt-1">
                <span>30分钟</span>
                <span>180分钟</span>
              </div>
            </div>

            <!-- 难度分布 -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                <i class="fas fa-chart-pie mr-1"></i> 难度分布
              </label>
              <div class="space-y-2">
                <div v-for="(label, key) in difficultyLabels" :key="key" class="flex items-center gap-2">
                  <span class="w-10 text-xs text-gray-600">{{ label }}</span>
                  <input 
                    type="range" 
                    :v-model="difficultyDistribution[key]" 
                    min="0" 
                    max="100" 
                    class="flex-1 h-1.5 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-indigo-600"
                  />
                  <span class="w-8 text-xs text-gray-500 text-right">{{ difficultyDistribution[key] }}%</span>
                </div>
              </div>
              <div class="text-xs text-gray-400 mt-2 text-center">
                当前总和: {{ totalDifficultyPercent }}%
              </div>
            </div>

            <!-- 生成按钮 -->
            <button 
              @click="make" 
              :disabled="isGenerating || !subject"
              class="w-full py-3 rounded-xl font-semibold text-white transition-all flex items-center justify-center gap-2"
              :class="isGenerating || !subject
                ? 'bg-gray-300 cursor-not-allowed' 
                : 'bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 shadow-lg hover:shadow-xl hover:scale-[1.02] active:scale-[0.98]'"
            >
              <i v-if="isGenerating" class="fas fa-spinner animate-spin"></i>
              <i v-else class="fas fa-magic"></i>
              {{ isGenerating ? '正在生成...' : '生成试卷' }}
            </button>

            <!-- 快捷模板 -->
            <div class="border-t pt-4">
              <label class="block text-sm font-medium text-gray-700 mb-2">
                <i class="fas fa-templates mr-1"></i> 快捷模板
              </label>
              <div class="grid grid-cols-2 gap-2">
                <button 
                  v-for="template in templates" 
                  :key="template.name"
                  @click="applyTemplate(template)"
                  class="px-3 py-2 rounded-xl text-xs bg-gray-50 hover:bg-indigo-50 text-gray-600 hover:text-indigo-600 transition-all border border-gray-200 hover:border-indigo-200"
                >
                  {{ template.name }}
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧试卷展示区 -->
        <div class="lg:col-span-2">
          <div class="bg-white rounded-2xl shadow-lg border border-gray-100 h-[calc(100vh-200px)] flex flex-col">
            <!-- 试卷头部 -->
            <div class="bg-gradient-to-r from-indigo-600 to-purple-600 px-6 py-4 rounded-t-2xl">
              <div class="flex items-center justify-between">
                <h2 class="font-bold text-white flex items-center">
                  <i class="fas fa-file-text mr-2"></i> 试卷预览
                </h2>
                <div class="flex items-center gap-3">
                  <span v-if="generatedPaper" class="text-indigo-100 text-sm">
                    共 {{ displayQuestionCount }} 题
                  </span>
                  <button 
                    v-if="generatedPaper"
                    @click="copyPaper"
                    class="px-3 py-1.5 bg-white/20 hover:bg-white/30 rounded-lg text-white text-sm flex items-center gap-1 transition-all"
                  >
                    <i class="fas fa-copy"></i> 复制
                  </button>
                </div>
              </div>
            </div>

            <!-- 试卷内容区 -->
            <div class="flex-1 overflow-auto p-6">
              <!-- 初始状态 -->
              <div v-if="!generatedPaper && !isGenerating" class="h-full flex flex-col items-center justify-center text-gray-400">
                <div class="w-24 h-24 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-full flex items-center justify-center mb-4">
                  <i class="fas fa-file-alt text-4xl text-indigo-400"></i>
                </div>
                <p class="text-lg font-medium text-gray-500">试卷将在这里显示</p>
                <p class="text-sm mt-1">请配置左侧参数并点击生成试卷</p>
              </div>

              <!-- 加载状态 -->
              <div v-if="isGenerating" class="h-full flex flex-col items-center justify-center">
                <div class="relative">
                  <div class="w-16 h-16 border-4 border-indigo-200 rounded-full animate-spin border-t-indigo-600"></div>
                  <div class="absolute inset-0 flex items-center justify-center">
                    <i class="fas fa-brain text-indigo-600"></i>
                  </div>
                </div>
                <p class="mt-4 text-gray-600">AI正在智能分析并生成试卷...</p>
                <div class="mt-2 flex gap-1">
                  <span class="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style="animation-delay: 0ms"></span>
                  <span class="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style="animation-delay: 150ms"></span>
                  <span class="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style="animation-delay: 300ms"></span>
                </div>
              </div>

              <!-- 试卷内容 -->
              <div v-if="generatedPaper" class="prose prose-indigo max-w-none">
                <div class="space-y-6">
                  <!-- 试卷标题 -->
                  <div class="text-center pb-4 border-b border-gray-200">
                    <h3 class="text-xl font-bold text-gray-800">{{ generatedPaper.title }}</h3>
                    <p class="text-sm text-gray-500 mt-1">{{ generatedPaper.subject }} · {{ generatedPaper.difficulty }}</p>
                  </div>

                  <!-- 题目列表 -->
                  <div class="space-y-5">
                    <div 
                      v-for="(question, index) in generatedPaper.questions" 
                      :key="index"
                      class="bg-gray-50 rounded-xl p-4 hover:bg-gray-100 transition-colors"
                    >
                      <div class="flex items-start gap-3">
                        <span class="flex-shrink-0 w-7 h-7 bg-indigo-100 text-indigo-700 rounded-lg flex items-center justify-center font-semibold text-sm">
                          {{ index + 1 }}
                        </span>
                        <div class="flex-1">
                          <div class="flex items-center gap-2 mb-1">
                            <span class="px-2 py-0.5 bg-purple-100 text-purple-700 rounded text-xs">{{ question.type }}</span>
                            <span class="text-xs text-gray-400">分值：{{ question.score }}分</span>
                          </div>
                          <p class="text-gray-800">{{ question.content }}</p>
                          
                          <!-- 选项（选择题） -->
                          <div v-if="question.options && question.options.length > 0" class="mt-3 grid grid-cols-2 gap-2">
                            <div 
                              v-for="(opt, optIndex) in question.options" 
                              :key="optIndex"
                              class="px-3 py-2 bg-white rounded-lg border border-gray-200"
                            >
                              <span class="font-medium text-indigo-600">{{ opt.label || String.fromCharCode(65 + optIndex) }}.</span> {{ opt.content || opt }}
                            </div>
                          </div>
                          <!-- 如果是选择题但没有options字段，尝试其他字段 -->
                          <div v-else-if="(question.type === 'choice' || question.type === 'multiple') && !question.options" class="mt-3 text-sm text-gray-500">
                            <span>选项数据字段名可能不匹配，请检查后端返回结构</span>
                          </div>

                          <!-- 参考答案 -->
                          <div class="mt-3 pt-3 border-t border-gray-200">
                            <div class="flex items-center gap-2 text-sm">
                              <span class="font-medium text-gray-600">参考答案：</span>
                              <span class="text-indigo-600">{{ question.answer }}</span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- 试卷结尾 -->
                  <div class="pt-4 border-t border-gray-200 text-center text-sm text-gray-400">
                    <p>--- 试卷结束 ---</p>
                    <p class="mt-1">Generated by AI 智能出卷系统</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

// 后端API基础地址
const API_BASE = 'http://localhost:8003/api/exam'

// 响应式数据
const subject = ref('')
const questionCount = ref(20)
const duration = ref(60)
const selectedKnowledgePoints = ref([])
const difficultyDistribution = ref({
  easy: 30,
  medium: 50,
  hard: 20
})
const isGenerating = ref(false)
const generatedPaper = ref(null)
const paperStats = ref(null)

// 难度标签
const difficultyLabels = {
  easy: '简单',
  medium: '中等',
  hard: '困难'
}

// 各学科知识点
const knowledgePointsMap = {
  '数学': ['函数', '三角函数', '数列', '立体几何', '解析几何', '概率统计', '导数', '不等式'],
  '语文': ['古诗词', '文言文', '现代文阅读', '作文', '修辞手法', '文学常识', '病句辨析'],
  '英语': ['语法', '词汇', '阅读理解', '完形填空', '写作', '听力', '翻译'],
  '物理': ['力学', '电磁学', '热学', '光学', '原子物理', '机械波', '动量'],
  '化学': ['有机化学', '无机化学', '化学反应原理', '元素周期律', '化学平衡', '电化学'],
  '生物': ['细胞生物学', '遗传学', '生态学', '分子生物学', '生理学', '生物进化'],
  '历史': ['中国古代史', '中国近现代史', '世界史', '史学理论', '史料分析'],
  '地理': ['自然地理', '人文地理', '区域地理', '地理信息技术', '环境保护'],
  '政治': ['经济生活', '政治生活', '文化生活', '哲学', '时事政治']
}

// 当前学科知识点
const subjectKnowledgePoints = computed(() => {
  return knowledgePointsMap[subject.value] || []
})

// 难度分布总和
const totalDifficultyPercent = computed(() => {
  return difficultyDistribution.value.easy + 
         difficultyDistribution.value.medium + 
         difficultyDistribution.value.hard
})

// 快捷模板
const templates = [
  { name: '期中基础卷', subject: '数学', questionCount: 15, duration: 90, difficultyDistribution: { easy: 50, medium: 40, hard: 10 } },
  { name: '期末提升卷', subject: '数学', questionCount: 25, duration: 120, difficultyDistribution: { easy: 30, medium: 50, hard: 20 } },
  { name: '竞赛冲刺卷', subject: '物理', questionCount: 20, duration: 120, difficultyDistribution: { easy: 10, medium: 40, hard: 50 } },
  { name: '随堂小测', subject: '语文', questionCount: 10, duration: 30, difficultyDistribution: { easy: 60, medium: 30, hard: 10 } }
]

// 计算显示的题目数量
const displayQuestionCount = computed(() => {
  return generatedPaper.value?.questions?.length || 0
})

// API请求封装
const apiRequest = async (url, method = 'GET', data = null) => {
  try {
    const options = {
      method,
      headers: {
        'Content-Type': 'application/json',
      },
    }
    if (data) {
      options.body = JSON.stringify(data)
    }
    const response = await fetch(url, options)
    const result = await response.json()
    if (!result.success) {
      throw new Error(result.data?.error || '请求失败')
    }
    return result.data
  } catch (error) {
    console.error('API请求失败:', error)
    throw error
  }
}

// 更新知识点列表
const updateKnowledgePoints = () => {
  selectedKnowledgePoints.value = []
}

// 切换知识点选择
const toggleKnowledgePoint = (kp) => {
  const index = selectedKnowledgePoints.value.indexOf(kp)
  if (index > -1) {
    selectedKnowledgePoints.value.splice(index, 1)
  } else {
    selectedKnowledgePoints.value.push(kp)
  }
}

// 应用模板
const applyTemplate = (template) => {
  subject.value = template.subject
  questionCount.value = template.questionCount
  duration.value = template.duration
  difficultyDistribution.value = { ...template.difficultyDistribution }
  selectedKnowledgePoints.value = []
}

// 生成试卷
const make = async () => {
  if (!subject.value) {
    alert('请选择学科')
    return
  }
  
  isGenerating.value = true
  generatedPaper.value = null
  paperStats.value = null
  
  try {
    // 构建请求参数 - 确保所有字段都符合后端要求
    const requestData = {
      subject: subject.value,
      knowledge_points: selectedKnowledgePoints.value.length > 0 ? selectedKnowledgePoints.value : [],
      question_count: parseInt(questionCount.value),
      duration: parseInt(duration.value),
      difficulty_distribution: totalDifficultyPercent.value === 100 ? difficultyDistribution.value : undefined
    }
    
    // 调用后端API生成试卷
    const result = await apiRequest(`${API_BASE}/generate`, 'POST', requestData)
    
    // 设置生成的试卷数据 - 后端返回的数据结构是 { analysis, exam: {...} }
    generatedPaper.value = result.exam || result
    
    // 调试：查看选择题的数据结构
    if (result.exam?.questions) {
      const choiceQuestion = result.exam.questions.find(q => q.type === 'choice' || q.type === 'multiple')
      if (choiceQuestion) {
        console.log('选择题数据结构:', choiceQuestion)
        console.log('选择题的所有字段:', Object.keys(choiceQuestion))
        console.log('options字段:', choiceQuestion.options)
      }
    }
    
    // 获取试卷统计信息
    if (result) {
      try {
        const stats = await apiRequest(`${API_BASE}/stats`, 'POST', { exam_data: result })
        paperStats.value = stats
      } catch (statsError) {
        console.error('获取统计信息失败:', statsError)
      }
    }
    
  } catch (error) {
    console.error('生成试卷失败:', error)
    generatedPaper.value = {
      title: `${subject.value}试卷`,
      subject: subject.value,
      questions: [{
        type: '简答',
        score: 10,
        content: '生成试卷失败，请重试',
        answer: '-'
      }]
    }
  } finally {
    isGenerating.value = false
  }
}

// 复制试卷
const copyPaper = async () => {
  if (!generatedPaper.value) return
  
  let text = `${generatedPaper.value.title || `${subject.value}试卷`}\n`
  text += `学科：${generatedPaper.value.subject || subject.value}\n`
  text += `时长：${duration.value}分钟\n\n`
  
  if (generatedPaper.value.questions) {
    generatedPaper.value.questions.forEach((q, i) => {
      text += `${i + 1}. [${q.type || '未知题型'} ${q.score || 10}分] ${q.content}\n`
      if (q.options) {
        q.options.forEach(opt => {
          text += `  ${opt.label}. ${opt.content}\n`
        })
      }
      text += `  答案：${q.answer || '-'}\n\n`
    })
  }
  
  try {
    await navigator.clipboard.writeText(text)
    alert('试卷已复制到剪贴板')
  } catch (error) {
    console.error('复制失败:', error)
    alert('复制失败，请手动复制')
  }
}
</script>

<style scoped>
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.prose :deep(div) {
  animation: fadeIn 0.3s ease;
}

input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #4f46e5;
  cursor: pointer;
  box-shadow: 0 2px 6px rgba(79, 70, 229, 0.3);
}

input[type="range"]::-moz-range-thumb {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #4f46e5;
  cursor: pointer;
  border: none;
  box-shadow: 0 2px 6px rgba(79, 70, 229, 0.3);
}
</style>
