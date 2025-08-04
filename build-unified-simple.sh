#!/bin/bash

# My Tools Assistant 简化一体化打包脚本
# 将前端和后端打包成一个独立的可执行文件

set -e

echo "=== My Tools Assistant 简化一体化打包程序 ==="
echo ""

# 检查系统类型
OS=$(uname -s)
ARCH=$(uname -m)

echo "系统信息: $OS $ARCH"
echo ""

# 创建打包目录
DIST_DIR="dist"
mkdir -p $DIST_DIR

# 清理之前的构建
echo "1. 清理之前的构建..."
rm -rf $DIST_DIR/*

echo "✅ 清理完成"
echo ""

# 检查依赖
echo "2. 检查依赖..."

# 检查Python
if ! command -v python &> /dev/null; then
    echo "❌ 错误: 未找到Python"
    exit 1
fi

# 检查Node.js
if ! command -v node &> /dev/null; then
    echo "❌ 错误: 未找到Node.js"
    exit 1
fi

# 检查npm
if ! command -v npm &> /dev/null; then
    echo "❌ 错误: 未找到npm"
    exit 1
fi

echo "✅ 依赖检查完成"
echo ""

# 构建前端
echo "3. 构建前端..."
npm run build

if [ $? -ne 0 ]; then
    echo "❌ 前端构建失败"
    exit 1
fi

echo "✅ 前端构建完成"
echo ""

# 创建一体化应用
echo "4. 创建一体化应用..."

UNIFIED_DIR="$DIST_DIR/my-tools-unified"
mkdir -p "$UNIFIED_DIR"

# 复制后端文件
cp -r backend/* "$UNIFIED_DIR/"

# 复制前端文件到后端目录
mkdir -p "$UNIFIED_DIR/static"
cp -r dist/* "$UNIFIED_DIR/static/"

# 创建一体化启动文件
cat > "$UNIFIED_DIR/unified_app.py" << 'EOF'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import threading
import time
import webbrowser
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from flask import Flask, send_from_directory
from flask_cors import CORS

# 导入后端模块
from modules.api_module import api_manager
from modules.scripts_module import script_manager, environment_manager
from modules.rpa_module import rpa_manager
from modules.license_module import license_manager

# 初始化数据库
api_manager.init_database()
script_manager.init_database()
environment_manager.init_database()
rpa_manager.init_database()
license_manager.init_database()

# 创建Flask应用
app = Flask(__name__, 
            static_folder='static',
            static_url_path='')
CORS(app)

# 前端路由处理
@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('static', path)

# 导入后端API路由
from app import *

def open_browser():
    """延迟打开浏览器"""
    time.sleep(3)
    try:
        webbrowser.open('http://localhost:5001')
    except:
        pass

def main():
    print("=== My Tools Assistant 一体化应用启动中 ===")
    
    # 检查授权
    try:
        license_info = license_manager.get_license_info()
        if not license_info or not license_info.get('valid', False):
            print("⚠️  警告: 未检测到有效授权，部分功能可能受限")
            print("请获取机器码并联系管理员激活授权")
    except Exception as e:
        print(f"⚠️  授权检查失败: {e}")
    
    # 启动浏览器线程
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    print("✅ 后端服务启动成功 (端口5001)")
    print("✅ 前端服务集成完成")
    print("🎉 My Tools Assistant 一体化应用启动完成！")
    print("应用地址: http://localhost:5001")
    print("")
    print("按 Ctrl+C 停止服务")
    
    # 启动Flask应用
    app.run(host='0.0.0.0', port=5001, debug=False)

if __name__ == '__main__':
    main()
EOF

echo "✅ 一体化应用创建完成"
echo ""

# 创建启动脚本
echo "5. 创建启动脚本..."

# 创建启动脚本
cat > "$UNIFIED_DIR/start.sh" << 'EOF'
#!/bin/bash

echo "=== My Tools Assistant 一体化应用启动中 ==="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查Python环境
if ! command -v python &> /dev/null; then
    echo "❌ 错误: 未找到Python"
    echo "请先安装Python 3.8+"
    exit 1
fi

# 安装后端依赖
echo "安装后端依赖..."
pip install -r requirements.txt

# 启动应用
echo "启动一体化应用..."
python unified_app.py
EOF

# 创建Windows启动脚本
cat > "$UNIFIED_DIR/start.bat" << 'EOF'
@echo off
chcp 65001 >nul

echo === My Tools Assistant 一体化应用启动中 ===

cd /d "%~dp0"

REM 检查Python环境
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误: 未找到Python
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)

REM 安装后端依赖
echo 安装后端依赖...
pip install -r requirements.txt

REM 启动应用
echo 启动一体化应用...
python unified_app.py
EOF

# 设置执行权限
chmod +x "$UNIFIED_DIR/start.sh"

# 创建README
cat > "$UNIFIED_DIR/README.txt" << 'EOF'
My Tools Assistant 一体化应用（简化版）

这是一个将前端和后端打包在一起的简化版本。

使用说明：
1. 双击 start.bat (Windows) 或运行 ./start.sh (Linux/macOS)
2. 首次运行会自动安装Python依赖
3. 应用会自动启动并打开浏览器
4. 首次使用需要激活授权
5. 获取机器码后联系管理员获取授权码
6. 在应用中激活授权

系统要求：
- Python 3.8+
- 4GB RAM
- 2GB 可用磁盘空间

特点：
- 前端后端集成
- 自动启动浏览器
- 完整功能支持
- 简化部署

应用地址: http://localhost:5001

更多信息请访问：http://localhost:3000
EOF

echo "✅ 启动脚本创建完成"
echo ""

# 创建压缩包
echo "6. 创建压缩包..."

cd "$DIST_DIR"

# 创建一体化压缩包
tar -czf "MyToolsAssistant-Unified-Simple-$OS-$ARCH.tar.gz" my-tools-unified/

# 创建ZIP包
zip -r "MyToolsAssistant-Unified-Simple-$OS-$ARCH.zip" my-tools-unified/

cd ..

echo "✅ 压缩包创建完成"
echo ""

# 显示结果
echo "🎉 简化一体化打包完成！"
echo ""
echo "📦 生成的文件:"
echo "  📦 一体化应用:"
echo "    - $DIST_DIR/my-tools-unified/ (目录)"
echo "    - $DIST_DIR/MyToolsAssistant-Unified-Simple-$OS-$ARCH.tar.gz"
echo "    - $DIST_DIR/MyToolsAssistant-Unified-Simple-$OS-$ARCH.zip"
echo ""
echo "📖 使用说明:"
echo "  1. 解压后运行 start.sh (Linux/macOS) 或 start.bat (Windows)"
echo "  2. 首次运行会自动安装Python依赖"
echo "  3. 应用会自动启动并打开浏览器"
echo "  4. 首次使用需要激活授权"
echo ""
echo "✨ 特点:"
echo "  - 前端后端集成"
echo "  - 自动启动浏览器"
echo "  - 完整功能支持"
echo "  - 简化部署"
echo ""
echo "注意：此版本需要Python环境，适合开发和测试使用。"
echo "生产环境请使用完整打包版本：./build-unified.sh"
echo ""
echo "感谢使用 My Tools Assistant！" 