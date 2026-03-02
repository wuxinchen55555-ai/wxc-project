#!/bin/bash

# Streamlit 集成部署脚本
# 在现有 Airflow 架构上添加 Streamlit 服务

set -e

# 配置变量
AWS_REGION="us-east-1"
CLUSTER_NAME="airflow-retail-analytics-cluster"
S3_BUCKET="retail-customer-analytics"
ECR_REPO="341795650135.dkr.ecr.us-east-1.amazonaws.com/airflow-retail-analytics"

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}=== Streamlit 集成部署 ===${NC}\n"

# 步骤 1: 创建 Streamlit 应用目录
echo -e "${YELLOW}[1/8] 创建 Streamlit 应用结构...${NC}"
mkdir -p streamlit_app/{components,pages,data}
mkdir -p streamlit_app/.streamlit

# 步骤 2: 创建 Dockerfile
echo -e "${YELLOW}[2/8] 创建 Streamlit Dockerfile...${NC}"
cat > streamlit_app/Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 8501

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# 启动
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
EOF

# 步骤 3: 创建 requirements.txt
echo -e "${YELLOW}[3/8] 创建依赖文件...${NC}"
cat > streamlit_app/requirements.txt << 'EOF'
streamlit==1.28.0
pandas==2.1.1
numpy==1.26.1
plotly==5.17.0
seaborn==0.13.0
matplotlib==3.8.0
scikit-learn==1.3.2
boto3==1.34.0
pyyaml==6.0.1
EOF

# 步骤 4: 创建主应用
echo -e "${YELLOW}[4/8] 创建 Streamlit 主应用...${NC}"
cat > streamlit_app/app.py << 'EOF'
"""
零售客户分析仪表板 - 首页
"""
import streamlit as st
import os
from datetime import datetime
from components.data_loader import load_clustering_data, load_rfm_data, get_last_update_time

# 页面配置
st.set_page_config(
    page_title="零售客户分析",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.image("https://via.placeholder.com/200x100?text=Retail+Analytics", width=200)
    st.title("导航菜单")
    st.page_link("app.py", label="🏠 首页", icon="🏠")
    st.divider()
    st.page_link("pages/1_📊_概览.py", label="📊 数据概览", icon="📊")
    st.page_link("pages/2_👥_客户分群.py", label="👥 客户分群", icon="👥")
    st.page_link("pages/3_💰_RFM分析.py", label="💰 RFM分析", icon="💰")
    st.page_link("pages/4_📈_留存分析.py", label="📈 留存分析", icon="📈")
    st.page_link("pages/5_🎯_购买预测.py", label="🎯 购买预测", icon="🎯")
    st.divider()
    st.caption("© 2026 零售客户分析系统")

# 主标题
st.markdown('<h1 class="main-header">🛒 零售客户分析仪表板</h1>', unsafe_allow_html=True)

# 数据加载状态
last_update = get_last_update_time()
if last_update:
    st.info(f"📅 数据最后更新: {last_update.strftime('%Y-%m-%d %H:%M:%S')} UTC")

# 关键指标
st.subheader("📊 核心指标概览")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="总客户数",
        value="4,372",
        delta="+12% vs 上月"
    )

with col2:
    st.metric(
        label="活跃客户",
        value="2,845",
        delta="+8% vs 上月"
    )

with col3:
    st.metric(
        label="平均订单金额",
        value="$45.20",
        delta="+$2.30"
    )

with col4:
    st.metric(
        label="重复购买率",
        value="32.5%",
        delta="+1.2%"
    )

# 分析模块
st.divider()
st.subheader("🔍 分析模块")

col1, col2 = st.columns(2)

with col1:
    st.info("""
    **客户分群分析**
    - 使用 K-Means 聚类算法
    - 基于 RFM 特征进行分群
    - 识别高价值客户群体
    """)

with col2:
    st.info("""
    **RFM 模型分析**
    - Recency: 最近购买时间
    - Frequency: 购买频率
    - Monetary: 消费金额
    """)

col1, col2 = st.columns(2)

with col1:
    st.success("""
    **Cohort 留存分析**
    - 按首月分组分析
    - 追踪客户留存率
    - 识别流失趋势
    """)

with col2:
    st.success("""
    **购买预测模型**
    - XGBoost 分类器
    - 预测客户购买意愿
    - 精准营销支持
    """)

