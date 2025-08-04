<template>
  <div class="license-page">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>授权信息</span>
            </div>
          </template>
          
          <div class="license-info">
            <div class="info-item">
              <span class="label">授权状态:</span>
              <el-tag :type="licenseInfo.valid ? 'success' : 'danger'">
                {{ licenseInfo.valid ? '已授权' : '未授权' }}
              </el-tag>
            </div>
            <div class="info-item">
              <span class="label">授权码:</span>
              <span class="value">{{ licenseInfo.key || '未设置' }}</span>
            </div>
            <div class="info-item">
              <span class="label">到期时间:</span>
              <span class="value">{{ licenseInfo.expireDate ? new Date(licenseInfo.expireDate).toLocaleString() : '未知' }}</span>
            </div>
            <div class="info-item">
              <span class="label">剩余天数:</span>
              <span class="value" :class="{ 'expired': licenseInfo.isExpired }">
                {{ licenseInfo.daysRemaining !== undefined ? `${licenseInfo.daysRemaining}天` : '未知' }}
              </span>
            </div>
            <div class="info-item">
              <span class="label">授权类型:</span>
              <span class="value">{{ getLicenseTypeName(licenseInfo.type) || '未知' }}</span>
            </div>
            <div class="info-item">
              <span class="label">机器码:</span>
              <span class="value">{{ licenseInfo.machineCode || '未获取' }}</span>
            </div>
            <div class="info-item" v-if="licenseInfo.features && licenseInfo.features.length > 0">
              <span class="label">授权功能:</span>
              <div class="features-list">
                <el-tag v-for="feature in licenseInfo.features" :key="feature" size="small" type="info" class="feature-tag">
                  {{ getFeatureName(feature) }}
                </el-tag>
              </div>
            </div>
            <div class="info-item" v-if="!licenseInfo.valid">
              <div class="license-warning">
                <el-alert
                  title="授权验证失败"
                  type="warning"
                  :closable="false"
                  show-icon
                >
                  <template #default>
                    <p>软件功能受限，请先激活授权。</p>
                    <p>当前可用的功能：</p>
                    <ul>
                      <li>授权管理</li>
                      <li>系统状态查看</li>
                    </ul>
                  </template>
                </el-alert>
              </div>
            </div>
          </div>
          
          <div class="license-actions">
            <el-button type="primary" @click="showActivateDialog = true">
              激活授权
            </el-button>
            <el-button type="warning" @click="showRenewDialog = true" :disabled="!licenseInfo.key">
              续期授权
            </el-button>
            <el-button @click="refreshLicense">
              刷新状态
            </el-button>
            <el-button type="danger" @click="deactivateLicense" :disabled="!licenseInfo.key">
              停用授权
            </el-button>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>授权历史</span>
            </div>
          </template>
          
          <el-timeline>
            <el-timeline-item
              v-for="(activity, index) in licenseHistory"
              :key="index"
              :timestamp="activity.time"
              :type="activity.type"
            >
              {{ activity.content }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>

    <!-- 激活授权对话框 -->
    <el-dialog v-model="showActivateDialog" title="激活授权" width="500px">
      <el-form :model="activateForm" label-width="100px">
        <el-form-item label="授权码">
          <el-input
            v-model="activateForm.licenseKey"
            placeholder="请输入授权码"
            show-password
          />
        </el-form-item>
        <el-form-item label="机器码">
          <el-input
            v-model="activateForm.machineCode"
            placeholder="机器码"
            readonly
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showActivateDialog = false">取消</el-button>
          <el-button type="primary" @click="activateLicense">激活</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 续期授权对话框 -->
    <el-dialog v-model="showRenewDialog" title="续期授权" width="500px">
      <el-form :model="renewForm" label-width="100px">
        <el-form-item label="授权码">
          <el-input
            v-model="renewForm.licenseKey"
            placeholder="请输入授权码"
            show-password
          />
        </el-form-item>
        <el-form-item label="续期天数">
          <el-input-number v-model="renewForm.days" :min="1" :max="365" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showRenewDialog = false">取消</el-button>
          <el-button type="primary" @click="renewLicense">续期</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:5001'

interface LicenseInfo {
  valid: boolean
  key: string
  expireDate: string
  type: string
  machineCode: string
  features?: string[]
  daysRemaining?: number
  isExpired?: boolean
}

interface LicenseHistory {
  time: string
  content: string
  type: string
}

const licenseInfo = reactive<LicenseInfo>({
  valid: false,
  key: '',
  expireDate: '',
  type: '',
  machineCode: ''
})

const licenseHistory = ref<LicenseHistory[]>([])

const showActivateDialog = ref(false)
const showRenewDialog = ref(false)

const activateForm = reactive({
  licenseKey: '',
  machineCode: ''
})

const renewForm = reactive({
  licenseKey: '',
  days: 365
})

onMounted(() => {
  loadLicenseInfo()
  loadMachineCode()
  loadLicenseHistory()
})

const loadLicenseInfo = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/license/status`)
    if (response.data.success) {
      const data = response.data.data
      licenseInfo.valid = data.valid
      licenseInfo.daysRemaining = data.days_remaining
      licenseInfo.isExpired = data.is_expired
      
      if (data.license_info) {
        licenseInfo.key = data.license_info.license_key
        licenseInfo.expireDate = data.license_info.expire_date
        licenseInfo.type = data.license_info.type
        licenseInfo.machineCode = data.license_info.machine_code
        licenseInfo.features = JSON.parse(data.license_info.features)
      }
    }
  } catch (error) {
    console.error('加载授权信息失败:', error)
  }
}

const loadMachineCode = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/license/machine-code`)
    if (response.data.success) {
      activateForm.machineCode = response.data.data.machine_code
    }
  } catch (error) {
    console.error('获取机器码失败:', error)
  }
}

