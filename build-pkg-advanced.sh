#!/bin/bash

# Nexus Studio 高级PKG安装包构建脚本
# 创建专业的macOS PKG安装包

set -e

echo "=== Nexus Studio 高级PKG安装包构建程序 ==="
echo ""

# 检查系统类型
OS=$(uname -s)
if [[ "$OS" != "Darwin" ]]; then
    echo "❌ 错误: 此脚本只能在macOS上运行"
    exit 1
fi

ARCH=$(uname -m)
echo "系统信息: $OS $ARCH"
echo ""

# 创建构建目录
BUILD_DIR="build"
PKG_DIR="$BUILD_DIR/pkg"
DIST_DIR="dist"
mkdir -p $BUILD_DIR $PKG_DIR $DIST_DIR

# 清理之前的构建
echo "1. 清理之前的构建..."
rm -rf $PKG_DIR/*

echo "✅ 清理完成"
echo ""

# 检查是否已有构建的应用
if [ ! -f "$DIST_DIR/my-tools-unified/MyToolsAssistant" ]; then
    echo "❌ 错误: 未找到构建的应用文件"
    echo "请先运行 ./build-unified.sh 构建应用"
    exit 1
fi

echo "2. 准备PKG构建环境..."

# 创建应用包结构
APP_NAME="Nexus Studio"
APP_BUNDLE="$PKG_DIR/$APP_NAME.app"
CONTENTS_DIR="$APP_BUNDLE/Contents"
MACOS_DIR="$CONTENTS_DIR/MacOS"
RESOURCES_DIR="$CONTENTS_DIR/Resources"

mkdir -p "$MACOS_DIR" "$RESOURCES_DIR"

# 复制可执行文件
echo "3. 创建应用包..."
cp "$DIST_DIR/my-tools-unified/MyToolsAssistant" "$MACOS_DIR/"

# 创建Info.plist
cat > "$CONTENTS_DIR/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>MyToolsAssistant</string>
    <key>CFBundleIdentifier</key>
    <string>com.nexusstudio.app</string>
    <key>CFBundleName</key>
    <string>Nexus Studio</string>
    <key>CFBundleDisplayName</key>
    <string>Nexus Studio</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleSignature</key>
    <string>????</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>LSApplicationCategoryType</key>
    <string>public.app-category.developer-tools</string>
    <key>CFBundleDocumentTypes</key>
    <array>
        <dict>
            <key>CFBundleTypeName</key>
            <string>Nexus Studio Project</string>
            <key>CFBundleTypeExtensions</key>
            <array>
                <string>nsp</string>
            </array>
            <key>CFBundleTypeRole</key>
            <string>Editor</string>
        </dict>
    </array>
    <key>NSAppleEventsUsageDescription</key>
    <string>Nexus Studio needs to control other applications for automation features.</string>
    <key>NSSystemAdministrationUsageDescription</key>
    <string>Nexus Studio needs system administration privileges for advanced automation features.</string>
</dict>
</plist>
EOF

# 创建启动脚本
cat > "$MACOS_DIR/start.sh" << 'EOF'
#!/bin/bash

# Nexus Studio 启动脚本
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查可执行文件
if [ ! -f "./MyToolsAssistant" ]; then
    echo "❌ 错误: 未找到可执行文件"
    exit 1
fi

# 设置执行权限
chmod +x "./MyToolsAssistant"

# 启动应用
echo "启动 Nexus Studio..."
"./MyToolsAssistant"
EOF

chmod +x "$MACOS_DIR/start.sh"

echo "✅ 应用包创建完成"
echo ""

# 创建安装脚本
echo "4. 创建安装脚本..."

INSTALL_SCRIPTS_DIR="$PKG_DIR/scripts"
mkdir -p "$INSTALL_SCRIPTS_DIR"

# 安装后脚本
cat > "$INSTALL_SCRIPTS_DIR/postinstall" << 'EOF'
#!/bin/bash

# 安装后脚本
echo "正在完成 Nexus Studio 安装..."

# 设置应用权限
if [ -d "/Applications/Nexus Studio.app" ]; then
    chmod -R 755 "/Applications/Nexus Studio.app"
    chown -R root:wheel "/Applications/Nexus Studio.app"
    
    # 设置可执行文件权限
    chmod +x "/Applications/Nexus Studio.app/Contents/MacOS/MyToolsAssistant"
    chmod +x "/Applications/Nexus Studio.app/Contents/MacOS/start.sh"
fi

# 创建桌面快捷方式（可选）
# if [ -d "$HOME/Desktop" ]; then
#     ln -sf "/Applications/Nexus Studio.app" "$HOME/Desktop/Nexus Studio"
# fi

echo "Nexus Studio 安装完成！"
echo "您可以在应用程序文件夹中找到 Nexus Studio"
echo ""

# 显示使用说明
cat << 'USAGE'
使用说明：
1. 在应用程序文件夹中双击 "Nexus Studio" 启动应用
2. 首次使用需要激活授权
3. 获取机器码后联系管理员获取授权码
4. 在应用中激活授权

应用地址: http://localhost:5001

系统要求：
- macOS 10.15 (Catalina) 或更高版本
- 4GB RAM
- 2GB 可用磁盘空间
USAGE

exit 0
EOF

chmod +x "$INSTALL_SCRIPTS_DIR/postinstall"

# 卸载脚本
cat > "$INSTALL_SCRIPTS_DIR/postuninstall" << 'EOF'
#!/bin/bash

# 卸载后脚本
echo "正在清理 Nexus Studio..."

# 清理桌面快捷方式
if [ -L "$HOME/Desktop/Nexus Studio" ]; then
    rm -f "$HOME/Desktop/Nexus Studio"
fi

# 清理应用数据（可选）
# rm -rf "$HOME/Library/Application Support/Nexus Studio"
# rm -rf "$HOME/Library/Preferences/com.nexusstudio.app.plist"

echo "Nexus Studio 卸载完成！"
exit 0
EOF

chmod +x "$INSTALL_SCRIPTS_DIR/postuninstall"

echo "✅ 安装脚本创建完成"
echo ""

# 创建分发文件
echo "5. 创建分发文件..."

DISTRIBUTION_DIR="$PKG_DIR/distribution"
mkdir -p "$DISTRIBUTION_DIR"

cat > "$DISTRIBUTION_DIR/distribution.xml" << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="1">
    <title>Nexus Studio</title>
    <organization>com.nexusstudio</organization>
    <domains enable_localSystem="true"/>
    <options customize="never" require-scripts="true" rootVolumeOnly="true"/>
    <pkg-ref id="com.nexusstudio.app"/>
    <choices-outline>
        <line choice="com.nexusstudio.app"/>
    </choices-outline>
    <choice id="com.nexusstudio.app" title="Nexus Studio">
        <pkg-ref id="com.nexusstudio.app"/>
    </choice>
    <pkg-ref id="com.nexusstudio.app" version="1.0.0" onConclusion="none">NexusStudio.pkg</pkg-ref>
    
    <!-- 安装说明 -->
    <welcome file="welcome.txt" mime-type="text/plain"/>
    <conclusion file="conclusion.txt" mime-type="text/plain"/>
</installer-gui-script>
EOF

# 创建欢迎信息
cat > "$DISTRIBUTION_DIR/welcome.txt" << 'EOF'
欢迎安装 Nexus Studio！

Nexus Studio 是一个强大的模块化工具助手，集成了：
• API管理 - 智能API密钥管理和测试
• RPA自动化 - 网页和桌面应用自动化
• 脚本执行 - 多语言脚本支持
• 授权管理 - 完整的授权系统

系统要求：
• macOS 10.15 (Catalina) 或更高版本
• 4GB RAM
• 2GB 可用磁盘空间

点击"继续"开始安装。
EOF

# 创建完成信息
cat > "$DISTRIBUTION_DIR/conclusion.txt" << 'EOF'
Nexus Studio 安装完成！

安装位置：/Applications/Nexus Studio.app

使用说明：
1. 在应用程序文件夹中双击 "Nexus Studio" 启动应用
2. 首次使用需要激活授权
3. 获取机器码后联系管理员获取授权码
4. 在应用中激活授权

应用地址: http://localhost:5001

感谢使用 Nexus Studio！
EOF

echo "✅ 分发文件创建完成"
echo ""

# 构建PKG
echo "6. 构建PKG安装包..."

cd "$PKG_DIR"

# 构建组件包
echo "构建组件包..."
pkgbuild --root "$APP_NAME.app" \
         --identifier "com.nexusstudio.app" \
         --version "1.0.0" \
         --install-location "/Applications" \
         --scripts "scripts" \
         "NexusStudio.pkg"

if [ $? -ne 0 ]; then
    echo "❌ 组件包构建失败"
    exit 1
fi

# 构建分发包
echo "构建分发包..."
productbuild --distribution "distribution/distribution.xml" \
             --resources "distribution" \
             --package-path "." \
             "NexusStudio-Distribution.pkg"

if [ $? -ne 0 ]; then
    echo "❌ 分发包构建失败"
    exit 1
fi

cd ../..

# 复制到dist目录
cp "$PKG_DIR/NexusStudio-Distribution.pkg" "$DIST_DIR/"

echo "✅ PKG安装包构建完成"
echo ""

# 创建安装说明
echo "7. 创建安装说明..."

cat > "$DIST_DIR/INSTALL_README.txt" << 'EOF'
Nexus Studio 安装说明
=====================

安装方法：
1. 双击 "NexusStudio-Distribution.pkg" 文件
2. 按照安装向导的提示完成安装
3. 安装完成后，在应用程序文件夹中找到 "Nexus Studio"
4. 双击启动应用

系统要求：
- macOS 10.15 (Catalina) 或更高版本
- 4GB RAM
- 2GB 可用磁盘空间

首次使用：
1. 启动应用后会自动打开浏览器
2. 获取机器码并联系管理员获取授权码
3. 在应用中激活授权

应用地址: http://localhost:5001

卸载方法：
1. 将 "Nexus Studio" 从应用程序文件夹拖到垃圾桶
2. 清空垃圾桶

更多信息请访问：http://localhost:5001
EOF

echo "✅ 安装说明创建完成"
echo ""

# 显示结果
echo "🎉 高级PKG安装包构建完成！"
echo ""
echo "📦 生成的文件:"
echo "  📦 PKG安装包:"
echo "    - $DIST_DIR/NexusStudio-Distribution.pkg"
echo "    - $DIST_DIR/INSTALL_README.txt"
echo ""
echo "📖 安装说明:"
echo "  1. 双击 NexusStudio-Distribution.pkg 开始安装"
echo "  2. 按照安装向导完成安装"
echo "  3. 在应用程序文件夹中找到 Nexus Studio"
echo ""
echo "✨ 特点:"
echo "  - 专业的macOS安装包"
echo "  - 自动安装到应用程序文件夹"
echo "  - 支持卸载和清理"
echo "  - 用户友好的安装界面"
echo "  - 包含欢迎和完成信息"
echo ""
echo "感谢使用 Nexus Studio！" 