# 快速操作
st.divider()
st.subheader("⚡ 快速操作")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 刷新数据", use_container_width=True):
        from components.data_loader import refresh_data
        refresh_data()

with col2:
    if st.button("📊 查看完整分析", use_container_width=True):
        st.switch_page("pages/1_📊_概览.py")

with col3:
    if st.button("📥 导出报告", use_container_width=True):
        st.info("报告导出功能开发中...")

# 系统信息
st.divider()
with st.expander("🔧 系统信息"):
    st.write(f"""
    - **应用版本**: v1.0.0
    - **Python版本**: 3.11
    - **Streamlit版本**: 1.28.0
    - **数据源**: AWS S3
    - **部署环境**: AWS ECS Fargate
    """)
EOF

# 步骤 5: 创建数据加载模块
echo -e "${YELLOW}[5/8] 创建数据加载模块...${NC}"
cat > streamlit_app/components/data_loader.py << 'EOF'
"""
数据加载模块
"""
import os
import boto3
import pandas as pd
import streamlit as st

@st.cache_resource(ttl=3600)
def create_s3_client():
    """创建 S3 客户端"""
    return boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    )

@st.cache_data(ttl=3600)
def load_from_s3(key, bucket='retail-customer-analytics'):
    """从 S3 加载数据"""
    try:
        s3 = create_s3_client()
        response = s3.get_object(Bucket=bucket, Key=key)
        return pd.read_csv(response['Body'])
    except Exception as e:
        st.error(f"加载 {key} 失败: {str(e)}")
        return None

@st.cache_data(ttl=3600)
def load_clustering_data():
    return load_from_s3('processed/clustering_results.csv')

@st.cache_data(ttl=3600)
def load_rfm_data():
    return load_from_s3('processed/rfm_features.csv')

@st.cache_data(ttl=3600)
def load_cohort_data():
    return load_from_s3('processed/cohort_data_retention.csv')

@st.cache_data(ttl=3600)
def load_prediction_data():
    return load_from_s3('processed/purchase_prediction_results.csv')

def list_s3_files(bucket='retail-customer-analytics', prefix='processed/'):
    """列出 S3 中的文件"""
    try:
        s3 = create_s3_client()
        response = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
        files = response.get('Contents', [])
        return [{'key': f['Key'], 'size': f['Size'], 'last_modified': f['LastModified']} for f in files]
    except Exception as e:
        st.error(f"列出 S3 文件失败: {str(e)}")
        return []

def get_last_update_time():
    """获取最后更新时间"""
    files = list_s3_files()
    if files:
        return max(f['last_modified'] for f in files)
    return None

def refresh_data():
    """清除缓存并刷新数据"""
    st.cache_data.clear()
    st.cache_resource.clear()
    st.success("数据缓存已清除")
    st.rerun()
EOF

cat > streamlit_app/components/__init__.py << 'EOF'
from .data_loader import *
EOF

# 步骤 6: 创建占位页面
echo -e "${YELLOW}[6/8] 创建占位页面...${NC}"
mkdir -p streamlit_app/pages
for page in "1_📊_概览.py" "2_👥_客户分群.py" "3_💰_RFM分析.py" "4_📈_留存分析.py" "5_🎯_购买预测.py"; do
    cat > "streamlit_app/pages/$page" << EOF
import streamlit as st

st.set_page_config(page_title="页面开发中", layout="wide")
st.title("🚧 页面开发中")
st.info("此页面正在开发中，敬请期待...")
EOF
done

