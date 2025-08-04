<template>
  <div class="api-module">
    <!-- 页面标题和统计信息 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-section">
          <h1 class="page-title">API 管理</h1>
          <p class="page-subtitle">管理API密钥和配置，轻松调用各种API服务</p>
        </div>
        <div class="stats-section">
          <div class="stat-card">
            <div class="stat-number">{{ keyList.length }}</div>
            <div class="stat-label">密钥数量</div>
          </div>
          <div class="stat-card">
            <div class="stat-number">{{ apiList.length }}</div>
            <div class="stat-label">API配置</div>
          </div>
          <div class="stat-card">
            <div class="stat-number">{{ getActiveApiCount() }}</div>
            <div class="stat-label">活跃API</div>
          </div>
        </div>
      </div>
    </div>

    <!-- API密钥管理区域 -->
    <div class="section-container">
      <el-card class="section-card">
        <template #header>
          <div class="section-header">
            <div class="header-left">
              <span class="section-title">API 密钥管理</span>
              <el-tag type="info" size="small">{{ keyList.length }} 个密钥</el-tag>
            </div>
            <div class="header-right">
              <el-button type="primary" @click="showKeyDialog = true">
                新建密钥
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="table-container">
          <el-table 
            :data="keyList" 
            style="width: 100%"
            :empty-text="getEmptyText('keys')"
            stripe
            border
          >
            <el-table-column prop="name" label="名称" width="150" />
            <el-table-column prop="type" label="类型" width="120" align="center">
              <template #default="scope">
                <el-tag :type="getKeyTypeColor(scope.row.type)" size="small">
                  {{ getKeyTypeLabel(scope.row.type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="key" label="密钥" min-width="200">
              <template #default="scope">
                <div class="key-cell">
                  <span class="key-preview">{{ getKeyPreview(scope.row.key) }}</span>
                  <el-button 
                    type="text" 
                    size="small" 
                    @click="copyToClipboard(scope.row.key)"
                  >
                    复制
                  </el-button>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="100" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.status ? 'success' : 'info'" size="small">
                  {{ scope.row.status ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="180" align="center">
              <template #default="scope">
                <div class="action-buttons">
                  <el-button size="small" type="primary" @click="editKey(scope.row)">
                    编辑
                  </el-button>
                  <el-button size="small" type="danger" @click="deleteKey(scope.row)">
                    删除
                  </el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-card>
    </div>

    <!-- API配置管理区域 -->
    <div class="section-container">
      <el-card class="section-card">
        <template #header>
          <div class="section-header">
            <div class="header-left">
              <span class="section-title">API 配置管理</span>
              <el-tag type="info" size="small">{{ apiList.length }} 个配置</el-tag>
            </div>
            <div class="header-right">
              <el-button type="primary" @click="showApiDialog = true">
                新建API
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="table-container">
          <el-table 
            :data="apiList" 
            style="width: 100%"
            :empty-text="getEmptyText('apis')"
            stripe
            border
          >
            <el-table-column prop="name" label="名称" width="150" />
            <el-table-column prop="url" label="URL" min-width="250" show-overflow-tooltip>
              <template #default="scope">
                <div class="url-cell">
                  <el-tag :type="getMethodType(scope.row.method)" size="small" class="method-tag">
                    {{ scope.row.method }}
                  </el-tag>
                  <span class="url-text">{{ scope.row.url }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="认证密钥" width="150" align="center">
              <template #default="scope">
                <div v-if="scope.row.keyId" class="key-info">
                  <span>{{ getKeyName(scope.row.keyId) }}</span>
                </div>
                <span v-else class="no-key">
                  无密钥
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="timeout" label="超时" width="80" align="center">
              <template #default="scope">
                <el-tag type="info" size="small">{{ scope.row.timeout }}s</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.status ? 'success' : 'info'" size="small">
                  {{ scope.row.status ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" align="center">
              <template #default="scope">
                <div class="action-buttons">
                  <el-button size="small" type="success" @click="testApi(scope.row)">
                    测试
                  </el-button>
                  <el-button size="small" type="primary" @click="editApi(scope.row)">
                    编辑
                  </el-button>
                  <el-button size="small" type="danger" @click="deleteApi(scope.row)">
                    删除
                  </el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-card>
    </div>

    <!-- 密钥管理对话框 -->
    <el-dialog
      v-model="showKeyDialog"
      :title="editingKey ? '编辑密钥' : '新建密钥'"
      width="500px"
    >
      <el-form :model="keyForm" label-width="100px">
        <el-form-item label="名称">
          <el-input v-model="keyForm.name" placeholder="请输入密钥名称" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="keyForm.type" placeholder="请选择密钥类型" @change="onKeyTypeChange">
            <el-option label="API Key" value="api_key" />
            <el-option label="Secret" value="secret" />
            <el-option label="Token" value="token" />
            <el-option label="Bearer Token" value="bearer" />
          </el-select>
        </el-form-item>
        <el-form-item label="Key">
          <el-input v-model="keyForm.key" :placeholder="getKeyPlaceholder()" show-password />
          <div class="form-help-text" v-if="keyForm.type">
            <span>{{ getKeyTypeDescription() }}</span>
          </div>
        </el-form-item>
        <el-form-item label="Secret" v-if="keyForm.type === 'secret'">
          <el-input v-model="keyForm.secret" placeholder="请输入Secret (用于Basic认证)" show-password />
          <div class="form-help-text">
            <span>Secret用于Basic认证，通常与Key配合使用</span>
          </div>
        </el-form-item>
        <el-form-item label="Token" v-if="keyForm.type === 'token' || keyForm.type === 'bearer'">
          <el-input v-model="keyForm.token" placeholder="请输入Token (用于Token认证)" show-password />
          <div class="form-help-text">
            <span>Token用于Token认证，系统会自动添加相应的Authorization头</span>
          </div>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="keyForm.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="keyForm.status" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showKeyDialog = false">取消</el-button>
          <el-button type="primary" @click="saveKey">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- API配置对话框 -->
    <el-dialog
      v-model="showApiDialog"
      :title="editingApi ? '编辑API' : '新建API'"
      width="800px"
    >
      <el-form :model="apiForm" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="名称">
              <el-input v-model="apiForm.name" placeholder="请输入API名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="请求方法">
              <el-select v-model="apiForm.method" placeholder="请选择请求方法">
                <el-option label="GET" value="GET" />
                <el-option label="POST" value="POST" />
                <el-option label="PUT" value="PUT" />
                <el-option label="DELETE" value="DELETE" />
                <el-option label="PATCH" value="PATCH" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="URL">
          <el-input v-model="apiForm.url" placeholder="请输入API URL" />
        </el-form-item>
        
        <el-form-item label="认证密钥">
          <el-select 
            v-model="apiForm.keyId" 
            :placeholder="getKeySelectPlaceholder()" 
            clearable
            style="width: 100%"
            @change="onKeyChange"
          >
            <el-option 
              v-for="key in keyList" 
              :key="key.id" 
              :label="`${key.name} (${getKeyTypeLabel(key.type)})`" 
              :value="key.id"
            >
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <span>{{ key.name }}</span>
                <el-tag size="small" :type="getKeyTypeColor(key.type)">
                  {{ getKeyTypeLabel(key.type) }}
                </el-tag>
              </div>
            </el-option>
          </el-select>
          <div class="form-help-text">
            <span>{{ getKeyHelpText() }}</span>
          </div>
        </el-form-item>

        <el-form-item label="请求头">
          <div class="headers-container">
            <div v-for="(header, index) in apiForm.headers" :key="index" class="header-item">
              <el-input v-model="header.key" placeholder="Header Key" style="width: 200px" />
              <el-input v-model="header.value" placeholder="Header Value" style="width: 300px" />
              <el-button type="danger" size="small" @click="removeHeader(index)">删除</el-button>
            </div>
            <el-button type="primary" size="small" @click="addHeader">添加Header</el-button>
          </div>
        </el-form-item>

        <el-form-item label="URL参数">
          <div class="params-container">
            <div v-for="(param, index) in apiForm.params" :key="index" class="param-item">
              <el-input v-model="param.key" placeholder="参数名" style="width: 200px" />
              <el-input v-model="param.value" placeholder="参数值" style="width: 300px" />
              <el-button type="danger" size="small" @click="removeParam(index)">删除</el-button>
            </div>
            <el-button type="primary" size="small" @click="addParam">添加参数</el-button>
          </div>
        </el-form-item>

        <el-form-item label="请求体" v-if="apiForm.method !== 'GET'">
          <el-input
            v-model="apiForm.body"
            type="textarea"
            :rows="6"
            placeholder="请输入请求体 (JSON格式)"
          />
        </el-form-item>

        <el-form-item label="超时时间">
          <el-input-number v-model="apiForm.timeout" :min="1" :max="300" placeholder="秒" />
        </el-form-item>

        <el-form-item label="状态">
          <el-switch v-model="apiForm.status" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showApiDialog = false">取消</el-button>
          <el-button type="primary" @click="saveApi">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- API测试结果对话框 -->
    <el-dialog v-model="showTestDialog" title="API测试结果" width="900px">
      <div class="test-result">
        <div class="result-header">
          <span>状态码: </span>
          <el-tag :type="testResult.status >= 200 && testResult.status < 300 ? 'success' : 'danger'">
            {{ testResult.status }}
          </el-tag>
          <span style="margin-left: 20px">耗时: {{ testResult.duration }}ms</span>
        </div>
        <div class="result-content">
          <h4>响应头:</h4>
          <pre>{{ testResult.headers }}</pre>
          <h4>响应数据:</h4>
          <pre>{{ testResult.data }}</pre>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:5001'

interface ApiKey {
  id: string
  name: string
  type: 'api_key' | 'secret' | 'token' | 'bearer'
  key: string
  secret?: string
  token?: string
  description: string
  status: boolean
}

interface ApiConfig {
  id: string
  name: string
  url: string
  method: string
  keyId?: string
  headers: Array<{ key: string; value: string }>
  params: Array<{ key: string; value: string }>
  body: string
  timeout: number
  status: boolean
}

interface TestResult {
  status: number
  duration: number
  headers: string
  data: string
}

const keyList = ref<ApiKey[]>([])
const apiList = ref<ApiConfig[]>([])

// 加载数据的方法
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

const showKeyDialog = ref(false)
const showApiDialog = ref(false)
const showTestDialog = ref(false)
const editingKey = ref<ApiKey | null>(null)
const editingApi = ref<ApiConfig | null>(null)

const keyForm = reactive({
  name: '',
  type: 'api_key' as ApiKey['type'],
  key: '',
  secret: '',
  token: '',
  description: '',
  status: true
})

const apiForm = reactive({
  name: '',
  url: '',
  method: 'GET',
  keyId: '',
  headers: [] as Array<{ key: string; value: string }>,
  params: [] as Array<{ key: string; value: string }>,
  body: '',
  timeout: 30,
  status: true
})

const testResult = reactive<TestResult>({
  status: 0,
  duration: 0,
  headers: '',
  data: ''
})

const getKeyTypeColor = (type: string) => {
  const colors: Record<string, string> = {
    api_key: 'primary',
    secret: 'warning',
    token: 'success',
    bearer: 'info'
  }
  return colors[type] || 'info'
}

const getKeyTypeLabel = (type: string) => {
  const labels: Record<string, string> = {
    api_key: 'API Key',
    secret: 'Secret',
    token: 'Token',
    bearer: 'Bearer'
  }
  return labels[type] || type
}

const getKeySelectPlaceholder = () => {
  if (keyList.value.length === 0) {
    return '请先创建API密钥，然后选择用于认证'
  }
  return '请选择认证密钥 (可选，用于API认证)'
}

const getKeyHelpText = () => {
  if (!apiForm.keyId) {
    return '选择密钥后，系统会自动在请求头中添加相应的认证信息'
  }
  
  const selectedKey = keyList.value.find(key => key.id === apiForm.keyId)
  if (!selectedKey) return '选择密钥后，系统会自动在请求头中添加相应的认证信息'
  
  const helpTexts: Record<string, string> = {
    api_key: `将添加请求头: X-API-Key: ${selectedKey.key.substring(0, 8)}...`,
    secret: `将添加请求头: Authorization: Basic [Base64编码]`,
    token: `将添加请求头: Authorization: Token ${selectedKey.token?.substring(0, 8)}...`,
    bearer: `将添加请求头: Authorization: Bearer ${selectedKey.token?.substring(0, 8)}...`
  }
  
  return helpTexts[selectedKey.type] || '选择密钥后，系统会自动在请求头中添加相应的认证信息'
}

const base64Encode = (str: string): string => {
  if (typeof btoa !== 'undefined') {
    return btoa(str)
  }
  // 如果btoa不可用，使用简单的编码
  return Buffer.from(str).toString('base64')
}

const onKeyChange = () => {
  // 当密钥选择改变时，可以在这里添加额外的逻辑
  // 比如自动添加一些默认的请求头
  if (apiForm.keyId) {
    const selectedKey = keyList.value.find(key => key.id === apiForm.keyId)
    if (selectedKey) {
      // 根据密钥类型自动添加相应的请求头
      const existingHeader = apiForm.headers.find(h => h.key.toLowerCase() === 'authorization' || h.key.toLowerCase() === 'x-api-key')
      if (!existingHeader) {
        switch (selectedKey.type) {
          case 'api_key':
            apiForm.headers.push({ key: 'X-API-Key', value: selectedKey.key })
            break
          case 'bearer':
            apiForm.headers.push({ key: 'Authorization', value: `Bearer ${selectedKey.token}` })
            break
          case 'token':
            apiForm.headers.push({ key: 'Authorization', value: `Token ${selectedKey.token}` })
            break
          case 'secret':
            const authString = base64Encode(`${selectedKey.key}:${selectedKey.secret || ''}`)
            apiForm.headers.push({ key: 'Authorization', value: `Basic ${authString}` })
            break
        }
      }
    }
  }
}

const getKeyPlaceholder = () => {
  const placeholders: Record<string, string> = {
    api_key: '请输入API Key (如: sk-1234567890abcdef)',
    secret: '请输入Key (如: username或client_id)',
    token: '请输入Token (如: ghp_1234567890abcdef)',
    bearer: '请输入Bearer Token (如: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...)'
  }
  return placeholders[keyForm.type] || '请输入Key'
}

const getKeyTypeDescription = () => {
  const descriptions: Record<string, string> = {
    api_key: 'API Key通常用于API认证，系统会自动添加到X-API-Key请求头',
    secret: 'Key通常用于Basic认证的用户名部分，需要配合Secret使用',
    token: 'Token用于Token认证，系统会自动添加到Authorization请求头',
    bearer: 'Bearer Token用于JWT认证，系统会自动添加到Authorization请求头'
  }
  return descriptions[keyForm.type] || ''
}

const onKeyTypeChange = () => {
  // 当密钥类型改变时，清空相关字段
  keyForm.key = ''
  keyForm.secret = ''
  keyForm.token = ''
}

// 新增的方法
const getActiveApiCount = () => {
  return apiList.value.filter(api => api.status).length
}

const getKeyPreview = (key: string) => {
  if (!key) return ''
  return key.length > 20 ? key.substring(0, 20) + '...' : key
}

const copyToClipboard = async (text: string) => {
  try {
    await navigator.clipboard.writeText(text)
    ElMessage.success('已复制到剪贴板')
  } catch (error) {
    // 降级方案
    const textArea = document.createElement('textarea')
    textArea.value = text
    document.body.appendChild(textArea)
    textArea.select()
    document.execCommand('copy')
    document.body.removeChild(textArea)
    ElMessage.success('已复制到剪贴板')
  }
}

const getEmptyText = (type: 'keys' | 'apis') => {
  if (type === 'keys') {
    return '暂无API密钥，点击"新建密钥"开始创建'
  } else {
    return '暂无API配置，点击"新建API"开始创建'
  }
}

const getMethodType = (method: string) => {
  const types: Record<string, string> = {
    GET: 'success',
    POST: 'primary',
    PUT: 'warning',
    DELETE: 'danger',
    PATCH: 'info'
  }
  return types[method] || 'info'
}

const getKeyName = (keyId: string) => {
  const key = keyList.value.find(k => k.id === keyId)
  return key ? key.name : '未知密钥'
}

const addHeader = () => {
  apiForm.headers.push({ key: '', value: '' })
}

const removeHeader = (index: number) => {
  apiForm.headers.splice(index, 1)
}

const addParam = () => {
  apiForm.params.push({ key: '', value: '' })
}

const removeParam = (index: number) => {
  apiForm.params.splice(index, 1)
}

const testApi = async (api: ApiConfig) => {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/test/${api.id}`)
    if (response.data.success) {
      const result = response.data.data
      testResult.status = result.status_code
      testResult.duration = result.duration
      testResult.headers = JSON.stringify(result.headers, null, 2)
      
      if (typeof result.data === 'string') {
        testResult.data = result.data
      } else {
        testResult.data = JSON.stringify(result.data, null, 2)
      }
      
      showTestDialog.value = true
    } else {
      ElMessage.error('API测试失败')
    }
  } catch (error) {
    console.error('API测试失败:', error)
    ElMessage.error('API测试失败: ' + (error as Error).message)
  }
}

const editKey = (key: ApiKey) => {
  editingKey.value = key
  Object.assign(keyForm, key)
  showKeyDialog.value = true
}

const deleteKey = async (key: ApiKey) => {
  try {
    await ElMessageBox.confirm('确定要删除这个密钥吗？', '确认删除', {
      type: 'warning'
    })
    
    const response = await axios.delete(`${API_BASE_URL}/api/keys/${key.id}`)
    if (response.data.success) {
      await loadApiKeys() // 重新加载数据
      ElMessage.success('删除成功')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除密钥失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

const saveKey = async () => {
  try {
    if (editingKey.value) {
      // 更新现有密钥
      const response = await axios.put(`${API_BASE_URL}/api/keys/${editingKey.value.id}`, keyForm)
      if (response.data.success) {
        await loadApiKeys() // 重新加载数据
        ElMessage.success('编辑成功')
      }
    } else {
      // 创建新密钥
      const response = await axios.post(`${API_BASE_URL}/api/keys`, keyForm)
      if (response.data.success) {
        await loadApiKeys() // 重新加载数据
        ElMessage.success('创建成功')
      }
    }
    
    showKeyDialog.value = false
    editingKey.value = null
    Object.assign(keyForm, {
      name: '',
      type: 'api_key',
      key: '',
      secret: '',
      token: '',
      description: '',
      status: true
    })
  } catch (error) {
    console.error('保存密钥失败:', error)
    ElMessage.error('保存失败')
  }
}

const editApi = (api: ApiConfig) => {
  editingApi.value = api
  Object.assign(apiForm, api)
  showApiDialog.value = true
}

const deleteApi = async (api: ApiConfig) => {
  try {
    await ElMessageBox.confirm('确定要删除这个API配置吗？', '确认删除', {
      type: 'warning'
    })
    
    const response = await axios.delete(`${API_BASE_URL}/api/configs/${api.id}`)
    if (response.data.success) {
      await loadApiConfigs() // 重新加载数据
      ElMessage.success('删除成功')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除API配置失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

const saveApi = async () => {
  try {
    if (editingApi.value) {
      // 更新现有API配置
      const response = await axios.put(`${API_BASE_URL}/api/configs/${editingApi.value.id}`, apiForm)
      if (response.data.success) {
        await loadApiConfigs() // 重新加载数据
        ElMessage.success('编辑成功')
      }
    } else {
      // 创建新API配置
      const response = await axios.post(`${API_BASE_URL}/api/configs`, apiForm)
      if (response.data.success) {
        await loadApiConfigs() // 重新加载数据
        ElMessage.success('创建成功')
      }
    }
    
    showApiDialog.value = false
    editingApi.value = null
    Object.assign(apiForm, {
      name: '',
      url: '',
      method: 'GET',
      keyId: '',
      headers: [],
      params: [],
      body: '',
      timeout: 30,
      status: true
    })
  } catch (error) {
    console.error('保存API配置失败:', error)
    ElMessage.error('保存失败')
  }
}

onMounted(async () => {
  // 初始化时添加默认的Content-Type header
  if (apiForm.headers.length === 0) {
    apiForm.headers.push({ key: 'Content-Type', value: 'application/json' })
  }
  
  // 加载数据
  await loadApiKeys()
  await loadApiConfigs()
})
</script>

<style scoped>
.api-module {
  padding: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

/* 页面头部样式 */
.page-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
  padding: 30px 40px;
  margin-bottom: 30px;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title-section {
  flex: 1;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin: 0 0 10px 0;
  display: flex;
  align-items: center;
  gap: 15px;
}

.title-icon {
  font-size: 2rem;
  color: #409eff;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #7f8c8d;
  margin: 0;
  font-weight: 400;
}

.stats-section {
  display: flex;
  gap: 20px;
}

.stat-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px 25px;
  border-radius: 12px;
  text-align: center;
  min-width: 100px;
  box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-number {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 0.9rem;
  opacity: 0.9;
}

/* 内容区域样式 */
.section-container {
  max-width: 1200px;
  margin: 0 auto 30px auto;
  padding: 0 40px;
}

.section-card {
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  border: none;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.section-icon {
  font-size: 1.5rem;
  color: #409eff;
}

.section-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #2c3e50;
}

.header-right {
  display: flex;
  gap: 10px;
}

/* 表格容器 */
.table-container {
  padding: 0;
}

/* 表格单元格样式 */
.name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.name-icon {
  color: #409eff;
  font-size: 1.1rem;
}

.key-cell {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.key-preview {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  background: #f8f9fa;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.85rem;
  color: #495057;
  border: 1px solid #e9ecef;
}

.url-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.method-tag {
  font-weight: 600;
  min-width: 50px;
  text-align: center;
}

.url-text {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.9rem;
  color: #495057;
}

.key-info {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #409eff;
}

.key-icon {
  font-size: 0.9rem;
}

.no-key {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #9ca3af;
  font-size: 0.9rem;
}

.action-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
}

/* 原有的样式保留 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.headers-container,
.params-container {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 10px;
  background-color: #fafafa;
}

.header-item,
.param-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.test-result {
  padding: 20px;
}

.result-header {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.result-content h4 {
  margin-bottom: 10px;
  margin-top: 20px;
}

.result-content pre {
  background-color: #f5f5f5;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
  max-height: 300px;
  overflow-y: auto;
}

.text-gray-400 {
  color: #9ca3af;
}

.form-help-text {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: 5px;
  font-size: 12px;
  color: #909399;
  line-height: 1.4;
}

.form-help-text .el-icon {
  font-size: 14px;
  color: #409eff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-header {
    padding: 20px;
  }
  
  .header-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
  
  .stats-section {
    justify-content: center;
  }
  
  .section-container {
    padding: 0 20px;
  }
  
  .section-header {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .page-title {
    font-size: 2rem;
  }
  
  .stat-card {
    min-width: 80px;
    padding: 15px 20px;
  }
  
  .stat-number {
    font-size: 1.5rem;
  }
}
</style> 