#!/bin/bash

# My Tools Assistant Electron 后台启动脚本
# 在后台启动所有服务，不显示Terminal窗口

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查Python环境
check_python() {
    if ! command -v python &> /dev/null; then
        log_error "Python未安装或不在PATH中"
        return 1
    fi
    return 0
}

# 检查并安装依赖
check_dependencies() {
    local missing_deps=()
    
    if ! python -c "import flask" &> /dev/null; then
        missing_deps+=("flask")
    fi
    
    if ! python -c "import flask_cors" &> /dev/null; then
        missing_deps+=("flask-cors")
    fi
    
    if ! python -c "import requests" &> /dev/null; then
        missing_deps+=("requests")
    fi
    
    if ! python -c "import schedule" &> /dev/null; then
        missing_deps+=("schedule")
    fi
    
    if [ ${#missing_deps[@]} -gt 0 ]; then
        for dep in "${missing_deps[@]}"; do
            pip install "$dep" > /dev/null 2>&1
        done
    fi
}

# 检查Node.js环境
check_node() {
    if ! command -v node &> /dev/null; then
        log_error "Node.js未安装或不在PATH中"
        return 1
    fi
    
    if ! command -v npm &> /dev/null; then
        log_error "npm未安装或不在PATH中"
        return 1
    fi
    return 0
}

# 检查端口占用
check_ports() {
    local backend_port=5001
    local frontend_port=3000
    
    if lsof -i :$backend_port &> /dev/null; then
        lsof -ti :$backend_port | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
    
    if lsof -i :$frontend_port &> /dev/null; then
        lsof -ti :$frontend_port | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
}

# 初始化数据库
init_database() {
    if [ ! -f "backend/api_data.db" ]; then
        cd backend
        python -c "
import sqlite3
conn = sqlite3.connect('api_data.db')
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS api_keys 
                 (id INTEGER PRIMARY KEY, name TEXT, key TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
conn.commit()
conn.close()
"
        cd ..
    fi
}

# 启动后端服务
start_backend() {
    cd backend
    python app.py > ../backend.log 2>&1 &
    BACKEND_PID=$!
    cd ..
    
    # 等待后端启动
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:5001 &> /dev/null; then
            return 0
        fi
        attempt=$((attempt + 1))
        sleep 1
    done
    
    return 1
}

# 启动前端服务
start_frontend() {
    if [ ! -d "node_modules" ]; then
        npm install > /dev/null 2>&1
    fi
    
    npm run dev > frontend.log 2>&1 &
    FRONTEND_PID=$!
    
    # 等待前端启动
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:3000 &> /dev/null; then
            return 0
        fi
        attempt=$((attempt + 1))
        sleep 1
    done
    
    return 1
}

# 启动Electron应用
start_electron() {
    if ! npm list electron >/dev/null 2>&1; then
        npm install electron --save-dev > /dev/null 2>&1
    fi
    
    npm run electron:dev > nexus-studio.log 2>&1 &
    ELECTRON_PID=$!
    
    # 等待Electron启动
    sleep 5
    
    # 检查Electron是否成功启动
    if pgrep -f "electron" > /dev/null; then
        return 0
    fi
    
    return 1
}

# 清理函数
cleanup() {
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$ELECTRON_PID" ]; then
        kill $ELECTRON_PID 2>/dev/null || true
    fi
    
    pkill -f "python app.py" 2>/dev/null || true
    pkill -f "npm run dev" 2>/dev/null || true
    pkill -f "electron" 2>/dev/null || true
    
    exit 0
}

# 设置信号处理
trap cleanup INT TERM

# 主函数
main() {
    # 环境检查
    check_python || exit 1
    check_dependencies
    check_node || exit 1
    check_ports
    
    # 初始化
    init_database
    
    # 启动服务
    start_backend || exit 1
    start_frontend || exit 1
    start_electron || exit 1
    
    # 保持脚本运行
    while true; do
        sleep 10
        # 检查服务是否还在运行
        if ! pgrep -f "python app.py" > /dev/null; then
            exit 1
        fi
        if ! pgrep -f "npm run dev" > /dev/null; then
            exit 1
        fi
        if ! pgrep -f "electron" > /dev/null; then
            exit 1
        fi
    done
}

# 运行主函数
main "$@" 