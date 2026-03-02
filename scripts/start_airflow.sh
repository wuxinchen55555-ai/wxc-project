#!/bin/bash

# Airflow和Streamlit启动脚本

echo "=========================================="
echo "启动零售客户分析系统"
echo "=========================================="

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "错误: Docker未安装"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "错误: Docker Compose未安装"
    exit 1
fi

# 检查.env文件
if [ ! -f .env ]; then
    echo "警告: .env文件不存在"
    echo "从.env.example创建.env文件..."
    cp .env.example .env
    echo "请编辑.env文件并配置AWS凭证"
fi

# 构建镜像
echo ""
echo "构建Docker镜像..."
docker-compose build

# 启动服务
echo ""
echo "启动Airflow服务..."
docker-compose up -d

# 等待服务启动
echo ""
echo "等待服务启动..."
sleep 10

# 显示服务状态
echo ""
echo "=========================================="
echo "服务状态"
echo "=========================================="
docker-compose ps

echo ""
echo "=========================================="
echo "访问地址"
echo "=========================================="
echo "Airflow Web UI: http://localhost:8080"
echo "  用户名: admin"
echo "  密码: admin"
echo ""
echo "Streamlit应用: http://localhost:8501"
echo ""
echo "=========================================="
echo "查看日志: docker-compose logs -f"
echo "停止服务: docker-compose down"
echo "=========================================="
