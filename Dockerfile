FROM apache/airflow:2.8.0-python3.10

# 设置工作目录
WORKDIR /opt/airflow

# 复制requirements.txt
COPY requirements.txt /opt/airflow/

# 安装系统依赖
USER root
RUN apt-get update && \
    apt-get install -y \
        gcc \
        python3-dev \
        libpq-dev \
        curl \
        && rm -rf /var/lib/apt/lists/*

# 安装Python依赖
USER airflow
RUN pip install --no-cache-dir -r /opt/airflow/requirements.txt

# 复制项目文件
USER root
COPY . /opt/airflow/

# 创建日志目录并设置权限
RUN mkdir -p /opt/airflow/logs/scheduler /opt/airflow/logs/webserver /opt/airflow/logs/worker && \
    chmod -R 777 /opt/airflow/logs && \
    chown -R airflow:root /opt/airflow && \
    chmod -R 755 /opt/airflow

USER airflow

# 设置环境变量
ENV PYTHONPATH=/opt/airflow
ENV AIRFLOW__CORE__DAGS_FOLDER=/opt/airflow/dags
ENV AIRFLOW__CORE__PLUGINS_FOLDER=/opt/airflow/plugins

# 暴露端口
EXPOSE 8080 8501

# 默认命令
CMD ["webserver"]
