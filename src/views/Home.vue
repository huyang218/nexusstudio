<template>
  <div class="home">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>My Tools Assistant</span>
              <div class="license-status">
                <el-tag :type="licenseValid ? 'success' : 'danger'" size="small">
                  {{ licenseValid ? '已授权' : '未授权' }}
                </el-tag>
                <el-button v-if="!licenseValid" type="primary" size="small" @click="$router.push('/license')">
                  激活授权
                </el-button>
              </div>
            </div>
          </template>
          
          <div class="module-grid">
            <el-card class="module-card" @click="$router.push('/modules/api')">
              <div class="module-icon">
                <el-icon size="40"><Connection /></el-icon>
              </div>
              <h3>API管理</h3>
              <p>API密钥管理、配置管理和测试功能</p>
            </el-card>
            
            <el-card class="module-card" @click="$router.push('/modules/scripts')">
              <div class="module-icon">
                <el-icon size="40"><Document /></el-icon>
              </div>
              <h3>脚本管理</h3>
              <p>本地脚本执行、多语言支持和环境配置</p>
            </el-card>
            
            <el-card class="module-card" @click="$router.push('/modules/rpa')">
              <div class="module-icon">
                <el-icon size="40"><Setting /></el-icon>
              </div>
              <h3>RPA自动化</h3>
              <p>网页自动化、浏览器自动化和流程管理</p>
            </el-card>
            
            <el-card class="module-card" @click="$router.push('/license')">
              <div class="module-icon">
                <el-icon size="40"><Key /></el-icon>
              </div>
              <h3>授权管理</h3>
              <p>授权状态查看、激活和管理</p>
            </el-card>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { 
  Connection, 
  Document, 
  Setting, 
  Key
} from '@element-plus/icons-vue'

const licenseValid = ref(false)

onMounted(async () => {
  await checkLicenseStatus()
})

const checkLicenseStatus = async () => {
  try {
    const response = await fetch('http://localhost:5001/api/license/status')
    const data = await response.json()
    licenseValid.value = data.success && data.data.valid
  } catch (error) {
    console.error('检查授权状态失败:', error)
    licenseValid.value = false
  }
}
</script>

<style scoped>
.home {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.license-status {
  display: flex;
  align-items: center;
  gap: 10px;
}

.module-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.module-card {
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: center;
  padding: 20px;
}

.module-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.module-icon {
  margin-bottom: 15px;
  color: #409eff;
}

.module-card h3 {
  margin: 10px 0;
  color: #303133;
}

.module-card p {
  color: #606266;
  font-size: 14px;
  line-height: 1.5;
}
</style> 