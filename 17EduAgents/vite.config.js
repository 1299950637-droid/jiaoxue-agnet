import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  server: {
    port: 5173, // 前端本地启动端口
    proxy: {
      // 拦截所有以 /api 开头的请求
      '/api': {
        target: 'http://127.0.0.1:8000', // 统一 FastAPI 后端
        changeOrigin: true
      }
    }
  }
})
