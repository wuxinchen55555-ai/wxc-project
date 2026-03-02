"""
指标计算模块
"""
import pandas as pd
import numpy as np


def calculate_kpis(df_rfm, df_cluster):
    """计算核心 KPI 指标"""
    
    if df_rfm is None or df_rfm.empty:
        return {
            'total_customers': 0,
            'active_customers': 0,
            'avg_monetary': 0,
            'repurchase_rate': 0,
            'total_revenue': 0
        }
    
    # 总客户数
    total_customers = len(df_rfm)
    
    # 活跃客户（90天内购买）
    active_customers = len(df_rfm[df_rfm['Recency'] < 90])
    
    # 平均订单金额
    avg_monetary = df_rfm['Monetary'].mean()
    
    # 重复购买率（购买次数 > 1 的客户占比）
    repurchase_rate = len(df_rfm[df_rfm['Frequency'] > 1]) / total_customers * 100
    
    # 总收入
    total_revenue = df_rfm['Monetary'].sum()
    
    return {
        'total_customers': total_customers,
        'active_customers': active_customers,
        'avg_monetary': avg_monetary,
        'repurchase_rate': repurchase_rate,
        'total_revenue': total_revenue
    }


def calculate_segment_insights(df_rfm):
    """计算客户分层洞察"""
    
    if df_rfm is None or df_rfm.empty:
        return {}
    
    insights = {}
    
    for segment in ['Gold', 'Silver', 'Bronze']:
        segment_data = df_rfm[df_rfm['CustomerSegment'] == segment]
        
        if len(segment_data) > 0:
            insights[segment] = {
                'count': len(segment_data),
                'percentage': len(segment_data) / len(df_rfm) * 100,
                'avg_recency': segment_data['Recency'].mean(),
                'avg_frequency': segment_data['Frequency'].mean(),
                'avg_monetary': segment_data['Monetary'].mean(),
                'total_monetary': segment_data['Monetary'].sum(),
                'avg_rfm_score': segment_data['RFM_Score'].mean()
            }
    
    return insights


def calculate_cluster_insights(df_cluster):
    """计算聚类洞察"""
    
    if df_cluster is None or df_cluster.empty:
        return {}
    
    insights = {}
    
    for cluster_id in sorted(df_cluster['Cluster'].unique()):
        cluster_data = df_cluster[df_cluster['Cluster'] == cluster_id]
        
        if len(cluster_data) > 0:
            label = cluster_data['Cluster_Label'].iloc[0]
            
            insights[cluster_id] = {
                'label': label,
                'count': len(cluster_data),
                'percentage': len(cluster_data) / len(df_cluster) * 100,
                'avg_recency': cluster_data['Recency'].mean(),
                'avg_frequency': cluster_data['Frequency'].mean(),
                'avg_monetary': cluster_data['Monetary'].mean(),
                'avg_rfm_score': cluster_data['RFM_Score'].mean(),
                'business_insight': cluster_data['Business_Insight'].iloc[0],
                'marketing_strategy': cluster_data['Marketing_Strategy'].iloc[0]
            }
    
    return insights


def calculate_cohort_insights(df_cohort):
    """计算 Cohort 留存洞察"""
    
    if df_cohort is None or df_cohort.empty:
        return {}
    
    # 平均留存率
    avg_retention = df_cohort.mean().mean()
    
    # 1个月、3个月、6个月留存率
    retention_1m = df_cohort.iloc[:, 1].mean() if df_cohort.shape[1] > 1 else 0
    retention_3m = df_cohort.iloc[:, 3].mean() if df_cohort.shape[1] > 3 else 0
    retention_6m = df_cohort.iloc[:, 6].mean() if df_cohort.shape[1] > 6 else 0
    
    # Cohort 规模
    cohort_sizes = df_cohort.iloc[:, 0]
    
    return {
        'avg_retention': avg_retention,
        'retention_1m': retention_1m,
        'retention_3m': retention_3m,
        'retention_6m': retention_6m,
        'avg_cohort_size': cohort_sizes.mean(),
        'total_cohorts': len(cohort_sizes)
    }
