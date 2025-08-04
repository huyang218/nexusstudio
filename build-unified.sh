#!/bin/bash

# My Tools Assistant 一体化打包脚本
# 将前端和后端打包成一个独立的可执行文件

set -e

echo "=== My Tools Assistant 一体化打包程序 ==="
echo ""

# 检查系统类型
OS=$(uname -s)
ARCH=$(uname -m)

echo "系统信息: $OS $ARCH"
echo ""

# 创建打包目录
BUILD_DIR="build"
DIST_DIR="dist"
mkdir -p $BUILD_DIR $DIST_DIR

# 清理之前的构建
echo "1. 清理之前的构建..."
rm -rf $BUILD_DIR/* $DIST_DIR/*

echo "✅ 清理完成"
echo ""

# 安装依赖
echo "2. 安装打包依赖..."

# 检查并安装pyinstaller
if ! python -c "import PyInstaller" 2>/dev/null; then
    echo "安装 PyInstaller..."
    pip install pyinstaller
fi

echo "✅ 依赖安装完成"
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

# 创建一体化后端
echo "4. 创建一体化后端..."

# 创建临时目录
TEMP_DIR="$BUILD_DIR/unified"
mkdir -p "$TEMP_DIR"

# 复制后端文件
cp -r backend/* "$TEMP_DIR/"

# 复制前端文件到后端目录
mkdir -p "$TEMP_DIR/static"
cp -r dist/* "$TEMP_DIR/static/"

# 创建一体化启动文件
cat > "$TEMP_DIR/unified_app.py" << 'EOF'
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
import app

# 创建Flask应用
def create_app():
    # 创建Flask应用实例
    flask_app = Flask(__name__, 
                      static_folder='static',
                      static_url_path='')
    CORS(flask_app)
    
    # 注册后端API路由
    flask_app.register_blueprint(app_module.api_bp, url_prefix='/api')
    
    # 前端路由处理
    @flask_app.route('/')
    def index():
        return send_from_directory('static', 'index.html')
    
    @flask_app.route('/<path:path>')
    def static_files(path):
        return send_from_directory('static', path)
    
    return flask_app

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
        from modules.license_module import license_manager
        license_info = license_manager.get_license_info()
        if not license_info or not license_info.get('valid', False):
            print("⚠️  警告: 未检测到有效授权，部分功能可能受限")
            print("请获取机器码并联系管理员激活授权")
    except Exception as e:
        print(f"⚠️  授权检查失败: {e}")
    
    # 创建应用
    flask_app = create_app()
    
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
    flask_app.run(host='0.0.0.0', port=5001, debug=False)

if __name__ == '__main__':
    main()
EOF

# 复制原始app.py
cp backend/app.py "$TEMP_DIR/"

# 修改unified_app.py中的导入
sed -i '' 's/import app/import app as app_module/' "$TEMP_DIR/unified_app.py"

echo "✅ 一体化后端创建完成"
echo ""

# 构建一体化可执行文件
echo "5. 构建一体化可执行文件..."

cd "$TEMP_DIR"

# 创建PyInstaller规范文件
cat > my-tools-unified.spec << 'EOF'
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['unified_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('modules', 'modules'),
        ('utils', 'utils'),
        ('static', 'static'),
        ('app_modified.py', '.'),
    ],
    hiddenimports=[
        'flask',
        'flask_cors',
        'sqlite3',
        'requests',
        'selenium',
        'schedule',
        'dataclasses',
        'uuid',
        'hashlib',
        'json',
        'platform',
        'time',
        'base64',
        'datetime',
        'typing',
        'logging',
        'threading',
        'webbrowser',
        'pathlib'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MyToolsAssistant',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
EOF

# 使用PyInstaller构建
pyinstaller --clean my-tools-unified.spec

if [ $? -ne 0 ]; then
    echo "❌ 一体化构建失败"
    exit 1
fi

cd ../..

echo "✅ 一体化可执行文件构建完成"
echo ""

# 创建发布包
echo "6. 创建发布包..."

UNIFIED_DIR="$DIST_DIR/my-tools-unified"
mkdir -p "$UNIFIED_DIR"

# 复制可执行文件
if [[ "$OS" == "Darwin" ]]; then
    cp "$TEMP_DIR/dist/MyToolsAssistant" "$UNIFIED_DIR/"
elif [[ "$OS" == "Linux" ]]; then
    cp "$TEMP_DIR/dist/MyToolsAssistant" "$UNIFIED_DIR/"
else
    cp "$TEMP_DIR/dist/MyToolsAssistant.exe" "$UNIFIED_DIR/"
fi

# 创建启动脚本
cat > "$UNIFIED_DIR/start.sh" << 'EOF'
#!/bin/bash

echo "=== My Tools Assistant 一体化应用启动中 ==="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查可执行文件
if [[ "$OSTYPE" == "darwin"* ]]; then
    EXECUTABLE="./MyToolsAssistant"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    EXECUTABLE="./MyToolsAssistant"
else
    EXECUTABLE="./MyToolsAssistant.exe"
fi

if [ ! -f "$EXECUTABLE" ]; then
    echo "❌ 错误: 未找到可执行文件"
    exit 1
fi

# 设置执行权限
chmod +x "$EXECUTABLE"

# 启动应用
echo "启动一体化应用..."
"$EXECUTABLE"
EOF

# 创建Windows启动脚本
cat > "$UNIFIED_DIR/start.bat" << 'EOF'
@echo off
chcp 65001 >nul

echo === My Tools Assistant 一体化应用启动中 ===

cd /d "%~dp0"

REM 检查可执行文件
if exist "MyToolsAssistant.exe" (
    set EXECUTABLE=MyToolsAssistant.exe
) else (
    echo ❌ 错误: 未找到可执行文件
    pause
    exit /b 1
)

REM 启动应用
echo 启动一体化应用...
%EXECUTABLE%
EOF

# 设置执行权限
chmod +x "$UNIFIED_DIR/start.sh"

# 创建README
cat > "$UNIFIED_DIR/README.txt" << 'EOF'
My Tools Assistant 一体化应用

这是一个将前端和后端打包在一起的独立可执行文件。

使用说明：
1. 双击 start.bat (Windows) 或运行 ./start.sh (Linux/macOS)
2. 应用会自动启动并打开浏览器
3. 首次使用需要激活授权
4. 获取机器码后联系管理员获取授权码
5. 在应用中激活授权

系统要求：
- 无需安装Python或Node.js
- 4GB RAM
- 2GB 可用磁盘空间

特点：
- 单文件部署
- 无需环境配置
- 自动启动浏览器
- 完整功能集成

应用地址: http://localhost:5001

更多信息请访问：http://localhost:5001
EOF

echo "✅ 发布包创建完成"
echo ""

# 创建压缩包
echo "7. 创建压缩包..."

cd "$DIST_DIR"

# 创建一体化压缩包
tar -czf "MyToolsAssistant-Unified-$OS-$ARCH.tar.gz" my-tools-unified/

# 创建ZIP包
zip -r "MyToolsAssistant-Unified-$OS-$ARCH.zip" my-tools-unified/

cd ..

echo "✅ 压缩包创建完成"
echo ""

# 清理临时文件
echo "8. 清理临时文件..."
rm -rf "$TEMP_DIR"

echo "✅ 清理完成"
echo ""

# 显示结果
echo "🎉 一体化打包完成！"
echo ""
echo "📦 生成的文件:"
echo "  📦 一体化应用:"
echo "    - $DIST_DIR/my-tools-unified/ (目录)"
echo "    - $DIST_DIR/MyToolsAssistant-Unified-$OS-$ARCH.tar.gz"
echo "    - $DIST_DIR/MyToolsAssistant-Unified-$OS-$ARCH.zip"
echo ""
echo "📖 使用说明:"
echo "  1. 解压后运行 start.sh (Linux/macOS) 或 start.bat (Windows)"
echo "  2. 应用会自动启动并打开浏览器"
echo "  3. 首次使用需要激活授权"
echo ""
echo "✨ 特点:"
echo "  - 单文件部署，无需环境配置"
echo "  - 前端后端完全集成"
echo "  - 自动启动浏览器"
echo "  - 完整功能支持"
echo ""
echo "感谢使用 My Tools Assistant！" 