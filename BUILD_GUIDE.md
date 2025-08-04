# My Tools Assistant 打包指南

## 📦 打包方式

### 1. 基础打包（推荐）

生成便携版和压缩包：

```bash
./build-installer.sh
```

**生成文件：**
- `dist/my-tools-portable/` - 便携版目录
- `dist/MyToolsAssistant-Portable-{OS}-{ARCH}.tar.gz` - 压缩包
- `dist/MyToolsAssistant-Portable-{OS}-{ARCH}.zip` - ZIP包

### 2. 高级打包

生成便携版、压缩包和安装包：

```bash
./build-advanced.sh
```

**生成文件：**
- 便携版和压缩包（同上）
- macOS: `dist/MyToolsAssistant-1.0.0.pkg`
- Linux: `dist/mytools-assistant_1.0.0_amd64.deb`
- Windows: `dist/MyToolsAssistant-Setup.exe` (需要NSIS)

## 🔧 打包依赖

### 必需依赖

```bash
# Python依赖
pip install pyinstaller

# Node.js依赖
npm install -g electron-builder
```

### 可选依赖

```bash
# macOS安装包
# 系统自带pkgbuild工具

# Linux安装包
# 系统自带dpkg-deb工具

# Windows安装包
# 需要安装NSIS: https://nsis.sourceforge.io/Download
```

## 📋 打包流程

### 1. 环境准备

```bash
# 激活Conda环境
conda activate my-tools

# 安装依赖
pip install -r backend/requirements.txt
npm install
```

### 2. 构建前端

```bash
npm run build
```

### 3. 构建后端

```bash
cd backend
pyinstaller --onefile \
            --add-data "modules:modules" \
            --add-data "utils:utils" \
            --hidden-import flask \
            --hidden-import flask_cors \
            --hidden-import sqlite3 \
            --hidden-import requests \
            --hidden-import selenium \
            --hidden-import schedule \
            --hidden-import dataclasses \
            --hidden-import uuid \
            --hidden-import hashlib \
            --hidden-import json \
            --hidden-import platform \
            --hidden-import time \
            --hidden-import base64 \
            --hidden-import datetime \
            --hidden-import typing \
            --hidden-import logging \
            --name my-tools-backend \
            app.py
cd ..
```

### 4. 创建便携版

```bash
# 创建目录结构
mkdir -p dist/my-tools-portable

# 复制文件
cp -r backend/dist/my-tools-backend dist/my-tools-portable/
cp -r dist/* dist/my-tools-portable/

# 创建启动脚本
# start.sh (Linux/macOS)
# start.bat (Windows)
```

### 5. 创建压缩包

```bash
cd dist
tar -czf MyToolsAssistant-Portable-$(uname -s)-$(uname -m).tar.gz my-tools-portable/
zip -r MyToolsAssistant-Portable-$(uname -s)-$(uname -m).zip my-tools-portable/
cd ..
```

## 🎯 平台特定打包

### macOS

```bash
# 创建pkg安装包
pkgbuild --root dist/my-tools-portable \
         --identifier com.mytools.assistant \
         --version 1.0.0 \
         --install-location /Applications \
         dist/MyToolsAssistant-1.0.0.pkg
```

### Linux

```bash
# 创建deb包
mkdir -p build/deb/DEBIAN
mkdir -p build/deb/usr/local/bin
mkdir -p build/deb/usr/local/share/mytools

# 复制文件
cp -r dist/my-tools-portable/* build/deb/usr/local/share/mytools/

# 创建控制文件
cat > build/deb/DEBIAN/control << EOF
Package: mytools-assistant
Version: 1.0.0
Section: utils
Priority: optional
Architecture: amd64
Depends: python3 (>= 3.8)
Maintainer: My Tools Team <support@mytools.com>
Description: My Tools Assistant
EOF

# 构建deb包
dpkg-deb --build build/deb dist/mytools-assistant_1.0.0_amd64.deb
```

### Windows

```bash
# 使用NSIS创建安装包
makensis installer.nsi
```

## 📁 目录结构