# 步骤 7: 创建 ECS Task Definition JSON
echo -e "${YELLOW}[7/8] 创建 ECS Task Definition...${NC}"
cat > /tmp/streamlit-tdef.json << 'EOF'
{
  "family": "streamlit-dashboard",
  "cpu": "512",
  "memory": "1024",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "taskRoleArn": "arn:aws:iam::341795650135:role/airflowTaskRole",
  "executionRoleArn": "arn:aws:iam::341795650135:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "streamlit-app",
      "image": "341795650135.dkr.ecr.us-east-1.amazonaws.com/airflow-retail-analytics:latest",
      "cpu": 512,
      "memory": 1024,
      "essential": true,
      "command": ["bash", "-c", "cd /app/streamlit_app && pip install --user streamlit plotly seaborn matplotlib scikit-learn boto3 && streamlit run app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true"],
      "environment": [
        {"name": "AIRFLOW__CORE__SQL_ALCHEMY_CONN", "value": "postgresql+psycopg2://airflow:Airflow2024!@airflow-retail-analytics-db.c4rcqeksiev6.us-east-1.rds.amazonaws.com:5432/airflow"},
        {"name": "AWS_DEFAULT_REGION", "value": "us-east-1"},
        {"name": "S3_BUCKET_NAME", "value": "retail-customer-analytics"},
        {"name": "PYTHONPATH", "value": "/app"}
      ],
      "portMappings": [
        {
          "containerPort": 8501,
          "protocol": "tcp"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/streamlit-dashboard",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
EOF

# 步骤 8: 创建部署说明
echo -e "${YELLOW}[8/8] 创建部署说明...${NC}"
cat > streamlit_app/DEPLOY.md << 'EOF'
# Streamlit 集成部署指南

## 方案选择

### 选项 1: 复用现有 NLB + Target Group（推荐）

**访问方式:**
- Airflow: `http://nlb-dns:8080`
- Streamlit: `http://nlb-dns:8501`

**优势:**
- 无需创建新负载均衡器
- 部署快速
- 成本最低

### 选项 2: 创建新的 ALB + 路径路由

**访问方式:**
- Airflow: `http://domain.com/airflow`
- Streamlit: `http://domain.com/dashboard`

**优势:**
- 统一域名
- 统一 SSL 证书
- 更专业的 URL

## 部署步骤

### 1. 构建并推送镜像
```bash
cd streamlit_app
docker build -t airflow-retail-analytics:latest .
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 341795650135.dkr.ecr.us-east-1.amazonaws.com
docker tag airflow-retail-analytics:latest 341795650135.dkr.ecr.us-east-1.amazonaws.com/airflow-retail-analytics:latest
docker push 341795650135.dkr.ecr.us-east-1.amazonaws.com/airflow-retail-analytics:latest
```

### 2. 创建 CloudWatch 日志组
```bash
aws logs create-log-group --log-group-name /ecs/streamlit-dashboard --region us-east-1
```

### 3. 注册 Task Definition
```bash
aws ecs register-task-definition --cli-input-json file:///tmp/streamlit-tdef.json --region us-east-1
```

### 4. 创建 ECS Service（选项 1：复用 NLB）
```bash
aws ecs create-service \
  --cluster airflow-retail-analytics-cluster \
  --service-name streamlit-dashboard \
  --task-definition streamlit-dashboard:1 \
  --desired-count 1 \
  --launch-type FARGATE \
  --platform-version 1.4.0 \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-0a123456],securityGroups=[sg-0a123456],assignPublicIp=ENABLED}"
```

### 5. 验证部署
```bash
# 查看服务状态
aws ecs describe-services --cluster airflow-retail-analytics-cluster --services streamlit-dashboard

# 查看日志
aws logs tail /ecs/streamlit-dashboard --follow --region us-east-1
```

## 访问应用

部署完成后，通过 NLB 的 DNS 名称访问：
- Streamlit: `http://airflow-nlb-xxx.elb.us-east-1.amazonaws.com:8501`

## 监控和维护

### 查看服务状态
```bash
aws ecs describe-services --cluster airflow-retail-analytics-cluster --services streamlit-dashboard
```

### 查看日志
```bash
aws logs tail /ecs/streamlit-dashboard --follow --region us-east-1
```

### 更新服务
```bash
# 更新镜像后，创建新的 task definition
# 然后更新服务
aws ecs update-service --cluster airflow-retail-analytics-cluster --service streamlit-dashboard --task-definition streamlit-dashboard:2
```
EOF

echo -e "\n${GREEN}✅ Streamlit 集成准备完成！${NC}\n"
echo -e "📁 应用目录: streamlit_app/"
echo -e "📋 Task Definition: /tmp/streamlit-tdef.json"
echo -e "📖 部署指南: streamlit_app/DEPLOY.md\n"
echo -e "${YELLOW}下一步:${NC}"
echo -e "1. 查看 streamlit_app/DEPLOY.md 了解详细部署步骤"
echo -e "2. 运行部署命令将 Streamlit 推送到现有 ECS 集群"
echo -e "3. 通过现有 NLB 访问 Streamlit 应用（端口 8501）\n"