const loadLicenseHistory = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/license/history`)
    if (response.data.success) {
      licenseHistory.value = response.data.data.map((record: any) => ({
        time: new Date(record.timestamp).toLocaleString(),
        content: record.details,
        type: record.action === 'activate' ? 'success' : 
              record.action === 'deactivate' ? 'danger' : 'primary'
      }))
    }
  } catch (error) {
    console.error('加载授权历史失败:', error)
  }
}

const activateLicense = async () => {
  if (!activateForm.licenseKey) {
    ElMessage.warning('请输入授权码')
    return
  }
  
  try {
    const response = await axios.post(`${API_BASE_URL}/api/license/activate`, {
      license_key: activateForm.licenseKey,
      machine_code: activateForm.machineCode
    })
    
    if (response.data.success) {
      ElMessage.success('授权激活成功')
      showActivateDialog.value = false
      await loadLicenseInfo()
      await loadLicenseHistory()
    } else {
      ElMessage.error(response.data.error || '授权激活失败')
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '授权激活失败')
  }
}

const deactivateLicense = async () => {
  if (!licenseInfo.key) {
    ElMessage.warning('没有可停用的授权')
    return
  }
  
  try {
    const response = await axios.post(`${API_BASE_URL}/api/license/deactivate`, {
      license_key: licenseInfo.key
    })
    
    if (response.data.success) {
      ElMessage.success('授权已停用')
      await loadLicenseInfo()
      await loadLicenseHistory()
    } else {
      ElMessage.error(response.data.error || '停用授权失败')
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '停用授权失败')
  }
}

const renewLicense = async () => {
  if (!renewForm.licenseKey) {
    ElMessage.warning('请输入授权码')
    return
  }
  
  try {
    const response = await axios.post(`${API_BASE_URL}/api/license/renew`, {
      license_key: renewForm.licenseKey,
      days: renewForm.days
    })
    
    if (response.data.success) {
      ElMessage.success(`授权续期${renewForm.days}天成功`)
      showRenewDialog.value = false
      await loadLicenseInfo()
      await loadLicenseHistory()
    } else {
      ElMessage.error(response.data.error || '续期授权失败')
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '续期授权失败')
  }
}

const refreshLicense = async () => {
  try {
    await loadLicenseInfo()
    await loadLicenseHistory()
    ElMessage.success('授权状态已刷新')
  } catch (error) {
    ElMessage.error('刷新失败')
  }
}

const getLicenseTypeName = (type: string) => {
  const typeMap: Record<string, string> = {
    'trial': '试用版',
    'basic': '基础版',
    'pro': '专业版',
    'enterprise': '企业版'
  }
  return typeMap[type] || type
}

const getFeatureName = (feature: string) => {
  const featureMap: Record<string, string> = {
    'basic_api': '基础API管理',
    'basic_scripts': '基础脚本执行',
    'basic_rpa': '基础RPA功能',
    'advanced_rpa': '高级RPA功能',
    'scheduling': '定时任务',
    'multi_user': '多用户支持',
    'api_analytics': 'API分析'
  }
  return featureMap[feature] || feature
}
</script>

<style scoped>
.license-page {
  padding: 20px;
}

.license-info {
  margin-bottom: 20px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f5f5f5;
}

.info-item:last-child {
  border-bottom: none;
}

.label {
  font-weight: bold;
  color: #606266;
}

.value {
  color: #303133;
  font-family: 'Courier New', monospace;
}

.value.expired {
  color: #f56c6c;
  font-weight: bold;
}

.features-list {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 5px;
}

.feature-tag {
  margin-right: 5px;
  margin-bottom: 5px;
}

.license-warning {
  margin-top: 10px;
}

.license-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
  flex-wrap: wrap;
}
</style> 