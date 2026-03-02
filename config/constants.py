"""
项目常量配置
"""
import os

# 数据路径
RAW_DATA_PATH = "data/raw/online_retail_II.csv"
CLEANED_DATA_PATH = "data/processed/cleaned_retail.csv"
RFM_FEATURES_PATH = "data/processed/rfm_features.csv"
COHORT_DATA_PATH = "data/processed/cohort_data.csv"
CLUSTERING_RESULTS_PATH = "data/processed/clustering_results.csv"
PURCHASE_PREDICTION_PATH = "data/processed/purchase_prediction_results.csv"
DATA_PROCESSED_PATH = "data/processed"

# 模型路径
MODEL_PATH = "models/"

# 日志路径
LOG_PATH = "logs/"

# AWS配置
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID', '')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', '')
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'retail-customer-analytics')

# RFM 分数区间
RFM_SCORE_RANGES = {
    'bronze': (3, 5),
    'silver': (6, 8),
    'gold': (9, 12)
}

# 聚类数量
N_CLUSTERS = 3

# 模型参数
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Streamlit配置
PAGE_TITLE = "零售客户分析系统"
PAGE_ICON = "📊"
LAYOUT = "wide"
