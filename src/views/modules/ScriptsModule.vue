<template>
  <div class="scripts-module">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>本地脚本管理</span>
              <el-button type="primary" @click="createNewScript">
                新建脚本
              </el-button>
            </div>
          </template>
          
          <el-table :data="scriptsList" style="width: 100%">
            <el-table-column prop="name" label="脚本名称" width="200" />
            <el-table-column prop="description" label="描述" />
            <el-table-column prop="language" label="语言" width="100">
              <template #default="scope">
                <el-tag :type="getLanguageColor(scope.row.language)">
                  {{ scope.row.language }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="lastRun" label="最后执行" width="150" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.status === 'running' ? 'success' : 'info'">
                  {{ scope.row.status === 'running' ? '执行中' : '就绪' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200">
              <template #default="scope">
                <el-button size="small" @click="runScript(scope.row)">执行</el-button>
                <el-button size="small" type="primary" @click="editScript(scope.row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteScript(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 创建/编辑脚本对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editingScript ? '编辑脚本' : '新建脚本'"
      width="800px"
    >
      <el-form :model="scriptForm" label-width="100px">
        <el-form-item label="脚本名称">
          <el-input v-model="scriptForm.name" placeholder="请输入脚本名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="scriptForm.description" type="textarea" :rows="3" placeholder="请输入脚本描述" />
        </el-form-item>
        <el-form-item label="脚本语言">
          <el-select v-model="scriptForm.language" placeholder="请选择脚本语言">
            <el-option label="Python" value="python" />
            <el-option label="JavaScript" value="javascript" />
            <el-option label="Shell" value="shell" />
            <el-option label="Batch" value="batch" />
          </el-select>
        </el-form-item>
        <el-form-item label="脚本内容">
          <el-input
            v-model="scriptForm.content"
            type="textarea"
            :rows="15"
            placeholder="请输入脚本内容"
          />
        </el-form-item>
        <el-form-item label="工作目录">
          <el-input v-model="scriptForm.workingDir" placeholder="请输入工作目录 (可选)" />
        </el-form-item>
        <el-form-item label="参数">
          <el-input v-model="scriptForm.args" placeholder="请输入脚本参数 (可选)" />
        </el-form-item>
        
        <!-- 环境配置 -->
        <el-form-item label="环境配置">
          <el-card class="environment-config">
            <template #header>
              <span>环境依赖配置</span>
            </template>
            
            <!-- Python环境配置 -->
            <div v-if="scriptForm.language === 'python'">
              <el-checkbox v-model="environmentForm.use_virtual_env">
                使用虚拟环境
              </el-checkbox>
              <div v-if="environmentForm.use_virtual_env" style="margin-top: 10px;">
                <el-input
                  v-model="environmentForm.requirements"
                  type="textarea"
                  :rows="3"
                  placeholder="请输入Python包依赖，每行一个包名，例如：&#10;requests&#10;numpy&#10;pandas"
                />
              </div>
            </div>
            
            <!-- JavaScript环境配置 -->
            <div v-if="scriptForm.language === 'javascript'">
              <el-checkbox v-model="environmentForm.use_npm">
                使用npm包管理
              </el-checkbox>
              <div v-if="environmentForm.use_npm" style="margin-top: 10px;">
                <el-input
                  v-model="environmentForm.packages"
                  type="textarea"
                  :rows="3"
                  placeholder="请输入npm包依赖，每行一个包名，例如：&#10;axios&#10;lodash&#10;express@4.18.2"
                />
              </div>
            </div>
          </el-card>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCreateDialog = false">取消</el-button>
          <el-button type="primary" @click="saveScript">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 执行参数输入对话框 -->
    <el-dialog v-model="showExecuteDialog" title="执行脚本" width="600px">
      <div class="execute-content">
        <div class="script-info">
          <h4>脚本信息</h4>
          <p><strong>名称:</strong> {{ currentScript?.name }}</p>
          <p><strong>语言:</strong> {{ currentScript?.language }}</p>
          <p><strong>描述:</strong> {{ currentScript?.description }}</p>
        </div>
        
        <div class="parameters-section">
          <h4>执行参数</h4>
          
          <!-- 文本参数 -->
          <el-form-item label="文本参数">
            <el-input
              v-model="executeParams.textArgs"
              type="textarea"
              :rows="3"
              placeholder="请输入文本参数，多个参数用空格分隔"
            />
          </el-form-item>
          
          <!-- 文件参数 -->
          <el-form-item label="文件参数">
            <div class="file-params">
              <div v-for="(file, index) in executeParams.files" :key="index" class="file-item">
                <el-input
                  v-model="file.name"
                  placeholder="参数名 (例如: input_file)"
                  style="width: 150px; margin-right: 10px;"
                />
                <el-upload
                  :auto-upload="false"
                  :show-file-list="false"
                  :on-change="(fileInfo) => handleFileChange(fileInfo, index)"
                >
                  <el-button size="small" type="primary">选择文件</el-button>
                </el-upload>
                <span v-if="file.file" class="file-name">{{ file.file.name }}</span>
                <el-button 
                  size="small" 
                  type="danger" 
                  @click="removeFile(index)"
                  style="margin-left: 10px;"
                >
                  删除
                </el-button>
              </div>
              <el-button 
                size="small" 
                type="primary" 
                @click="addFile"
                style="margin-top: 10px;"
              >
                添加文件参数
              </el-button>
            </div>
          </el-form-item>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showExecuteDialog = false">取消</el-button>
          <el-button type="primary" @click="executeScriptWithParams">执行</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 执行结果对话框 -->
    <el-dialog v-model="showResultDialog" title="执行结果" width="900px">
      <div class="result-content">
        <div class="result-header">
          <span>脚本: {{ currentScript?.name }}</span>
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
            <pre class="output-content">{{ executionResult.stdout }}</pre>
          </div>
          <div v-if="executionResult.stderr" class="output-section">
            <h4>错误输出:</h4>
            <pre class="error-content">{{ executionResult.stderr }}</pre>
          </div>
          <div class="execution-info">
            <p><strong>执行时间:</strong> {{ executionResult.executionTime }}ms</p>
            <p><strong>退出码:</strong> {{ executionResult.exitCode }}</p>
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

interface ScriptItem {
  id: string
  name: string
  description: string
  language: string
  content: string
  workingDir: string
  args: string
  lastRun: string
  status: string
  environment_config?: string
}

interface ExecutionResult {
  success: boolean
  stdout: string
  stderr: string
  exitCode: number
  executionTime: number
}

const scriptsList = ref<ScriptItem[]>([])

// 加载脚本列表
const loadScripts = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/scripts`)
    if (response.data.success) {
      scriptsList.value = response.data.data
    }
  } catch (error) {
    console.error('加载脚本失败:', error)
    ElMessage.error('加载脚本失败')
  }
}

const showCreateDialog = ref(false)
const showResultDialog = ref(false)
const showExecuteDialog = ref(false)
const editingScript = ref<ScriptItem | null>(null)
const currentScript = ref<ScriptItem | null>(null)

const scriptForm = reactive({
  name: '',
  description: '',
  language: 'python',
  content: '',
  workingDir: '',
  args: '',
  environment_config: ''
})

// 环境配置表单
const environmentForm = reactive({
  use_virtual_env: false,
  requirements: '',
  use_npm: false,
  packages: ''
})

const executionResult = reactive<ExecutionResult>({
  success: true,
  stdout: '',
  stderr: '',
  exitCode: 0,
  executionTime: 0
})

// 执行参数
const executeParams = reactive({
  textArgs: '',
  files: [] as Array<{name: string, file: File | null}>
})

const getLanguageColor = (language: string) => {
  const colors: Record<string, string> = {
    python: 'success',
    javascript: 'warning',
    shell: 'primary',
    batch: 'info'
  }
  return colors[language] || 'info'
}

const runScript = async (script: ScriptItem) => {
  currentScript.value = script
  // 重置执行参数
  executeParams.textArgs = ''
  executeParams.files = []
  showExecuteDialog.value = true
}

const addFile = () => {
  executeParams.files.push({ name: '', file: null })
}

const removeFile = (index: number) => {
  executeParams.files.splice(index, 1)
}

const handleFileChange = (fileInfo: any, index: number) => {
  executeParams.files[index].file = fileInfo.raw
}

const executeScriptWithParams = async () => {
  try {
    if (!currentScript.value) return
    
    currentScript.value.status = 'running'
    
    // 准备FormData
    const formData = new FormData()
    formData.append('text_args', executeParams.textArgs)
    
    // 添加文件参数
    executeParams.files.forEach((fileParam, index) => {
      if (fileParam.file && fileParam.name) {
        formData.append(`file_${index}`, fileParam.file)
        formData.append(`file_name_${index}`, fileParam.name)
      }
    })
    
    // 调用后端API执行脚本
    const response = await axios.post(
      `${API_BASE_URL}/api/scripts/${currentScript.value.id}/execute`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
    )
    
    if (response.data.success) {
      const result = response.data.data
      executionResult.success = result.success
      executionResult.stdout = result.stdout
      executionResult.stderr = result.stderr
      executionResult.exitCode = result.exit_code
      executionResult.executionTime = result.execution_time
      
      currentScript.value.status = 'ready'
      currentScript.value.lastRun = new Date().toLocaleString()
      
      showExecuteDialog.value = false
      showResultDialog.value = true
      ElMessage.success('脚本执行完成')
    } else {
      throw new Error(response.data.error || '执行失败')
    }
  } catch (error) {
    if (currentScript.value) {
      currentScript.value.status = 'ready'
    }
    executionResult.success = false
    executionResult.stderr = '脚本执行失败: ' + (error as Error).message
    showExecuteDialog.value = false
    showResultDialog.value = true
    ElMessage.error('脚本执行失败')
  }
}

const editScript = (script: ScriptItem) => {
  editingScript.value = script
  Object.assign(scriptForm, script)
  
  // 加载环境配置
  if (script.environment_config) {
    try {
      const envConfig = JSON.parse(script.environment_config)
      if (script.language === 'python' && envConfig.use_virtual_env) {
        environmentForm.use_virtual_env = true
        environmentForm.requirements = Array.isArray(envConfig.requirements) 
          ? envConfig.requirements.join('\n') 
          : ''
      } else if (script.language === 'javascript' && envConfig.use_npm) {
        environmentForm.use_npm = true
        environmentForm.packages = Array.isArray(envConfig.packages) 
          ? envConfig.packages.join('\n') 
          : ''
      }
    } catch (e) {
      console.error('解析环境配置失败:', e)
    }
  }
  
  showCreateDialog.value = true
}

const deleteScript = async (script: ScriptItem) => {
  try {
    const response = await axios.delete(`${API_BASE_URL}/api/scripts/${script.id}`)
    if (response.data.success) {
      await loadScripts() // 重新加载数据
      ElMessage.success('删除成功')
    }
  } catch (error) {
    console.error('删除脚本失败:', error)
    ElMessage.error('删除失败')
  }
}

const createNewScript = () => {
  // 重置表单数据
  Object.assign(scriptForm, {
    name: '',
    description: '',
    language: 'python',
    content: '',
    workingDir: '',
    args: '',
    environment_config: ''
  })
  
  // 重置环境配置
  Object.assign(environmentForm, {
    use_virtual_env: false,
    requirements: '',
    use_npm: false,
    packages: ''
  })
  
  editingScript.value = null
  showCreateDialog.value = true
}

const saveScript = async () => {
  try {
    // 处理环境配置
    const envConfig: any = {}
    
    if (scriptForm.language === 'python' && environmentForm.use_virtual_env) {
      envConfig.use_virtual_env = true
      envConfig.requirements = environmentForm.requirements.split('\n').filter(pkg => pkg.trim())
    } else if (scriptForm.language === 'javascript' && environmentForm.use_npm) {
      envConfig.use_npm = true
      envConfig.packages = environmentForm.packages.split('\n').filter(pkg => pkg.trim())
    }
    
    const scriptData = {
      ...scriptForm,
      environment_config: JSON.stringify(envConfig)
    }
    
    if (editingScript.value) {
      // 更新脚本
      const response = await axios.put(`${API_BASE_URL}/api/scripts/${editingScript.value.id}`, scriptData)
      if (response.data.success) {
        await loadScripts() // 重新加载数据
        ElMessage.success('编辑成功')
      }
    } else {
      // 创建新脚本
      const response = await axios.post(`${API_BASE_URL}/api/scripts`, scriptData)
      if (response.data.success) {
        await loadScripts() // 重新加载数据
        ElMessage.success('创建成功')
      }
    }
    
    showCreateDialog.value = false
    editingScript.value = null
  } catch (error) {
    console.error('保存脚本失败:', error)
    ElMessage.error('保存失败')
  }
}

onMounted(async () => {
  await loadScripts()
})
</script>

<style scoped>
.scripts-module {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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
}

.error-content {
  background-color: #fef0f0;
  color: #f56c6c;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
  font-family: 'Courier New', monospace;
  font-size: 12px;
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

.environment-config {
  margin-top: 10px;
}

.environment-config .el-card__header {
  padding: 10px 20px;
  background-color: #f5f7fa;
}

.environment-config .el-checkbox {
  margin-bottom: 10px;
}

.execute-content {
  padding: 20px;
}

.script-info {
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.script-info h4 {
  margin-bottom: 10px;
  color: #303133;
}

.script-info p {
  margin: 5px 0;
  color: #606266;
}

.parameters-section {
  margin-top: 20px;
}

.parameters-section h4 {
  margin-bottom: 15px;
  color: #303133;
}

.file-params {
  margin-top: 10px;
}

.file-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  padding: 10px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background-color: #fafafa;
}

.file-name {
  margin-left: 10px;
  color: #409eff;
  font-size: 12px;
}
</style> 