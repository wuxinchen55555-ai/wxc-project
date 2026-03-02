FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && \
    apt-get install -y \
        gcc \
        python3-dev \
        curl \
        && rm -rf /var/lib/apt/lists/*

# 复制requirements.txt
COPY requirements.txt /app/

# 安装Python依赖
RUN pip install --no-cache-dir -r /app/requirements.txt

# 复制项目文件
COPY streamlit_app/ /app/

# 创建日志目录
RUN mkdir -p /app/logs && \
    chmod -R 755 /app

# 设置环境变量
ENV PYTHONPATH=/app

# 暴露端口
EXPOSE 8501

# 启动Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
