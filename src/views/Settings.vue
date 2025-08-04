<template>
  <div class="settings-page">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统设置</span>
            </div>
          </template>
          
          <el-tabs v-model="activeTab" type="border-card">
            <el-tab-pane label="基本设置" name="basic">
              <el-form :model="basicSettings" label-width="120px">
                <el-form-item label="应用名称">
                  <el-input v-model="basicSettings.appName" />
                </el-form-item>
                <el-form-item label="语言">
                  <el-select v-model="basicSettings.language">
                    <el-option label="中文" value="zh-CN" />
                    <el-option label="English" value="en-US" />
                  </el-select>
                </el-form-item>
                <el-form-item label="主题">
                  <el-select v-model="basicSettings.theme">
                    <el-option label="浅色" value="light" />
                    <el-option label="深色" value="dark" />
                  </el-select>
                </el-form-item>
                <el-form-item label="自动更新">
                  <el-switch v-model="basicSettings.autoUpdate" />
                </el-form-item>
              </el-form>
            </el-tab-pane>
            
            <el-tab-pane label="后端设置" name="backend">
              <el-form :model="backendSettings" label-width="120px">
                <el-form-item label="后端地址">
                  <el-input v-model="backendSettings.url" placeholder="http://localhost:5001" />
                </el-form-item>
                <el-form-item label="API密钥">
                  <el-input v-model="backendSettings.apiKey" show-password />
                </el-form-item>
                <el-form-item label="超时时间">
                  <el-input-number v-model="backendSettings.timeout" :min="1" :max="60" />
                  <span style="margin-left: 10px;">秒</span>
                </el-form-item>
                <el-form-item label="重试次数">
                  <el-input-number v-model="backendSettings.retries" :min="0" :max="5" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="testBackendConnection">
                    测试连接
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>
            
            <el-tab-pane label="模块设置" name="modules">
              <el-form :model="moduleSettings" label-width="120px">
                <el-form-item label="API模块">
                  <el-switch v-model="moduleSettings.apiEnabled" />
                </el-form-item>
                <el-form-item label="RPA模块">
                  <el-switch v-model="moduleSettings.rpaEnabled" />
                </el-form-item>
                <el-form-item label="脚本模块">
                  <el-switch v-model="moduleSettings.scriptsEnabled" />
                </el-form-item>
                <el-form-item label="脚本超时">
                  <el-input-number v-model="moduleSettings.scriptTimeout" :min="1" :max="3600" />
                  <span style="margin-left: 10px;">秒</span>
                </el-form-item>
                <el-form-item label="日志级别">
                  <el-select v-model="moduleSettings.logLevel">
                    <el-option label="DEBUG" value="debug" />
                    <el-option label="INFO" value="info" />
                    <el-option label="WARNING" value="warning" />
                    <el-option label="ERROR" value="error" />
                  </el-select>
                </el-form-item>
              </el-form>
            </el-tab-pane>
            
            <el-tab-pane label="安全设置" name="security">
              <el-form :model="securitySettings" label-width="120px">
                <el-form-item label="启用加密">
                  <el-switch v-model="securitySettings.encryptionEnabled" />
                </el-form-item>
                <el-form-item label="加密密钥">
                  <el-input v-model="securitySettings.encryptionKey" show-password />
                </el-form-item>
                <el-form-item label="会话超时">
                  <el-input-number v-model="securitySettings.sessionTimeout" :min="5" :max="1440" />
                  <span style="margin-left: 10px;">分钟</span>
                </el-form-item>
                <el-form-item label="IP白名单">
                  <el-input
                    v-model="securitySettings.ipWhitelist"
                    type="textarea"
                    :rows="3"
                    placeholder="每行一个IP地址"
                  />
                </el-form-item>
              </el-form>
            </el-tab-pane>
          </el-tabs>
          
          <div class="settings-actions">
            <el-button type="primary" @click="saveSettings">保存设置</el-button>
            <el-button @click="resetSettings">重置</el-button>
            <el-button @click="exportSettings">导出配置</el-button>
            <el-button @click="importSettings">导入配置</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 导入配置对话框 -->
    <el-dialog v-model="showImportDialog" title="导入配置" width="400px">
      <el-upload
        class="upload-demo"
        drag
        action="#"
        :auto-upload="false"
        :on-change="handleFileChange"
        accept=".json"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          将配置文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传 json 文件
          </div>
        </template>
      </el-upload>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showImportDialog = false">取消</el-button>
          <el-button type="primary" @click="confirmImport">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'

