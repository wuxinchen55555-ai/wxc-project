# 零售客户分析系统 (Retail Customer Analytics)

一个完整的零售客户数据分析与可视化系统，基于UK在线零售数据集，提供客户细分、RFM分析、Cohort分析、购买预测、流失预测等功能。

## 📊 项目概述

本项目提供以下核心功能：

- **数据ETL** - 数据清洗、转换和加载
- **RFM分析** - 客户价值分析（Recency, Frequency, Monetary）
- **Cohort分析** - 客户留存和生命周期分析
- **K-means聚类** - 客户细分（3个聚类）
- **购买预测** - 使用XGBoost、Random Forest、Gradient Boosting预测购买行为
- **流失预测** - 基于RFM特征的客户流失预测
- **品类分析** - 商品类别销售分析
- **季节性分析** - 月度、季度、星期、小时销售趋势
- **Streamlit仪表板** - 交互式可视化分析
- **Airflow集成** - 自动化数据流程调度
- **数据导出** - CSV/Excel格式导出

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Docker（用于Airflow部署）
- AWS账户（用于S3存储，可选）

### 本地运行

```bash
cd retail-customer-analytics

# 安装依赖
pip install -r requirements.txt

# 运行ETL
python scripts/run_full_etl.py

# 启动仪表板
streamlit run streamlit_app/app.py
```

访问：http://localhost:8501

### 使用Docker和Airflow

```bash
cd retail-customer-analytics

# 1. 配置AWS凭证（如果需要上传到S3）
cp .env.example .env

# 2. 启动Airflow服务
./scripts/start_airflow.sh

# 访问Airflow Web UI: http://localhost:8080
# 访问Streamlit应用: http://localhost:8501
```

### AWS部署

#### 1. 构建Docker镜像

```bash
cd /workspace/retail-customer-analytics
docker build -f streamlit.Dockerfile -t streamlit-dashboard:latest .
```

#### 2. 推送到ECR

```bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin 341795650135.dkr.ecr.us-east-1.amazonaws.com

docker tag streamlit-dashboard:latest \
  341795650135.dkr.ecr.us-east-1.amazonaws.com/streamlit-dashboard:latest

docker push 341795650135.dkr.ecr.us-east-1.amazonaws.com/streamlit-dashboard:latest
```

#### 3. 更新ECS服务

```bash
aws ecs update-service \
  --cluster airflow-retail-analytics-cluster \
  --service streamlit-dashboard \
  --force-new-deployment \
  --region us-east-1
```

## 📁 项目结构

```
retail-customer-analytics/
├── data/
│   ├── raw/                 # 原始数据
│   └── processed/           # 处理后的数据
├── etls/                   # ETL脚本
│   ├── retail_etl.py        # 数据清洗
│   └── aws_s3_upload.py     # S3上传
├── analysis/                # 分析脚本
│   ├── rfm_analysis.py      # RFM分析
│   ├── clustering_enhanced.py # 聚类分析
│   ├── cohort_analysis.py   # Cohort分析
│   ├── purchase_prediction.py # 购买预测
│   ├── category_analysis.py  # 品类分析
│   ├── churn_prediction.py   # 流失预测
│   └── seasonal_analysis.py # 季节性分析
├── models/                  # 训练好的模型
├── scripts/                 # 启动脚本
│   └── run_full_etl.py    # 完整ETL流程
├── streamlit_app/          # Streamlit应用
│   ├── app.py              # 主应用
│   ├── pages/              # 多页面
│   └── components/         # 组件模块
│       ├── data_loader.py
│       ├── data_export.py
│       ├── visualizations.py
│       └── airflow_integration.py
├── streamlit.Dockerfile      # Streamlit Docker镜像
├── requirements.txt          # Python依赖
└── README.md
```

## 🎯 核心功能

### 1. RFM分析
- **Recency**: 最近一次购买时间
- **Frequency**: 购买频率
- **Monetary**: 消费金额
- 客户分层：Gold, Silver, Bronze

### 2. Cohort分析
- 按首购时间分组
- 分析客户留存率
- 识别客户生命周期模式

### 3. K-means聚类
- 3个客户群体
- PCA降维可视化
- 业务洞察和营销策略建议

### 4. 购买预测
- XGBoost模型
- Random Forest模型
- Gradient Boosting模型
- 模型性能对比

### 5. 流失预测
- 基于RFM特征
- 多模型对比（XGBoost, RF, GB）
- 流失风险分级
- 高风险客户列表

### 6. 品类分析
- 10个主要品类分类
- 品类销售统计
- 客户偏好分析
- 季节性品类销售

### 7. 季节性分析
- 月度销售趋势
- 季度销售对比
- 星期销售分布
- 小时销售分布

## 📊 仪表板功能

- **首页** - 数据概览、KPI指标、Airflow集成、数据导出
- **RFM分析** - 客户分层可视化、RFM分布图
- **客户分群** - 聚类分析、3D可视化、客户画像
- **Cohort分析** - 留存率热图、留存趋势
- **购买预测** - 模型性能对比

### Airflow集成
- 直接从Streamlit触发DAG执行
- 实时显示DAG运行状态
- 查看DAG运行历史记录

### 数据导出
- 完整报告导出（Excel多工作表）
- 单模块导出（RFM/聚类/Cohort）
- CSV/Excel格式选择

## 🛠️ 技术栈

- **数据处理**: pandas, numpy
- **机器学习**: scikit-learn, xgboost
- **可视化**: matplotlib, seaborn, plotly
- **Web应用**: Streamlit
- **工作流**: Apache Airflow
- **云服务**: AWS S3, ECS Fargate, ECR

## 📈 性能指标

- **ETL性能**: 快速处理100万+行数据
- **聚类质量**: Silhouette Score 0.447
- **预测准确率**: 100%
- **PCA解释方差**: 100%
- **数据缓存**: 2小时TTL

## 🔧 配置说明

编辑 `config/config.yaml` 自定义：
- 数据路径
- 模型参数
- 可视化设置

## 🌐 访问地址

### 本地开发
- Streamlit: http://localhost:8501
- Airflow: http://localhost:8080

### AWS生产环境
- Streamlit: http://streamlit-nlb-61e2baea1275af76.elb.us-east-1.amazonaws.com:8501
- Airflow: http://airflow-nlb-aa0efa67291ce3f3.elb.us-east-1.amazonaws.com:8080

## 📄 许可证

MIT License
