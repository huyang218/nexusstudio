# My Tools Assistant Makefile

.PHONY: help install build clean test package quick-package advanced-package docker-package

# 默认目标
help:
	@echo "My Tools Assistant 构建工具"
	@echo ""
	@echo "可用命令:"
	@echo "  install        - 安装依赖"
	@echo "  build          - 构建前端"
	@echo "  clean          - 清理构建文件"
	@echo "  test           - 运行测试"
	@echo "  package        - 基础打包（便携版）"
	@echo "  quick-package  - 快速打包（开发版）"
	@echo "  advanced-package - 高级打包（安装包）"
	@echo "  docker-package - Docker打包"
	@echo "  all            - 完整构建流程"
	@echo ""

# 安装依赖
install:
	@echo "安装依赖..."
	conda env create -f environment.yml || conda env update -f environment.yml
	conda activate my-tools && pip install -r backend/requirements.txt
	npm install
	@echo "✅ 依赖安装完成"

# 构建前端
build:
	@echo "构建前端..."
	npm run build
	@echo "✅ 前端构建完成"

# 清理构建文件
clean:
	@echo "清理构建文件..."
	rm -rf dist/
	rm -rf build/
	rm -rf backend/build/
	rm -rf backend/dist/
	rm -rf backend/*.spec
	rm -f pkgbuild.plist installer.nsi LICENSE.txt
	@echo "✅ 清理完成"

# 运行测试
test:
	@echo "运行测试..."
	cd backend && python -m pytest tests/ -v
	@echo "✅ 测试完成"

# 基础打包
package: build
	@echo "开始基础打包..."
	./build-installer.sh
	@echo "✅ 基础打包完成"

# 快速打包
quick-package: build
	@echo "开始快速打包..."
	./build-quick.sh
	@echo "✅ 快速打包完成"

# 高级打包
advanced-package: build
	@echo "开始高级打包..."
	./build-advanced.sh
	@echo "✅ 高级打包完成"

# 一体化打包
unified-package: build
	@echo "开始一体化打包..."
	./build-unified.sh
	@echo "✅ 一体化打包完成"

# 简化一体化打包
unified-simple: build
	@echo "开始简化一体化打包..."
	./build-unified-simple.sh
	@echo "✅ 简化一体化打包完成"

# Docker打包
docker-package:
	@echo "开始Docker打包..."
	./install-docker.sh
	@echo "✅ Docker打包完成"

# 完整构建流程
all: clean install build package
	@echo "🎉 完整构建流程完成！"

# 开发模式
dev:
	@echo "启动开发模式..."
	conda activate my-tools
	cd backend && python app.py &
	cd .. && npm run dev

# 停止开发服务
stop:
	@echo "停止开发服务..."
	pkill -f "python app.py" || true
	pkill -f "npm run dev" || true
	pkill -f "vite" || true
	@echo "✅ 服务已停止"

# 检查状态
status:
	@echo "检查服务状态..."
	@echo "后端服务:"
	@curl -s http://localhost:5001/ > /dev/null && echo "✅ 运行中" || echo "❌ 未运行"
	@echo "前端服务:"
	@curl -s http://localhost:3000/ > /dev/null && echo "✅ 运行中" || echo "❌ 未运行"

# 查看日志
logs:
	@echo "查看日志..."
	@tail -f backend/logs/app.log 2>/dev/null || echo "日志文件不存在"

# 重置数据库
reset-db:
	@echo "重置数据库..."
	rm -f backend/api_data.db
	cd backend && python -c "from modules.license_module import license_manager; print('数据库重置完成')"
	@echo "✅ 数据库重置完成"

# 生成授权码
generate-license:
	@echo "生成授权码..."
	@read -p "请输入机器码: " machine_code; \
	read -p "请输入授权类型 (trial/basic/pro/enterprise): " license_type; \
	read -p "请输入有效期天数: " days; \
	python license_generator.py --type $$license_type --days $$days --machine-code "$$machine_code"

# 检查授权状态
check-license:
	@echo "检查授权状态..."
	python backend/utils/license_checker.py check

# 获取机器码
machine-code:
	@echo "获取机器码..."
	python backend/utils/license_checker.py machine-code

# 安装脚本
install-scripts:
	@echo "安装打包脚本..."
	chmod +x build-*.sh
	chmod +x install*.sh
	chmod +x start*.sh
	@echo "✅ 脚本安装完成"

# 创建发布包
release: clean install build advanced-package
	@echo "创建发布包..."
	@mkdir -p release
	@cp dist/* release/
	@echo "✅ 发布包创建完成，文件在 release/ 目录"

# 显示帮助信息
.DEFAULT_GOAL := help 