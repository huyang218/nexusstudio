<template>
  <div class="rpa-module">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>RPA自动化管理</span>
              <el-button type="primary" @click="showCreateDialog = true">
                新建RPA流程
              </el-button>
            </div>
          </template>
          
          <el-table :data="rpaList" style="width: 100%">
            <el-table-column prop="name" label="流程名称" width="200" />
            <el-table-column prop="description" label="描述" />
            <el-table-column prop="type" label="类型" width="120">
              <template #default="scope">
                <el-tag :type="getTypeColor(scope.row.type)">
                  {{ scope.row.type }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.status === 'running' ? 'success' : 'info'">
                  {{ scope.row.status === 'running' ? '运行中' : '已停止' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="320">
              <template #default="scope">
                <el-button size="small" @click="runRpa(scope.row)">运行</el-button>
                <el-button size="small" type="warning" @click="stopRpa(scope.row)">停止</el-button>
                <el-button size="small" type="info" @click="showLogs(scope.row)">日志</el-button>
                <el-button size="small" type="success" @click="showHistory(scope.row)">历史</el-button>
                <el-button size="small" type="primary" @click="editRpa(scope.row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteRpa(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 创建/编辑RPA对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editingRpa ? '编辑RPA流程' : '新建RPA流程'"
      width="700px"
    >
      <el-form :model="rpaForm" label-width="100px">
        <el-form-item label="流程名称">
          <el-input v-model="rpaForm.name" placeholder="请输入流程名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="rpaForm.description" type="textarea" :rows="3" placeholder="请输入流程描述" />
        </el-form-item>
        <el-form-item label="流程类型">
          <el-select v-model="rpaForm.type" placeholder="请选择流程类型">
            <el-option label="网页自动化" value="web" />
            <el-option label="浏览器自动化" value="browser" />
            <el-option label="桌面应用" value="desktop" />
            <el-option label="数据处理" value="data" />
            <el-option label="文件操作" value="file" />
          </el-select>
        </el-form-item>
        <el-form-item label="脚本内容">
          <el-input
            v-model="rpaForm.script"
            type="textarea"
            :rows="10"
            placeholder="请输入RPA脚本内容"
          />
        </el-form-item>
        <el-form-item label="定时执行">
          <el-switch v-model="rpaForm.scheduled" />
        </el-form-item>
        <el-form-item v-if="rpaForm.scheduled" label="执行时间">
          <el-time-picker v-model="rpaForm.schedule_time" format="HH:mm" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCreateDialog = false">取消</el-button>
          <el-button type="primary" @click="saveRpa">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 执行结果对话框 -->
    <el-dialog v-model="showResultDialog" title="执行结果" width="900px">
      <div class="result-content">
        <div class="result-header">
          <span>流程: {{ currentRpa?.name }}</span>
          <div class="result-status">
            <span>执行状态: </span>
            <el-tag :type="executionResult.success ? 'success' : 'danger'">
              {{ executionResult.success ? '成功' : '失败' }}
            </el-tag>
          </div>
        </div>
        <div class="result-body">
          <div class="output-section">
            <h4>标准输出:</h4>
            <pre class="output-content">{{ executionResult.output }}</pre>
          </div>
          <div v-if="executionResult.error" class="output-section">
            <h4>错误输出:</h4>
            <pre class="error-content">{{ executionResult.error }}</pre>
          </div>
          <div class="execution-info">
            <p><strong>执行时间:</strong> {{ executionResult.execution_time }}ms</p>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 执行日志对话框 -->
    <el-dialog v-model="showLogDialog" title="执行日志" width="800px">
      <div class="log-content">
        <div class="log-header">
          <span>流程: {{ currentRpa?.name }}</span>
          <el-button size="small" @click="refreshLogs">刷新</el-button>
        </div>
        <div class="log-list">
          <div v-for="log in logs" :key="log.id" class="log-item">
            <span class="log-time">{{ log.time }}</span>
            <span class="log-level" :class="log.level">{{ log.level }}</span>
            <span class="log-message">{{ log.message }}</span>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 执行历史记录对话框 -->
    <el-dialog v-model="showHistoryDialog" title="执行历史记录" width="1000px">
      <div class="history-content">
        <div class="history-header">
          <span>流程: {{ currentRpa?.name }}</span>
          <el-button size="small" @click="refreshHistory">刷新</el-button>
        </div>
        <div class="history-list">
          <div v-for="record in executionHistory" :key="record.id" class="history-item" @click="viewHistoryDetail(record)">
            <div class="history-item-header">
              <span class="history-time">{{ formatTime(record.started_at) }}</span>
              <div class="history-status">
                <el-tag :type="record.success ? 'success' : 'danger'" size="small">
                  {{ record.success ? '成功' : '失败' }}
                </el-tag>
                <span class="execution-time">{{ record.execution_time }}ms</span>
              </div>
            </div>
            <div class="history-item-body">
              <div class="history-output" v-if="record.output">
                <strong>输出:</strong> {{ truncateText(record.output, 100) }}
              </div>
              <div class="history-error" v-if="record.error">
                <strong>错误:</strong> {{ truncateText(record.error, 100) }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 历史记录详情对话框 -->
    <el-dialog v-model="showHistoryDetailDialog" title="执行详情" width="900px">
      <div class="history-detail-content" v-if="selectedHistoryRecord">
        <div class="detail-header">
          <div class="detail-info">
            <p><strong>执行时间:</strong> {{ formatTime(selectedHistoryRecord.started_at) }}</p>
            <p><strong>完成时间:</strong> {{ formatTime(selectedHistoryRecord.finished_at) }}</p>
            <p><strong>耗时:</strong> {{ selectedHistoryRecord.execution_time }}ms</p>
            <p><strong>状态:</strong> 
              <el-tag :type="selectedHistoryRecord.success ? 'success' : 'danger'">
                {{ selectedHistoryRecord.success ? '成功' : '失败' }}
              </el-tag>
            </p>
          </div>
        </div>
        <div class="detail-body">
          <div class="output-section" v-if="selectedHistoryRecord.output">
            <h4>标准输出:</h4>
            <pre class="output-content">{{ selectedHistoryRecord.output }}</pre>
          </div>
          <div class="error-section" v-if="selectedHistoryRecord.error">
            <h4>错误输出:</h4>
            <pre class="error-content">{{ selectedHistoryRecord.error }}</pre>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:5001'

interface RpaItem {
  id: string
  name: string
  description: string
  type: string
  script: string
  status: string
  scheduled: boolean
  schedule_time: string
  created_at: string
  updated_at: string
  last_run: string
  next_run: string
}

interface LogItem {
  id: string
  time: string
  level: string
  message: string
  details: string
}

interface HistoryRecord {
  id: string
  process_id: string
  execution_time: number
  success: boolean
  output: string
  error: string
  started_at: string
  finished_at: string
  logs: string
}

const rpaList = ref<RpaItem[]>([])

const showCreateDialog = ref(false)
const showLogDialog = ref(false)
const showResultDialog = ref(false)
const showHistoryDialog = ref(false)
const showHistoryDetailDialog = ref(false)
const editingRpa = ref<RpaItem | null>(null)
const currentRpa = ref<RpaItem | null>(null)
const selectedHistoryRecord = ref<HistoryRecord | null>(null)

const rpaForm = reactive({
  name: '',
  description: '',
  type: 'web',
  script: '',
  scheduled: false,
  schedule_time: ''
})

const logs = ref<LogItem[]>([])
const executionHistory = ref<HistoryRecord[]>([])

// 执行结果
const executionResult = reactive({
  success: true,
  output: '',
  error: '',
  execution_time: 0
})

// 加载RPA流程列表
const loadRpaProcesses = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/rpa/processes`)
    if (response.data.success) {
      rpaList.value = response.data.data
    }
  } catch (error) {
    console.error('加载RPA流程失败:', error)
    ElMessage.error('加载RPA流程失败')
  }
}

const getTypeColor = (type: string) => {
  const colors: Record<string, string> = {
    web: 'primary',
    browser: 'danger',
    desktop: 'success',
    data: 'warning',
    file: 'info'
  }
  return colors[type] || 'info'
}

const runRpa = async (rpa: RpaItem) => {
  try {
    currentRpa.value = rpa
    rpa.status = 'running'
    
    const response = await axios.post(`${API_BASE_URL}/api/rpa/processes/${rpa.id}/execute`)
    if (response.data.success) {
      const result = response.data.data
      
      // 更新执行结果
      executionResult.success = result.success
      executionResult.output = result.output
      executionResult.error = result.error
      executionResult.execution_time = result.execution_time
      
      // 更新流程状态
      rpa.status = 'stopped'
      rpa.last_run = new Date().toLocaleString()
      
      // 显示执行结果对话框
      showResultDialog.value = true
      
      if (result.success) {
        ElMessage.success(`执行成功，耗时: ${result.execution_time}ms`)
      } else {
        ElMessage.error(`执行失败: ${result.error}`)
      }
    } else {
      rpa.status = 'stopped'
      ElMessage.error(response.data.error || '启动失败')
    }
  } catch (error) {
    rpa.status = 'stopped'
    executionResult.success = false
    executionResult.error = '执行失败: ' + (error as Error).message
    showResultDialog.value = true
    ElMessage.error('启动失败')
  }
}

const stopRpa = async (rpa: RpaItem) => {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/rpa/processes/${rpa.id}/stop`)
    if (response.data.success) {
      rpa.status = 'stopped'
      ElMessage.success('RPA流程已停止')
    } else {
      ElMessage.error(response.data.error || '停止失败')
    }
  } catch (error) {
    ElMessage.error('停止失败')
  }
}

const editRpa = (rpa: RpaItem) => {
  editingRpa.value = rpa
  Object.assign(rpaForm, rpa)
  showCreateDialog.value = true
}

const deleteRpa = async (rpa: RpaItem) => {
  try {
    const response = await axios.delete(`${API_BASE_URL}/api/rpa/processes/${rpa.id}`)
    if (response.data.success) {
      await loadRpaProcesses() // 重新加载数据
      ElMessage.success('删除成功')
    } else {
      ElMessage.error(response.data.error || '删除失败')
    }
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

const saveRpa = async () => {
  try {
    if (editingRpa.value) {
      // 更新RPA流程
      const response = await axios.put(`${API_BASE_URL}/api/rpa/processes/${editingRpa.value.id}`, rpaForm)
      if (response.data.success) {
        await loadRpaProcesses() // 重新加载数据
        ElMessage.success('编辑成功')
      }
    } else {
      // 创建新RPA流程
      const response = await axios.post(`${API_BASE_URL}/api/rpa/processes`, rpaForm)
      if (response.data.success) {
        await loadRpaProcesses() // 重新加载数据
        ElMessage.success('创建成功')
      }
    }
    
    showCreateDialog.value = false
    editingRpa.value = null
    // 重置表单
    Object.assign(rpaForm, {
      name: '',
      description: '',
      type: 'web',
      script: '',
      scheduled: false,
      schedule_time: ''
    })
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const refreshLogs = async () => {
  if (!currentRpa.value) return
  
  try {
    const response = await axios.get(`${API_BASE_URL}/api/rpa/processes/${currentRpa.value.id}/logs`)
    if (response.data.success) {
      logs.value = response.data.data
      ElMessage.success('日志已刷新')
    }
  } catch (error) {
    ElMessage.error('刷新日志失败')
  }
}

const showLogs = async (rpa: RpaItem) => {
  currentRpa.value = rpa
  await refreshLogs()
  showLogDialog.value = true
}

const showHistory = async (rpa: RpaItem) => {
  currentRpa.value = rpa
  showHistoryDialog.value = true
  
  try {
    const response = await axios.get(`${API_BASE_URL}/api/rpa/processes/${rpa.id}/history`)
    if (response.data.success) {
      executionHistory.value = response.data.data
    } else {
      ElMessage.error('获取历史记录失败')
    }
  } catch (error) {
    ElMessage.error('获取历史记录失败')
  }
}

const refreshHistory = async () => {
  if (!currentRpa.value) return
  
  try {
    const response = await axios.get(`${API_BASE_URL}/api/rpa/processes/${currentRpa.value.id}/history`)
    if (response.data.success) {
      executionHistory.value = response.data.data
      ElMessage.success('历史记录已刷新')
    }
  } catch (error) {
    ElMessage.error('刷新历史记录失败')
  }
}

const viewHistoryDetail = (record: HistoryRecord) => {
  selectedHistoryRecord.value = record
  showHistoryDetailDialog.value = true
}

const formatTime = (timestamp: string) => {
  return new Date(timestamp).toLocaleString()
}

const truncateText = (text: string, maxLength: number) => {
  if (text.length <= maxLength) {
    return text
  }
  return text.substring(0, maxLength) + '...'
}

onMounted(async () => {
  await loadRpaProcesses()
})
</script>

<style scoped>
.rpa-module {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.log-content {
  padding: 20px;
}

.log-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eee;
}

.log-list {
  max-height: 400px;
  overflow-y: auto;
}

.log-item {
  display: flex;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f5f5f5;
}

.log-time {
  width: 150px;
  color: #666;
  font-size: 12px;
}

.log-level {
  width: 80px;
  padding: 2px 8px;
  border-radius: 3px;
  font-size: 12px;
  text-align: center;
}

.log-level.INFO {
  background-color: #e1f3d8;
  color: #67c23a;
}

.log-level.SUCCESS {
  background-color: #f0f9ff;
  color: #409eff;
}

.log-level.ERROR {
  background-color: #fef0f0;
  color: #f56c6c;
}

.log-message {
  flex: 1;
  margin-left: 10px;
}

.result-content {
  padding: 20px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eee;
}

.result-status {
  display: flex;
  align-items: center;
  gap: 10px;
}

.output-section {
  margin-bottom: 20px;
}

.output-section h4 {
  margin-bottom: 10px;
  color: #303133;
}

.output-content {
  background-color: #f5f5f5;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.error-content {
  background-color: #fef0f0;
  color: #f56c6c;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.execution-info {
  background-color: #f0f9ff;
  padding: 15px;
  border-radius: 4px;
  border-left: 4px solid #409eff;
}

.execution-info p {
  margin: 5px 0;
}

/* 历史记录样式 */
.history-content {
  padding: 20px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eee;
}

.history-list {
  max-height: 500px;
  overflow-y: auto;
}

.history-item {
  padding: 15px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.history-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}

.history-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.history-time {
  color: #606266;
  font-size: 14px;
}

.history-status {
  display: flex;
  align-items: center;
  gap: 10px;
}

.execution-time {
  color: #909399;
  font-size: 12px;
}

.history-item-body {
  font-size: 13px;
}

.history-output {
  margin-bottom: 5px;
  color: #606266;
}

.history-error {
  color: #f56c6c;
}

/* 历史记录详情样式 */
.history-detail-content {
  padding: 20px;
}

.detail-header {
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.detail-info p {
  margin: 8px 0;
  color: #606266;
}

.detail-body {
  margin-top: 20px;
}

.error-section {
  margin-top: 20px;
}
</style> 