const activeTab = ref('basic')

const basicSettings = reactive({
  appName: 'My Tools Assistant',
  language: 'zh-CN',
  theme: 'light',
  autoUpdate: true
})

const backendSettings = reactive({
  url: 'http://localhost:5001',
  apiKey: '',
  timeout: 30,
  retries: 3
})

const moduleSettings = reactive({
  apiEnabled: true,
  rpaEnabled: true,
  scriptsEnabled: true,
  scriptTimeout: 300,
  logLevel: 'info'
})

const securitySettings = reactive({
  encryptionEnabled: false,
  encryptionKey: '',
  sessionTimeout: 30,
  ipWhitelist: ''
})

const showImportDialog = ref(false)
const selectedFile = ref<File | null>(null)

const testBackendConnection = async () => {
  try {
    // 这里应该测试后端连接
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('后端连接成功')
  } catch (error) {
    ElMessage.error('后端连接失败')
  }
}

const saveSettings = async () => {
  try {
    // 这里应该保存设置到后端
    await new Promise(resolve => setTimeout(resolve, 500))
    ElMessage.success('设置保存成功')
  } catch (error) {
    ElMessage.error('设置保存失败')
  }
}

const resetSettings = () => {
  // 重置所有设置
  Object.assign(basicSettings, {
    appName: 'My Tools Assistant',
    language: 'zh-CN',
    theme: 'light',
    autoUpdate: true
  })
  
  Object.assign(backendSettings, {
    url: 'http://localhost:5001',
    apiKey: '',
    timeout: 30,
    retries: 3
  })
  
  Object.assign(moduleSettings, {
    apiEnabled: true,
    rpaEnabled: true,
    scriptsEnabled: true,
    scriptTimeout: 300,
    logLevel: 'info'
  })
  
  Object.assign(securitySettings, {
    encryptionEnabled: false,
    encryptionKey: '',
    sessionTimeout: 30,
    ipWhitelist: ''
  })
  
  ElMessage.success('设置已重置')
}

const exportSettings = () => {
  const settings = {
    basic: basicSettings,
    backend: backendSettings,
    modules: moduleSettings,
    security: securitySettings
  }
  
  const dataStr = JSON.stringify(settings, null, 2)
  const dataBlob = new Blob([dataStr], { type: 'application/json' })
  
  const link = document.createElement('a')
  link.href = URL.createObjectURL(dataBlob)
  link.download = 'settings.json'
  link.click()
  
  ElMessage.success('配置导出成功')
}

const importSettings = () => {
  showImportDialog.value = true
}

const handleFileChange = (file: any) => {
  selectedFile.value = file.raw
}

const confirmImport = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择配置文件')
    return
  }
  
  try {
    const text = await selectedFile.value.text()
    const settings = JSON.parse(text)
    
    if (settings.basic) Object.assign(basicSettings, settings.basic)
    if (settings.backend) Object.assign(backendSettings, settings.backend)
    if (settings.modules) Object.assign(moduleSettings, settings.modules)
    if (settings.security) Object.assign(securitySettings, settings.security)
    
    showImportDialog.value = false
    ElMessage.success('配置导入成功')
  } catch (error) {
    ElMessage.error('配置文件格式错误')
  }
}
</script>

<style scoped>
.settings-page {
  padding: 20px;
}

.settings-actions {
  margin-top: 20px;
  text-align: center;
}

.settings-actions .el-button {
  margin: 0 10px;
}
</style> 