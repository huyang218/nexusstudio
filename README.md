# Nexus Studio

一个模块化的工具助手，集成了API管理、RPA自动化等功能。

## 🚀 快速启动

### 方案一：应用程序启动器（推荐）
```bash
# 双击应用程序文件夹中的 "Nexus Studio"
open "/Applications/Nexus Studio.app"
```

### 方案二：桌面启动脚本
```bash
# 双击桌面上的 "启动NexusStudio.sh"
open ~/Desktop/启动NexusStudio.sh
```

### 方案三：直接启动
```bash
cd /Users/huyang/Documents/code/self/nexus-studio
./start-electron-background.sh
```

## 🌐 访问地址

- **Nexus Studio桌面应用**: 自动打开的桌面窗口（无调试工具）
- **前端界面**: http://localhost:3000
- **后端API**: http://localhost:5001

## 📖 首次使用

1. **获取机器码**:
```bash
python backend/utils/license_checker.py machine-code
```

2. **联系管理员获取授权码**

3. **在应用中激活授权**

## 🔧 故障排除

如果应用无法启动：

1. **检查日志文件**:
```bash
tail -f backend.log
tail -f frontend.log
tail -f nexus-studio.log
```

2. **检查服务状态**:
```bash
ps aux | grep -E "(python app.py|npm run dev|electron)"
```

3. **手动启动**:
```bash
cd /Users/huyang/Documents/code/self/nexus-studio
./start-electron-background.sh
```

## 📝 特性

- ✅ **后台启动**: 无Terminal窗口显示
- ✅ **无调试工具**: 移除所有开发者工具
- ✅ **原生体验**: 完全的原生桌面应用体验
- ✅ **稳定可靠**: 持续监控服务状态
- ✅ **用户友好**: 双击即可启动

## 📚 文档

- [安装指南](INSTALL_GUIDE.md)
- [构建指南](BUILD_GUIDE.md)
- [最终解决方案](FINAL_BACKGROUND_SOLUTION.md)

## 🎉 总结

现在可以享受完全的原生应用体验！所有服务都在后台运行，无Terminal窗口，无调试工具。
