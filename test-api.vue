<template>
  <div class="test-api">
    <h1>API 管理测试</h1>
    <p>密钥数量: {{ keyList.length }}</p>
    <p>API配置数量: {{ apiList.length }}</p>
    <p>活跃API数量: {{ getActiveApiCount() }}</p>
    
    <el-button type="primary" @click="loadData">加载数据</el-button>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:5001'

interface ApiKey {
  id: string
  name: string
  type: string
  key: string
  description: string
  status: boolean
}

interface ApiConfig {
  id: string
  name: string
  url: string
  method: string
  status: boolean
}

const keyList = ref<ApiKey[]>([])
const apiList = ref<ApiConfig[]>([])

const loadApiKeys = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/keys`)
    if (response.data.success) {
      keyList.value = response.data.data
    }
  } catch (error) {
    console.error('加载API密钥失败:', error)
    ElMessage.error('加载API密钥失败')
  }
}

const loadApiConfigs = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/configs`)
    if (response.data.success) {
      apiList.value = response.data.data
    }
  } catch (error) {
    console.error('加载API配置失败:', error)
    ElMessage.error('加载API配置失败')
  }
}

const getActiveApiCount = () => {
  return apiList.value.filter(api => api.status).length
}

const loadData = async () => {
  await loadApiKeys()
  await loadApiConfigs()
}

onMounted(async () => {
  await loadData()
})
</script>

<style scoped>
.test-api {
  padding: 20px;
  background: #f5f5f5;
  min-height: 100vh;
}

h1 {
  color: #333;
  margin-bottom: 20px;
}

p {
  margin: 10px 0;
  font-size: 16px;
}
</style> 