// 封装axios

// utils/request.js
// Axios请求封装核心文件

import axios from 'axios'
import endpointConfig from './endpoints.js'

// 创建axios实例
const service = axios.create({
  baseURL: "/api",                             // 跨域欺骗（与vite.config.js中的配置一致）
  timeout: endpointConfig.timeout,
  headers: endpointConfig.headers,
  withCredentials: true // 允许携带cookie
})

// 请求拦截器
service.interceptors.request.use(
  config => {
    // 在发送请求之前做些什么
    // 例如：添加token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    
    // 添加时间戳防止缓存（GET请求）
    if (config.method === 'get') {
      config.params = {
        ...config.params,
        _t: Date.now()
      }
    }
    
    // 显示loading（可选）
    // store.commit('SHOW_LOADING')
    
    return config
  },
  error => {
    // 对请求错误做些什么
    console.error('Request Error:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  response => {
    // 对响应数据做点什么
    const res = response.data;   // 后面处理数据，不要再次使用data取值，而是直接使用。
    // 关闭loading（可选）
    // store.commit('HIDE_LOADING')
    // 根据后端返回的状态码进行判断
    if (res.code !== undefined && res.code !== 200) {
      // 处理特定错误码
      switch (res.code) {
        case 401:
          // 未授权，跳转登录
          window.location.href = '/'
          break
        case 403:
          console.error('无权限访问')
          break
        case 404:
          console.error('请求资源不存在')
          break
        case 500:
          console.error('服务器错误')
          break
        default:
          console.error(res.message || '请求失败')
      }
      return Promise.reject(new Error(res.message || '请求失败'))
    }
    
    return res
  },
  error => {
    // 对响应错误做点什么
    console.error('Response Error:', error)
    
    // 关闭loading（可选）
    // store.commit('HIDE_LOADING')
    
    // 处理网络错误
    if (!error.response) {
      console.error('网络连接异常')
      return Promise.reject(new Error('网络连接异常'))
    }
    
    // 处理HTTP状态码错误
    const { status } = error.response
    switch (status) {
      case 400:
        console.error('请求参数错误')
        break
      case 401:
        console.error('未授权，请重新登录')
        window.location.href = '/'
        break
      case 403:
        console.error('拒绝访问')
        break
      case 404:
        console.error('请求资源不存在')
        break
      case 500:
        console.error('服务器内部错误')
        break
      default:
        console.error(`连接错误${status}`)
    }
    
    return Promise.reject(error)
  }
)

// 封装GET请求
export const get = (url, params = {}, config = {}) => {
  return service({
    method: 'get',
    url,
    params,
    ...config
  })
}

// 封装POST请求
export const post = (url, data = {}, config = {}) => {
  return service({
    method: 'post',
    url,
    data,
    ...config
  })
}

// 上传文件专用方法
export const uploadFile = (url, formData, config = {}) => {
  return service({
    method: 'post',
    url,
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    ...config
  })
}

// 导出axios实例供特殊情况使用
export default service