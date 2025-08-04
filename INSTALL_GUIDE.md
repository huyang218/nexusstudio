# Nexus Studio 安装指南

## 🚀 快速启动

### 方案一：应用程序启动器（推荐）

1. **双击启动**：
   - 在应用程序文件夹中找到 "Nexus Studio"
   - 双击应用图标启动
   - 应用会在后台启动，无Terminal窗口

2. **特点**：
   - ✅ 完全的原生应用体验
   - ✅ 无Terminal窗口显示
   - ✅ 无调试工具
   - ✅ 自动启动所有服务

### 方案二：桌面启动脚本

1. **双击启动**：
   - 双击桌面上的 "启动NexusStudio.sh"
   - 应用会在后台启动

2. **特点**：
   - ✅ 快速启动
   - ✅ 无Terminal窗口显示
   - ✅ 无调试工具

### 方案三：直接启动

```bash
cd /Users/huyang/Documents/code/self/nexus-studio
./start-electron-background.sh
```

## 🌐 访问地址

启动成功后，可以通过以下方式访问：

- **Nexus Studio桌面应用**: 自动打开的桌面窗口（无调试工具）
- **前端界面**: http://localhost:3000
- **后端API**: http://localhost:5001

## 📖 首次使用

### 1. 获取机器码

```bash
cd /Users/huyang/Documents/code/self/nexus-studio
python backend/utils/license_checker.py machine-code
```

### 2. 联系管理员获取授权码

将机器码发送给管理员，获取对应的授权码。

### 3. 在应用中激活授权

1. 打开Nexus Studio应用
2. 进入"授权管理"页面
3. 输入授权码和机器码
4. 点击激活

## 🔧 故障排除

### 如果应用无法启动

1. **检查日志文件**：
```bash
cd /Users/huyang/Documents/code/self/nexus-studio
tail -f backend.log
tail -f frontend.log
tail -f nexus-studio.log
```

2. **检查服务状态**：
```bash
ps aux | grep -E "(python app.py|npm run dev|electron)"
```

3. **手动启动**：
```bash
cd /Users/huyang/Documents/code/self/nexus-studio
./start-electron-background.sh
```

### 如果端口被占用

```bash
# 检查端口占用
lsof -i :3000
lsof -i :5001

# 清理占用进程
lsof -ti :3000 | xargs kill -9
lsof -ti :5001 | xargs kill -9
```

### 如果依赖缺失

```bash
# 安装Python依赖
pip install flask flask-cors requests schedule

# 安装Node.js依赖
npm install

# 安装Electron
npm install electron --save-dev
```

## 📝 技术特性

### 后台启动脚本特性

- ✅ **静默启动**: 所有输出重定向到日志文件
- ✅ **无Terminal窗口**: 使用后台启动方式
- ✅ **自动清理**: 端口占用检查和进程清理
- ✅ **错误处理**: 完整的错误处理和日志记录
- ✅ **服务监控**: 持续监控服务状态

### Electron配置特性

- ✅ **移除调试工具**: 不显示开发者工具
- ✅ **生产模式**: 使用生产环境配置
- ✅ **简洁界面**: 只显示应用界面

## 📚 相关文档

- [构建指南](BUILD_GUIDE.md)
- [最终解决方案](FINAL_BACKGROUND_SOLUTION.md)
- [API模块改进](API_MODULE_IMPROVEMENTS.md)
- [API界面改进](API_UI_IMPROVEMENTS.md)

## 🎉 总结

现在可以享受完全的原生应用体验！

**主要特性**：
- ✅ **后台启动**: 无Terminal窗口显示
- ✅ **无调试工具**: 移除所有开发者工具
- ✅ **原生体验**: 完全的原生桌面应用体验
- ✅ **稳定可靠**: 持续监控服务状态
- ✅ **用户友好**: 双击即可启动

**启动方式**：
1. 双击应用程序文件夹中的 "My Tools Assistant"
2. 或双击桌面上的 "启动MyTools.sh"
3. 或在终端运行 `./start-electron-background.sh`

所有服务都在后台运行，提供完全的原生应用体验！ 