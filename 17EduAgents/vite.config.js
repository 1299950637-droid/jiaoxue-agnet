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
        target: 'http://127.0.0.1:9999', // 替换为你实际的后端 API 地址
        // target: endpointConfig.baseURL,
        changeOrigin: true, // 关键配置！将请求头的 origin 改为 target 的地址，欺骗后端
        rewrite: (path) => path.replace(/^\/api/, '') // 路径重写：把 /api 前缀去掉再转发给后端
      }
    }
  }
})
