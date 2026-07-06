<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-[1600px] mx-auto px-4 md:px-6 py-6 space-y-6">
      <!-- 头部（添加返回按钮） -->
      <header class="mb-6">
        <button @click="$router.back()" class="flex items-center text-gray-600 hover:text-gray-800 mb-4">
          <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          返回功能列表
        </button>
        
        <!-- 原有头部标题与教师入口 -->
        <div class="flex flex-wrap justify-between items-center gap-3">
          <div>
            <h1 class="text-2xl font-extrabold bg-gradient-to-r from-indigo-700 to-cyan-600 bg-clip-text text-transparent">
              <i class="fas fa-database text-indigo-500 mr-2"></i>实时答疑智能体 · 知识库驱动
            </h1>
            <p class="text-gray-500 text-sm">支持上传数据库文件（JSON/CSV）| 智能检索 | 人工转接</p>
          </div>
          <button 
            @click="openTeacherPanel"
            class="bg-gray-200 hover:bg-gray-300 px-4 py-2 rounded-xl text-sm font-medium"
          >
            <i class="fas fa-user-graduate"></i> 教师入口
          </button>
        </div>
      </header>

      <!-- 主体内容 -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <!-- 教师配置面板 -->
        <div 
          id="teacherConfigPanel" 
          class="lg:col-span-4 space-y-5"
          :class="{ 'teacher-config': !isTeacherPanelShow }"
        >
          <div class="bg-white rounded-2xl shadow-md border p-5">
            <div class="flex justify-between items-center mb-2">
              <h2 class="font-bold text-gray-800">
                <i class="fas fa-sliders-h text-indigo-500"></i> 教师配置 · 数据库管理
              </h2>
              <button 
                @click="closeTeacherPanel"
                class="text-gray-400 hover:text-gray-600"
              >
                <i class="fas fa-times"></i>
              </button>
            </div>
            <div class="mt-2 space-y-5">
              <!-- 上传知识库文件 -->
              <div>
                <label class="block text-sm font-semibold text-gray-700">
                  <i class="fas fa-upload"></i> 上传知识库文件
                </label>
                <div class="mt-1 flex items-center gap-2">
                  <input 
                    type="file" 
                    id="dbFileInput" 
                    accept=".json,.csv" 
                    class="hidden"
                    ref="dbFileInput"
                    @change="handleFileUpload"
                  >
                  <button 
                    @click="triggerFileInput"
                    class="bg-indigo-100 text-indigo-700 px-3 py-2 rounded-xl text-sm border"
                  >
                    <i class="fas fa-cloud-upload-alt"></i> 选择文件
                  </button>
                  <span id="fileStatus" class="text-xs text-gray-400">{{ fileStatusText }}</span>
                </div>
                <p class="text-[11px] text-gray-400 mt-1">
                  支持 JSON 数组格式：[{"question":"问题","answer":"答案","keywords":[]}] 或 CSV (列：question,answer,keywords)
                </p>
                <button 
                  @click="loadSampleData"
                  class="mt-2 text-xs bg-gray-100 px-3 py-1 rounded-full"
                >
                  📂 加载示例数据
                </button>
              </div>

              <!-- 置信度阈值 -->
              <div>
                <label class="block text-sm font-semibold text-gray-700">
                  <i class="fas fa-chart-line"></i> 置信度阈值 (低于此值转人工)
                </label>
                <input 
                  type="range" 
                  id="confidenceThreshold" 
                  min="0" 
                  max="100" 
                  v-model="confidenceThreshold"
                  class="w-full"
                  @input="updateThresholdLabel"
                >
                <div class="flex justify-between text-xs">
                  <span>宽松</span>
                  <span id="thresholdLabel">{{ thresholdLabel }}%</span>
                  <span>严格</span>
                </div>
              </div>

              <!-- 人工转接开关 -->
              <div class="flex items-center justify-between">
                <span class="text-sm font-semibold">
                  <i class="fas fa-headset"></i> 人工转接开关
                </span>
                <label class="relative inline-flex items-center cursor-pointer">
                  <input 
                    type="checkbox" 
                    id="humanTransferToggle" 
                    class="sr-only peer"
                    v-model="humanTransferEnabled"
                  >
                  <div class="w-11 h-6 bg-gray-200 rounded-full peer peer-checked:bg-indigo-600 after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all"></div>
                </label>
              </div>

              <!-- 清空知识库 -->
              <button 
                @click="clearDatabase"
                class="w-full bg-red-100 text-red-700 py-2 rounded-xl text-sm"
              >
                🗑️ 清空全部知识库
              </button>
            </div>
          </div>

          <!-- 知识库统计 -->
          <div class="bg-white/80 rounded-2xl border p-4">
            <div class="flex justify-between">
              <span class="text-xs font-semibold">📊 知识库统计</span>
              <span id="kbCount">{{ kbCount }}</span>
            </div>
            <div class="text-[11px] text-gray-500 mt-1">
              已加载问答条目 <span id="qaCount">{{ qaCount }}</span> 条
            </div>
            <div class="text-[10px] text-gray-400 mt-2">
              检索算法：关键词匹配 + 文本重叠率
            </div>
          </div>
        </div>

        <!-- 聊天面板 -->
        <div class="lg:col-span-8 flex flex-col">
          <div class="bg-white rounded-2xl shadow-md border flex flex-col h-[600px]">
            <!-- 聊天头部 -->
            <div class="flex justify-between items-center border-b px-5 py-3 bg-gray-50 rounded-t-2xl">
              <div>
                <i class="fas fa-comment-dots text-indigo-500"></i> 
                <span class="font-semibold">AI 答疑助手</span> 
                <span 
                  id="statusBadge" 
                  class="text-xs px-2 py-0.5 rounded-full"
                  :class="{
                    'bg-green-100 text-green-700': !isHumanMode,
                    'bg-amber-100 text-amber-700': isHumanMode
                  }"
                >
                  {{ isHumanMode ? '📞 人工在线 · 等待回复' : '在线 · AI' }}
                </span>
              </div>
              <button 
                @click="transferHuman"
                class="bg-amber-100 hover:bg-amber-200 text-amber-700 px-3 py-1.5 rounded-xl text-sm"
              >
                <i class="fas fa-user-headset mr-1"></i> 转人工
              </button>
            </div>

            <!-- 聊天消息区 -->
            <div id="chatMessages" class="flex-1 overflow-y-auto p-5 space-y-4">
              <!-- 初始消息 -->
              <div class="flex gap-3 justify-start">
                <div class="bg-indigo-100 rounded-2xl rounded-bl-none px-4 py-2 max-w-[80%] text-sm">
                  <i class="fas fa-robot mr-1"></i> 你好！我是答疑智能体。教师已上传知识库后，我将从数据库中检索答案。
                </div>
              </div>

              <!-- 动态消息 -->
              <div 
                v-for="(msg, index) in chatMessages" 
                :key="index"
                class="chat-message flex gap-3"
                :class="msg.role === 'user' ? 'justify-end' : 'justify-start'"
              >
                <div 
                  class="rounded-2xl px-4 py-2 max-w-[75%] shadow-sm text-sm"
                  :class="[
                    msg.role === 'user' 
                      ? 'bg-indigo-600 text-white rounded-br-none order-2' 
                      : 'bg-gray-100 text-gray-800 rounded-bl-none order-1',
                    msg.isHuman ? 'order-1' : ''
                  ]"
                >
                  {{ msg.content }}
                </div>
                <div 
                  class="flex items-end text-gray-400 text-sm"
                  :class="msg.role === 'user' ? 'order-1' : 'order-2'"
                >
                  <i 
                    class="fas"
                    :class="[
                      msg.role === 'user' ? 'fa-user-circle' : (msg.isHuman ? 'fa-user-tie' : 'fa-robot')
                    ]"
                  ></i>
                </div>
              </div>

              <!-- 加载中指示器 -->
              <div 
                v-if="isTyping"
                id="typingIndicator"
                class="chat-message flex gap-3 justify-start"
              >
                <div class="bg-gray-100 rounded-2xl rounded-bl-none px-4 py-2 flex items-center gap-1">
                  <div class="typing-indicator flex">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                  <span class="text-xs text-gray-500 ml-1">AI正在检索数据库</span>
                </div>
                <div class="text-gray-400 text-sm"><i class="fas fa-robot"></i></div>
              </div>
            </div>

            <!-- 输入框 -->
            <div class="border-t p-3 flex gap-2 bg-white">
              <input 
                type="text" 
                id="questionInput" 
                placeholder="输入你的问题..." 
                class="flex-1 border rounded-xl px-4 py-2 text-sm focus:ring-2 focus:ring-indigo-200"
                v-model="questionInput"
                @keyup.enter="processQuestion"
              >
              <button 
                @click="processQuestion"
                class="bg-indigo-600 hover:bg-indigo-700 text-white px-5 py-2 rounded-xl transition"
              >
                <i class="fas fa-paper-plane"></i>
              </button>
            </div>
          </div>

          <!-- 历史记录面板 -->
          <div class="mt-4 bg-white rounded-2xl shadow-md border overflow-hidden">
            <div 
              class="bg-gray-50 px-4 py-2 flex justify-between items-center cursor-pointer"
              @click="toggleHistoryPanel"
            >
              <span class="font-semibold">
                <i class="fas fa-history mr-1"></i> 历史会话记录
              </span>
              <i 
                class="fas text-gray-500"
                :class="historyVisible ? 'fa-chevron-down' : 'fa-chevron-up'"
              ></i>
            </div>
            <div 
              id="historyPanel" 
              class="max-h-48 overflow-y-auto p-3 space-y-2 border-t"
              v-show="historyVisible"
            >
              <div v-if="chatMessages.length === 0" class="text-xs text-gray-400 text-center">
                暂无历史记录
              </div>
              <div 
                v-else
                v-for="(msg, index) in reversedChatMessages" 
                :key="index"
                class="border-b pb-1 text-xs hover:bg-gray-50 p-1 rounded"
              >
                <div class="flex justify-between">
                  <span class="font-semibold">
                    {{ msg.role === 'user' ? '我' : (msg.role === 'assistant' ? 'AI' : '系统') }}:
                  </span>
                  <span class="text-gray-400">{{ msg.timestamp }}</span>
                </div>
                <div class="text-gray-600">{{ msg.content.substring(0, 60) }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

// 后端API基础地址
const API_BASE = 'http://localhost:8002/api/qa';

// 响应式数据
const isTeacherPanelShow = ref(false); // 教师面板显示状态
const isTeacher = ref(false); // 是否验证教师身份
const fileStatusText = ref("未上传"); // 文件上传状态
const confidenceThreshold = ref(60); // 置信度阈值
const thresholdLabel = ref(60); // 阈值显示文本
const humanTransferEnabled = ref(true); // 人工转接开关
const kbCount = ref(0); // 知识库总数
const qaCount = ref(0); // 问答条目数
const chatMessages = ref([]); // 聊天消息列表
const questionInput = ref(""); // 问题输入框
const isTyping = ref(false); // 加载中状态
const isHumanMode = ref(false); // 是否人工模式
const historyVisible = ref(true); // 历史记录面板显示状态
const dbFileInput = ref(null); // 文件输入框ref
const conversationId = ref(""); // 当前对话ID

// 计算属性：反转聊天消息（用于历史记录）
const reversedChatMessages = computed(() => {
  return [...chatMessages.value].reverse();
});

// API请求封装
const apiRequest = async (url, method = 'GET', data = null) => {
  try {
    const options = {
      method,
      headers: {
        'Content-Type': 'application/json',
      },
    };
    if (data) {
      options.body = JSON.stringify(data);
    }
    const response = await fetch(url, options);
    const result = await response.json();
    if (!result.success) {
      throw new Error(result.data?.error || '请求失败');
    }
    return result.data;
  } catch (error) {
    console.error('API请求失败:', error);
    throw error;
  }
};

// 创建新对话
const createConversation = async () => {
  try {
    const result = await apiRequest(`${API_BASE}/create`, 'POST');
    conversationId.value = result.conversation_id;
    console.log('创建对话成功:', conversationId.value);
  } catch (error) {
    console.error('创建对话失败:', error);
    // 如果创建失败，使用本地存储的临时ID
    conversationId.value = 'temp_' + Date.now();
  }
};

// 发送消息
const sendMessage = async (question) => {
  try {
    const result = await apiRequest(`${API_BASE}/message`, 'POST', {
      conversation_id: conversationId.value,
      question: question
    });
    return result;
  } catch (error) {
    console.error('发送消息失败:', error);
    return { answer: '网络错误，请稍后重试', confidence: 0 };
  }
};

// 上传知识库
const uploadKnowledge = async (entries) => {
  try {
    const result = await apiRequest(`${API_BASE}/upload`, 'POST', {
      conversation_id: conversationId.value,
      entries: entries
    });
    return result;
  } catch (error) {
    console.error('上传知识库失败:', error);
    throw error;
  }
};

// 获取对话详情
const getConversation = async () => {
  try {
    const result = await apiRequest(`${API_BASE}/detail`, 'POST', {
      conversation_id: conversationId.value
    });
    return result;
  } catch (error) {
    console.error('获取对话详情失败:', error);
    return null;
  }
};

// 添加消息到聊天面板
const addMessage = (role, content, isHuman = false) => {
  chatMessages.value.push({
    role,
    content,
    isHuman,
    timestamp: new Date().toLocaleTimeString()
  });
  
  // 滚动到底部（需异步执行）
  setTimeout(() => {
    const chatContainer = document.getElementById('chatMessages');
    if (chatContainer) {
      chatContainer.scrollTop = chatContainer.scrollHeight;
    }
  }, 0);
};

// 处理用户问题
const processQuestion = async () => {
  const question = questionInput.value.trim();
  if (!question) return;
  
  // 确保有对话ID
  if (!conversationId.value) {
    await createConversation();
  }
  
  // 添加用户消息
  addMessage('user', question);
  questionInput.value = '';
  
  // 人工模式处理
  if (isHumanMode.value) {
    isTyping.value = true;
    setTimeout(() => {
      isTyping.value = false;
      addMessage('assistant', "🎙️ 当前处于人工模式，老师稍后会回复您。如需AI帮助，请点击转AI按钮。", true);
    }, 300);
    return;
  }
  
  // AI模式处理 - 调用后端API
  isTyping.value = true;
  const result = await sendMessage(question);
  isTyping.value = false;
  
  // 处理回复
  if (result.answer === "HUMAN_TRANSFER") {
    if (humanTransferEnabled.value && !isHumanMode.value) {
      isHumanMode.value = true;
      addMessage('assistant', "⚠️ 当前问题置信度较低，已为您自动转接人工教师，请描述您的问题详情。", true);
    } else {
      addMessage('assistant', "抱歉，我无法准确回答这个问题。建议您转接人工教师获得帮助。", false);
    }
  } else {
    let answerText = result.answer;
    if (result.confidence && result.confidence < 60) {
      answerText += `\n（置信度${Math.round(result.confidence)}%，仅供参考）`;
    }
    addMessage('assistant', answerText, result.is_human || false);
  }
};

// 切换人工/AI模式
const transferHuman = () => {
  if (isHumanMode.value) {
    // 切回AI模式
    isHumanMode.value = false;
    addMessage('assistant', "已切换回AI模式，继续为您自动答疑。", false);
  } else {
    // 切换人工模式
    isHumanMode.value = true;
    addMessage('assistant', "人工教师已接入，您可以直接发送消息。", true);
  }
};

// 打开教师面板（验证密码）
const openTeacherPanel = () => {
  const pwd = prompt("请输入教师密码（演示密码 teacher123）");
  if (pwd === "teacher123") {
    isTeacher.value = true;
    isTeacherPanelShow.value = true;
    alert("教师模式已启用，可上传数据库文件或管理知识库。");
  } else {
    alert("密码错误");
  }
};

// 关闭教师面板
const closeTeacherPanel = () => {
  isTeacherPanelShow.value = false;
};

// 触发文件选择框
const triggerFileInput = () => {
  if (dbFileInput.value) {
    dbFileInput.value.click();
  }
};

// 解析CSV文件
const parseCSV = (csvText) => {
  const lines = csvText.split(/\r?\n/);
  if (lines.length < 2) return [];
  
  const headers = lines[0].split(',').map(h => h.trim());
  const qIdx = headers.indexOf('question');
  const aIdx = headers.indexOf('answer');
  const kIdx = headers.indexOf('keywords');
  
  if (qIdx === -1 || aIdx === -1) {
    throw new Error("CSV 必须包含 question 和 answer 列");
  }
  
  const result = [];
  for (let i = 1; i < lines.length; i++) {
    if (!lines[i].trim()) continue;
    const parts = lines[i].split(',');
    const question = parts[qIdx]?.trim();
    const answer = parts[aIdx]?.trim();
    let keywords = [];
    
    if (kIdx !== -1 && parts[kIdx]) {
      keywords = parts[kIdx].split(';').map(k => k.trim());
    }
    
    if (question && answer) {
      result.push({ question, answer, keywords });
    }
  }
  return result;
};

// 处理文件上传
const handleFileUpload = async (e) => {
  if (!isTeacher.value) {
    alert("请先通过教师入口验证身份");
    return;
  }
  
  const file = e.target.files[0];
  if (!file) return;
  
  try {
    const ext = file.name.split('.').pop().toLowerCase();
    const text = await file.text();
    let data = [];
    
    if (ext === 'json') {
      const json = JSON.parse(text);
      data = Array.isArray(json) ? json : [json];
    } else if (ext === 'csv') {
      data = parseCSV(text);
    } else {
      throw new Error("仅支持 JSON 或 CSV 文件");
    }
    
    if (data.length === 0) {
      throw new Error("未检测到有效问答对");
    }
    
    // 确保有对话ID
    if (!conversationId.value) {
      await createConversation();
    }
    
    // 调用后端API上传知识库
    await uploadKnowledge(data);
    fileStatusText.value = `成功导入 ${data.length} 条知识`;
    qaCount.value += data.length;
    kbCount.value += data.length;
    
    setTimeout(() => {
      fileStatusText.value = `已加载 ${qaCount.value} 条`;
    }, 2000);
  } catch (err) {
    alert("上传失败：" + err.message);
  }
  
  // 清空文件选择框
  e.target.value = '';
};

// 加载示例数据
const loadSampleData = async () => {
  if (!isTeacher.value) {
    alert("请先验证教师身份");
    return;
  }
  
  const sample = [
    { question: "什么是人工智能？", answer: "人工智能是模拟人类智能的理论和技术，包括机器学习、深度学习等。", keywords: ["AI","智能"] },
    { question: "Python中如何定义函数？", answer: "使用 def 关键字，例如 def my_func(): return 0", keywords: ["python","函数","def"] },
    { question: "光的折射定律是什么？", answer: "入射光线、折射光线分居法线两侧，且 n₁sinθ₁ = n₂sinθ₂。", keywords: ["折射","斯涅耳"] },
    { question: "如何提高学习效率？", answer: "采用番茄工作法、主动回忆、间隔重复等策略。", keywords: ["学习","效率"] }
  ];
  
  // 确保有对话ID
  if (!conversationId.value) {
    await createConversation();
  }
  
  // 调用后端API上传知识库
  await uploadKnowledge(sample);
  fileStatusText.value = "已加载示例数据（4条）";
  qaCount.value += sample.length;
  kbCount.value += sample.length;
};

// 清空数据库（前端仅显示清空，实际清空由后端处理）
const clearDatabase = async () => {
  if (!isTeacher.value) {
    alert("请先验证教师身份");
    return;
  }
  
  if (confirm("⚠️ 清空全部知识库，所有问答对将被删除，是否继续？")) {
    qaCount.value = 0;
    kbCount.value = 0;
    fileStatusText.value = "知识库已清空";
    alert("已清空前端显示，后端清空请在服务端操作");
  }
};

// 更新阈值显示
const updateThresholdLabel = () => {
  thresholdLabel.value = confidenceThreshold.value;
};

// 切换历史记录面板
const toggleHistoryPanel = () => {
  historyVisible.value = !historyVisible.value;
};

// 初始化
onMounted(async () => {
  updateThresholdLabel();
  // 页面加载时创建新对话
  await createConversation();
});
</script>

<style scoped>
* { font-family: 'Inter', sans-serif; }
body { background: #f1f5f9; }
.chat-message { animation: fadeIn 0.2s ease; }
.teacher-config { display: none; }
.teacher-config.show { display: block; }

@keyframes fadeIn { 
  from { opacity: 0; transform: translateY(6px);} 
  to { opacity: 1; transform: translateY(0);} 
}

.typing-indicator span { 
  display: inline-block; 
  width: 8px; 
  height: 8px; 
  border-radius: 50%; 
  background-color: #94a3b8; 
  margin: 0 2px; 
  animation: typing 1.4s infinite ease-in-out both; 
}

.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing { 
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.5; } 
  40% { transform: scale(1); opacity: 1; } 
}
</style>