```
dist/
├── my-tools-portable/          # 便携版目录
│   ├── my-tools-backend/       # 后端可执行文件
│   ├── index.html              # 前端文件
│   ├── assets/                 # 前端资源
│   ├── start.sh                # Linux/macOS启动脚本
│   ├── start.bat               # Windows启动脚本
│   └── README.txt              # 说明文件
├── MyToolsAssistant-Portable-*.tar.gz  # 压缩包
├── MyToolsAssistant-Portable-*.zip     # ZIP包
├── MyToolsAssistant-1.0.0.pkg          # macOS安装包
├── mytools-assistant_1.0.0_amd64.deb   # Linux安装包
└── MyToolsAssistant-Setup.exe          # Windows安装包
```

## 🔍 打包检查清单

### 基础检查

- [ ] 前端构建成功
- [ ] 后端可执行文件生成
- [ ] 便携版目录结构完整
- [ ] 启动脚本可执行
- [ ] 压缩包创建成功

### 功能检查

- [ ] 便携版可以正常启动
- [ ] 后端服务可以访问
- [ ] 前端页面可以显示
- [ ] 授权功能正常
- [ ] 所有模块功能正常

### 安装包检查

- [ ] 安装包可以正常安装
- [ ] 桌面快捷方式创建
- [ ] 开始菜单快捷方式创建
- [ ] 卸载功能正常
- [ ] 注册表项正确

## 🐛 常见问题

### 1. PyInstaller构建失败

```bash
# 检查依赖
pip install --upgrade pyinstaller

# 清理缓存
rm -rf backend/build backend/dist

# 重新构建
cd backend
pyinstaller --clean app.py
```

### 2. 前端构建失败

```bash
# 清理缓存
rm -rf node_modules package-lock.json
npm install

# 重新构建
npm run build
```

### 3. 可执行文件过大

```bash
# 使用UPX压缩（可选）
pip install upx
pyinstaller --upx-dir=/path/to/upx app.py
```

### 4. 缺少依赖

```bash
# 检查隐藏导入
pyinstaller --debug=imports app.py

# 添加缺失的依赖
pyinstaller --hidden-import=missing_module app.py
```

## 📊 文件大小优化

### 减少可执行文件大小

```bash
# 排除不需要的模块
pyinstaller --exclude-module matplotlib \
            --exclude-module numpy \
            --exclude-module pandas \
            app.py

# 使用UPX压缩
pyinstaller --upx-dir=/path/to/upx app.py
```

### 优化前端资源

```bash
# 启用压缩
npm run build -- --mode production

# 移除开发依赖
npm prune --production
```

## 🔐 代码签名

### macOS代码签名

```bash
# 创建证书
security create-keychain -p "password" build.keychain
security import certificate.p12 -k build.keychain -P "password"

# 签名应用
codesign --force --sign "Developer ID Application: Your Name" dist/my-tools-portable/
```

### Windows代码签名

```bash
# 使用signtool签名
signtool sign /f certificate.pfx /p password dist/MyToolsAssistant-Setup.exe
```

## 📈 版本管理

### 更新版本号

```bash
# 更新package.json
npm version patch

# 更新Python版本
# 在setup.py或pyproject.toml中更新

# 更新文档
# 在README.md中更新版本信息
```

### 发布检查

- [ ] 版本号已更新
- [ ] 更新日志已编写
- [ ] 所有测试通过
- [ ] 文档已更新
- [ ] 安装包已测试

## 🚀 自动化打包

### GitHub Actions

```yaml
name: Build and Release

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Set up Node.js
      uses: actions/setup-node@v2
      with:
        node-version: '16'
    
    - name: Install dependencies
      run: |
        pip install -r backend/requirements.txt
        npm install
    
    - name: Build
      run: ./build-installer.sh
    
    - name: Upload artifacts
      uses: actions/upload-artifact@v2
      with:
        name: MyToolsAssistant-${{ matrix.os }}
        path: dist/
```

---

**注意**: 打包前请确保所有功能已测试通过，并备份重要数据。 