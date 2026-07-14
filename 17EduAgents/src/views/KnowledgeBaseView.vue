<template>
  <main class="min-h-screen bg-gray-50 pb-20">
    <div class="mx-auto max-w-5xl px-6 pt-8">
      <h1 class="text-3xl font-bold text-gray-900">教学知识库</h1>
      <p class="mt-2 text-gray-500">录入可信教学资料，新建的实时答疑会话会自动参考这些内容。</p>
      <div class="mt-8 grid gap-6 lg:grid-cols-[380px_1fr]">
        <form class="space-y-4 rounded-2xl border bg-white p-6 shadow-sm" @submit.prevent="createEntry">
          <h2 class="text-lg font-semibold">新增知识</h2>
          <label class="block text-sm font-medium">标题
            <input v-model.trim="form.title" required maxlength="200" class="mt-1 w-full rounded-lg border px-3 py-2" placeholder="例如：牛顿第二定律" />
          </label>
          <label class="block text-sm font-medium">知识内容
            <textarea v-model.trim="form.content" required maxlength="20000" rows="10" class="mt-1 w-full rounded-lg border px-3 py-2" placeholder="输入经过确认的教学资料……" />
          </label>
          <button :disabled="saving" class="w-full rounded-lg bg-indigo-600 py-3 font-medium text-white disabled:bg-indigo-300">{{ saving ? '正在保存...' : '保存到知识库' }}</button>
          <p v-if="error" class="rounded-lg bg-red-50 p-3 text-sm text-red-600">{{ error }}</p>
          <p class="text-xs leading-5 text-gray-400">当前版本保存在后端内存中，重启后会清空；正式部署应迁移到数据库或向量库。</p>
        </form>
        <section class="rounded-2xl border bg-white p-6 shadow-sm">
          <div class="flex items-center justify-between"><h2 class="text-lg font-semibold">知识条目</h2><button class="text-sm text-indigo-600" @click="loadEntries">刷新</button></div>
          <p v-if="loading" class="py-16 text-center text-gray-400">正在加载...</p>
          <p v-else-if="!entries.length" class="py-16 text-center text-gray-400">暂无知识，请从左侧添加</p>
          <div v-else class="mt-5 space-y-3">
            <article v-for="entry in entries" :key="entry.id" class="rounded-xl border p-4">
              <div class="flex items-start justify-between gap-4"><div><h3 class="font-semibold">{{ entry.metadata?.title || '未命名知识' }}</h3><p class="mt-2 whitespace-pre-wrap text-sm leading-6 text-gray-600">{{ entry.content }}</p></div><button class="shrink-0 text-sm text-red-500 hover:text-red-700" @click="removeEntry(entry.id)">删除</button></div>
            </article>
          </div>
        </section>
      </div>
    </div>
  </main>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import axios from 'axios'

const form = reactive({ title: '', content: '' })
const entries = ref([])
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const messageFor = err => err.response?.data?.error?.message || err.message || '请求失败'

const loadEntries = async () => {
  loading.value = true
  error.value = ''
  try { entries.value = (await axios.get('/api/knowledge-base')).data.data || [] }
  catch (err) { error.value = messageFor(err) }
  finally { loading.value = false }
}
const createEntry = async () => {
  saving.value = true
  error.value = ''
  try {
    await axios.post('/api/knowledge-base', { ...form })
    form.title = ''; form.content = ''
    await loadEntries()
  } catch (err) { error.value = messageFor(err) }
  finally { saving.value = false }
}
const removeEntry = async id => {
  error.value = ''
  try { await axios.delete(`/api/knowledge-base/${id}`); await loadEntries() }
  catch (err) { error.value = messageFor(err) }
}
onMounted(loadEntries)
</script>
