#!/bin/bash

# My Tools Assistant 高级打包脚本
# 支持多种平台和格式

set -e

echo "=== My Tools Assistant 高级打包程序 ==="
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

# 检查并安装electron-builder
if ! npm list electron-builder >/dev/null 2>&1; then
    echo "安装 electron-builder..."
    npm install electron-builder --save-dev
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

# 构建后端可执行文件
echo "4. 构建后端可执行文件..."

cd backend

# 创建PyInstaller规范文件
cat > my-tools-backend.spec << 'EOF'
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('modules', 'modules'),
        ('utils', 'utils'),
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
        'logging'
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
    name='my-tools-backend',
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
pyinstaller --clean my-tools-backend.spec

if [ $? -ne 0 ]; then
    echo "❌ 后端构建失败"
    exit 1
fi

cd ..

echo "✅ 后端可执行文件构建完成"
echo ""

# 创建便携版
echo "5. 创建便携版..."

PORTABLE_DIR="$DIST_DIR/my-tools-portable"
mkdir -p "$PORTABLE_DIR"

# 复制后端可执行文件
cp -r backend/dist/my-tools-backend "$PORTABLE_DIR/"

# 复制前端文件
cp -r dist/* "$PORTABLE_DIR/"

# 创建启动脚本
cat > "$PORTABLE_DIR/start.sh" << 'EOF'
#!/bin/bash

echo "=== My Tools Assistant 便携版启动中 ==="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 启动后端服务
echo "启动后端服务..."
./my-tools-backend/my-tools-backend &
BACKEND_PID=$!

# 等待后端启动
sleep 3

# 检查后端是否启动成功
if curl -s http://localhost:5001/ > /dev/null; then
    echo "✅ 后端服务启动成功 (端口5001)"
else
    echo "❌ 后端服务启动失败"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# 启动前端服务
echo "启动前端服务..."
python3 -m http.server 3000 --directory . &
FRONTEND_PID=$!

echo "✅ 前端服务启动成功 (端口3000)"
echo ""
echo "🎉 My Tools Assistant 便携版启动完成！"
echo "前端地址: http://localhost:3000"
echo "后端地址: http://localhost:5001"
echo ""
echo "按 Ctrl+C 停止服务"

trap "echo '正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT
wait
EOF

# 创建Windows启动脚本
cat > "$PORTABLE_DIR/start.bat" << 'EOF'
@echo off
chcp 65001 >nul

echo === My Tools Assistant 便携版启动中 ===

cd /d "%~dp0"

echo 启动后端服务...
start /b my-tools-backend\my-tools-backend.exe

timeout /t 3 /nobreak >nul

curl -s http://localhost:5001/ >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 后端服务启动成功 (端口5001)
) else (
    echo ❌ 后端服务启动失败
    pause
    exit /b 1
)

echo 启动前端服务...
start /b python -m http.server 3000

echo ✅ 前端服务启动成功 (端口3000)
echo.
echo 🎉 My Tools Assistant 便携版启动完成！
echo 前端地址: http://localhost:3000
echo 后端地址: http://localhost:5001
echo.
echo 按任意键停止服务
pause
EOF

# 设置执行权限
chmod +x "$PORTABLE_DIR/start.sh"

# 创建README
cat > "$PORTABLE_DIR/README.txt" << 'EOF'
My Tools Assistant 便携版

使用说明：
1. 双击 start.bat (Windows) 或运行 ./start.sh (Linux/macOS)
2. 首次使用需要激活授权
3. 获取机器码后联系管理员获取授权码
4. 在应用中激活授权

系统要求：
- Python 3.8+
- 4GB RAM
- 2GB 可用磁盘空间

更多信息请访问：http://localhost:3000
EOF

echo "✅ 便携版创建完成"
echo ""

# 创建压缩包
echo "6. 创建压缩包..."

cd "$DIST_DIR"

# 创建便携版压缩包
tar -czf "MyToolsAssistant-Portable-$OS-$ARCH.tar.gz" my-tools-portable/

# 创建ZIP包
zip -r "MyToolsAssistant-Portable-$OS-$ARCH.zip" my-tools-portable/

cd ..

echo "✅ 压缩包创建完成"
echo ""

# 创建安装包
echo "7. 创建安装包..."

if [[ "$OS" == "Darwin" ]]; then
    # macOS 安装包
    echo "创建 macOS 安装包..."
    
    # 创建pkgbuild配置
    cat > pkgbuild.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleIdentifier</key>
    <string>com.mytools.assistant</string>
    <key>CFBundleName</key>
    <string>My Tools Assistant</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleSignature</key>
    <string>????</string>
    <key>CFBundleExecutable</key>
    <string>My Tools Assistant</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
EOF

    # 创建安装包
    pkgbuild --root "$PORTABLE_DIR" \
             --identifier com.mytools.assistant \
             --version 1.0.0 \
             --install-location /Applications \
             "$DIST_DIR/MyToolsAssistant-1.0.0.pkg"

elif [[ "$OS" == "Linux" ]]; then
    # Linux 安装包
    echo "创建 Linux 安装包..."
    
    # 创建deb包
    DEB_DIR="$BUILD_DIR/deb"
    mkdir -p "$DEB_DIR/DEBIAN"
    mkdir -p "$DEB_DIR/usr/local/bin"
    mkdir -p "$DEB_DIR/usr/local/share/mytools"
    mkdir -p "$DEB_DIR/usr/local/share/applications"
    
    # 控制文件
    cat > "$DEB_DIR/DEBIAN/control" << EOF
Package: mytools-assistant
Version: 1.0.0
Section: utils
Priority: optional
Architecture: amd64
Depends: python3 (>= 3.8), python3-pip
Maintainer: My Tools Team <support@mytools.com>
Description: My Tools Assistant
 A powerful tool assistant with API management, script execution, 
 RPA automation and license management features.
EOF

    # 复制文件
    cp -r "$PORTABLE_DIR"/* "$DEB_DIR/usr/local/share/mytools/"
    
    # 创建启动脚本
    cat > "$DEB_DIR/usr/local/bin/mytools" << 'EOF'
#!/bin/bash
cd /usr/local/share/mytools
./start.sh
EOF
    chmod +x "$DEB_DIR/usr/local/bin/mytools"
    
    # 创建桌面文件
    cat > "$DEB_DIR/usr/local/share/applications/mytools.desktop" << EOF
[Desktop Entry]
Name=My Tools Assistant
Comment=Powerful tool assistant
Exec=/usr/local/bin/mytools
Terminal=false
Type=Application
Categories=Utility;
EOF

    # 构建deb包
    dpkg-deb --build "$DEB_DIR" "$DIST_DIR/mytools-assistant_1.0.0_amd64.deb"

else
    # Windows 安装包
    echo "创建 Windows 安装包..."
    
    # 使用NSIS创建安装包
    cat > installer.nsi << 'EOF'
!include "MUI2.nsh"

Name "My Tools Assistant"
OutFile "dist\MyToolsAssistant-Setup.exe"
InstallDir "$PROGRAMFILES\My Tools Assistant"
RequestExecutionLevel admin

!define MUI_ABORTWARNING

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "SimpChinese"

Section "My Tools Assistant" SecMain
    SetOutPath "$INSTDIR"
    File /r "dist\my-tools-portable\*.*"
    
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    
    CreateDirectory "$SMPROGRAMS\My Tools Assistant"
    CreateShortCut "$SMPROGRAMS\My Tools Assistant\My Tools Assistant.lnk" "$INSTDIR\start.bat"
    CreateShortCut "$SMPROGRAMS\My Tools Assistant\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
    CreateShortCut "$DESKTOP\My Tools Assistant.lnk" "$INSTDIR\start.bat"
    
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\My Tools Assistant" \
                     "DisplayName" "My Tools Assistant"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\My Tools Assistant" \
                     "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\My Tools Assistant" \
                     "Publisher" "My Tools Team"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\My Tools Assistant" \
                     "DisplayVersion" "1.0.0"
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\My Tools Assistant" \
                       "NoModify" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\My Tools Assistant" \
                       "NoRepair" 1
SectionEnd

Section "Uninstall"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir /r "$INSTDIR"
    
    Delete "$SMPROGRAMS\My Tools Assistant\My Tools Assistant.lnk"
    Delete "$SMPROGRAMS\My Tools Assistant\Uninstall.lnk"
    RMDir "$SMPROGRAMS\My Tools Assistant"
    Delete "$DESKTOP\My Tools Assistant.lnk"
    
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\My Tools Assistant"
SectionEnd
EOF

    # 创建许可证文件
    cat > LICENSE.txt << 'EOF'
My Tools Assistant License Agreement

This software is provided "as is" without warranty of any kind.
Use at your own risk.

Copyright (c) 2024 My Tools Team
EOF

    # 构建安装包（需要NSIS）
    if command -v makensis &> /dev/null; then
        makensis installer.nsi
    else
        echo "⚠️  NSIS未安装，跳过Windows安装包创建"
        echo "请安装NSIS: https://nsis.sourceforge.io/Download"
    fi
fi

echo "✅ 安装包创建完成"
echo ""

# 清理临时文件
echo "8. 清理临时文件..."
rm -rf backend/build backend/dist backend/*.spec
rm -f pkgbuild.plist installer.nsi LICENSE.txt

echo "✅ 清理完成"
echo ""

# 显示结果
echo "🎉 高级打包完成！"
echo ""
echo "📦 生成的文件:"
echo ""

if [[ "$OS" == "Darwin" ]]; then
    echo "  📱 macOS 安装包:"
    echo "    - $DIST_DIR/MyToolsAssistant-1.0.0.pkg"
elif [[ "$OS" == "Linux" ]]; then
    echo "  🐧 Linux 安装包:"
    echo "    - $DIST_DIR/mytools-assistant_1.0.0_amd64.deb"
else
    echo "  🪟 Windows 安装包:"
    echo "    - $DIST_DIR/MyToolsAssistant-Setup.exe (如果NSIS已安装)"
fi

echo ""
echo "  📦 便携版:"
echo "    - $DIST_DIR/my-tools-portable/ (目录)"
echo "    - $DIST_DIR/MyToolsAssistant-Portable-$OS-$ARCH.tar.gz"
echo "    - $DIST_DIR/MyToolsAssistant-Portable-$OS-$ARCH.zip"
echo ""
echo "📖 使用说明:"
echo "  1. 便携版: 解压后运行 start.sh (Linux/macOS) 或 start.bat (Windows)"
echo "  2. 安装包: 双击安装包进行安装"
echo "  3. 首次使用需要激活授权"
echo ""
echo "感谢使用 My Tools Assistant！" 