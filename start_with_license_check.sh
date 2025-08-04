#!/bin/bash

# My Tools Assistant 启动脚本（带授权检查）
# 使用方法: ./start_with_license_check.sh

echo "=== My Tools Assistant 启动中 ==="

# 检查Python环境
if ! command -v python &> /dev/null; then
    echo "❌ 错误: 未找到Python环境"
    echo "请先安装Python或激活conda环境"
    exit 1
fi

# 检查授权状态
echo "正在检查授权状态..."
cd backend
python ../backend/utils/license_checker.py check
LICENSE_CHECK_RESULT=$?

if [ $LICENSE_CHECK_RESULT -ne 0 ]; then
    echo ""
    echo "❌ 授权检查失败，软件无法启动"
    echo "请先激活授权后再启动软件"
    exit 1
fi

echo ""
echo "✅ 授权检查通过，正在启动软件..."

# 启动Flask应用
echo "启动后端服务..."
python app.py &
BACKEND_PID=$!

# 等待后端启动
sleep 3

# 检查后端是否启动成功
if curl -s http://localhost:5001/ > /dev/null; then
    echo "✅ 后端服务启动成功"
else
    echo "❌ 后端服务启动失败"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# 启动前端（如果存在）
if [ -f "../package.json" ]; then
    echo "启动前端服务..."
    cd ..
    npm run dev &
    FRONTEND_PID=$!
    echo "✅ 前端服务启动成功"
    echo ""
    echo "🎉 My Tools Assistant 启动完成！"
    echo "前端地址: http://localhost:5173"
    echo "后端地址: http://localhost:5001"
    echo ""
    echo "按 Ctrl+C 停止服务"
    
    # 等待用户中断
    trap "echo '正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT
    wait
else
    echo ""
    echo "🎉 My Tools Assistant 后端启动完成！"
    echo "后端地址: http://localhost:5001"
    echo ""
    echo "按 Ctrl+C 停止服务"
    
    # 等待用户中断
    trap "echo '正在停止服务...'; kill $BACKEND_PID 2>/dev/null; exit 0" INT
    wait
fi 