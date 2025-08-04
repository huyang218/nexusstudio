# My Tools Assistant 授权管理系统

## 概述

My Tools Assistant 现在具备完整的授权管理系统，确保软件在安装和使用时必须导入有效的license才能正常使用。

## 核心功能

### 1. 强制授权验证
- ✅ **启动时检查**：软件启动时自动检查授权状态
- ✅ **API级别验证**：所有需要授权的API请求都会验证授权状态
- ✅ **前端路由守卫**：未授权用户只能访问授权管理页面
- ✅ **功能权限控制**：根据授权类型限制功能访问

### 2. 授权类型和功能

| 类型 | 名称 | 有效期 | 价格 | 功能权限 |
|------|------|--------|------|----------|
| trial | 试用版 | 7-30天 | 免费 | basic_api, basic_scripts |
| basic | 基础版 | 1年 | ¥299/年 | basic_api, basic_scripts, basic_rpa |
| pro | 专业版 | 1年 | ¥599/年 | basic_api, basic_scripts, basic_rpa, advanced_rpa, scheduling |
| enterprise | 企业版 | 1年 | ¥1299/年 | basic_api, basic_scripts, basic_rpa, advanced_rpa, scheduling, multi_user, api_analytics |

### 3. 功能权限映射

| 功能模块 | 所需权限 | 说明 |
|----------|----------|------|
| API管理 | basic_api | API密钥管理、配置管理、测试功能 |
| 脚本管理 | basic_scripts | 本地脚本执行、多语言支持 |
| 基础RPA | basic_rpa | 网页自动化、基础流程 |
| 高级RPA | advanced_rpa | 浏览器自动化、复杂流程 |
| 定时任务 | scheduling | 定时执行RPA流程 |
| 多用户 | multi_user | 多用户支持功能 |
| API分析 | api_analytics | API使用分析功能 |

## 技术实现

### 1. 后端实现

#### License管理模块 (`backend/modules/license_module.py`)
- 机器码生成和绑定
- 授权码生成和验证
- 授权状态检查
- 功能权限控制
- 授权历史记录

#### API中间件 (`backend/app.py`)
```python
@app.before_request
def before_request():
    """请求前检查授权"""
    if not check_license_required():
        return jsonify({
            "success": False,
            "error": "授权验证失败，请先激活授权",
            "code": "LICENSE_REQUIRED"
        }), 403
```

#### 公开路径配置
```python
PUBLIC_PATHS = [
    '/',
    '/api/license/status',
    '/api/license/info',
    '/api/license/machine-code',
    '/api/license/activate',
    '/api/license/history'
]
```

### 2. 前端实现

#### 路由守卫 (`src/router/index.ts`)
```typescript
router.beforeEach(async (to, from, next) => {
  if (!to.meta.requiresAuth) {
    next()
    return
  }
  
  // 检查授权状态
  const response = await fetch('http://localhost:5001/api/license/status')
  const data = await response.json()
  
  if (data.success && data.data.valid) {
    next()
  } else {
    next('/license')
  }
})
```

#### 授权状态显示 (`src/views/Home.vue`)
- 实时显示授权状态
- 未授权时显示激活按钮
- 功能模块访问控制

### 3. 工具脚本

#### License生成器 (`license_generator.py`)
```bash
# 查看授权类型
python license_generator.py --list

# 生成授权码
python license_generator.py --type enterprise --days 365 --machine-code "MACHINE-XXXX-XXXX-XXXX"
```

#### License检查器 (`backend/utils/license_checker.py`)
```bash
# 检查授权状态
python backend/utils/license_checker.py check

# 获取机器码
python backend/utils/license_checker.py machine-code
```

#### 启动脚本 (`start_with_license_check.sh`)
```bash
# 带授权检查的启动
./start_with_license_check.sh
```

## 使用流程

### 1. 软件安装后
1. 获取机器码：`python backend/utils/license_checker.py machine-code`
2. 联系管理员获取授权码
3. 在软件中激活授权

### 2. 软件启动时
1. 自动检查授权状态
2. 验证授权有效性
3. 显示授权信息

### 3. 日常使用
1. 查看授权状态
2. 管理授权历史
3. 续期授权（如需要）

## 安全特性

### 1. 机器码绑定
- 授权码与特定机器绑定
- 基于系统信息生成唯一机器码
- 防止授权码盗用

### 2. 时间限制
- 授权有过期时间
- 需要定期续期
- 过期后功能受限

### 3. 功能控制
- 不同授权类型提供不同功能权限
- 细粒度的功能访问控制
- 权限不足时明确提示

### 4. 历史记录
- 完整的授权操作历史记录
- 便于审计和追踪
- 支持授权管理

## 测试验证

### 1. 授权验证测试
- ✅ 未授权时API访问被拒绝
- ✅ 公开路径仍然可以访问
- ✅ 授权激活后功能正常

### 2. 功能权限测试
- ✅ 试用版只能访问基础功能
- ✅ 企业版可以访问所有功能
- ✅ 权限不足时明确提示

### 3. 启动检查测试
- ✅ 启动脚本检查授权状态
- ✅ 授权无效时阻止启动
- ✅ 授权有效时正常启动

## 总结

My Tools Assistant 现在具备完整的授权管理系统，确保：

1. **强制授权**：软件必须激活授权才能使用
2. **功能控制**：根据授权类型限制功能访问
3. **安全可靠**：机器码绑定、时间限制、历史记录
4. **用户友好**：清晰的状态显示、简单的激活流程
5. **管理便捷**：完整的工具链、详细的文档说明

用户现在无法绕过授权验证使用软件，必须按照正规流程激活授权才能正常使用所有功能。 