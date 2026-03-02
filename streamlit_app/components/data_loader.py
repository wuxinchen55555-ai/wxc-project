"""
数据加载模块 - 优化版本
"""
import os
import boto3
import pandas as pd
import streamlit as st
from functools import lru_cache

@st.cache_resource(ttl=3600)
def create_s3_client():
    """创建 S3 客户端（资源缓存）"""
    return boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    )

@st.cache_data(ttl=7200, show_spinner="从 S3 加载数据...")
def load_from_s3(key, bucket='retail-customer-analytics'):
    """
    从 S3 加载数据（数据缓存，2小时TTL）
    """
    try:
        s3 = create_s3_client()
        response = s3.get_object(Bucket=bucket, Key=key)

        # 优化：使用更快的参数
        df = pd.read_csv(
            response['Body'],
            engine='c',  # 使用C引擎
            low_memory=False  # 避免内存警告
        )

        # 优化：转换日期列
        for col in df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                try:
                    df[col] = pd.to_datetime(df[col])
                except:
                    pass

        return df
    except Exception as e:
        st.error(f"加载 {key} 失败: {str(e)}")
        return None

@st.cache_data(ttl=7200)
def load_clustering_data():
    """加载聚类数据"""
    return load_from_s3('processed/clustering_results.csv')

@st.cache_data(ttl=7200)
def load_rfm_data():
    """加载RFM数据"""
    return load_from_s3('processed/rfm_features.csv')

@st.cache_data(ttl=7200)
def load_cohort_data():
    """加载Cohort数据"""
    return load_from_s3('processed/cohort_data_retention.csv')

@st.cache_data(ttl=7200)
def load_prediction_data():
    """加载预测数据"""
    return load_from_s3('processed/purchase_prediction_results.csv')

@st.cache_data(ttl=7200)
def load_category_data():
    """加载品类分析数据"""
    return load_from_s3('processed/category_analysis.csv')

@st.cache_data(ttl=7200)
def load_churn_data():
    """加载流失预测数据"""
    return load_from_s3('processed/churn_prediction_results.csv')

@st.cache_data(ttl=7200)
def load_seasonal_data(data_type='monthly'):
    """加载季节性数据"""
    mapping = {
        'monthly': 'processed/monthly_sales_analysis.csv',
        'quarterly': 'processed/quarterly_sales_analysis.csv',
        'weekday': 'processed/weekday_sales_analysis.csv'
    }
    return load_from_s3(mapping.get(data_type, 'processed/monthly_sales_analysis.csv'))

def list_s3_files(bucket='retail-customer-analytics', prefix='processed/'):
    """
    列出 S3 中的文件
    """
    try:
        s3 = create_s3_client()
        response = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
        files = response.get('Contents', [])

        # 优化：转换为DataFrame便于展示
        file_list = []
        for f in files:
            file_list.append({
                'key': f['Key'],
                'size': f['Size'],
                'last_modified': f['LastModified'],
                'size_mb': round(f['Size'] / (1024 * 1024), 2)
            })

        return sorted(file_list, key=lambda x: x['last_modified'], reverse=True)
    except Exception as e:
        st.error(f"列出 S3 文件失败: {str(e)}")
        return []

@st.cache_data(ttl=3600)
def get_last_update_time():
    """获取最后更新时间（缓存1小时）"""
    files = list_s3_files()
    if files:
        return max(f['last_modified'] for f in files)
    return None

def refresh_data():
    """清除所有缓存并刷新数据"""
    # 清除所有数据缓存
    st.cache_data.clear()
    # 清除资源缓存
    st.cache_resource.clear()

    st.success("✅ 数据缓存已清除")
    st.info("💡 页面将自动刷新以重新加载数据")

    # 延迟刷新，让用户看到成功消息
    import time
    time.sleep(1)
    st.rerun()

def get_data_status():
    """
    获取数据状态摘要
    """
    files = list_s3_files()

    status = {
        'rfm': False,
        'clustering': False,
        'cohort': False,
        'prediction': False,
        'category': False,
        'churn': False,
        'seasonal': False,
        'last_update': None,
        'total_files': len(files),
        'total_size_mb': sum(f['size_mb'] for f in files)
    }

    for f in files:
        if 'rfm' in f['key'].lower():
            status['rfm'] = True
        elif 'clustering' in f['key'].lower():
            status['clustering'] = True
        elif 'cohort' in f['key'].lower():
            status['cohort'] = True
        elif 'prediction' in f['key'].lower() and 'churn' not in f['key'].lower():
            status['prediction'] = True
        elif 'category' in f['key'].lower():
            status['category'] = True
        elif 'churn' in f['key'].lower():
            status['churn'] = True
        elif 'sales' in f['key'].lower():
            status['seasonal'] = True

    status['last_update'] = get_last_update_time()
    return status
