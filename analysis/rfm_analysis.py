"""
RFM分析脚本
计算客户的价值得分：Recency, Frequency, Monetary
"""

import pandas as pd
import numpy as np
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.constants import (
    CLEANED_DATA_PATH,
    RFM_FEATURES_PATH,
    RFM_SCORE_RANGES
)


def calculate_rfm(df):
    """
    计算RFM指标

    Args:
        df (pd.DataFrame): 清洗后的数据

    Returns:
        pd.DataFrame: RFM特征
    """
    print("计算RFM指标...")

    # 设置参考日期（数据中最后一天的下一天）
    reference_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)

    # 计算RFM
    rfm = df.groupby('CustomerID').agg({
        'InvoiceDate': lambda x: (reference_date - x.max()).days,  # Recency
        'InvoiceNo': 'nunique',  # Frequency
        'TotalPrice': 'sum'  # Monetary
    }).reset_index()

    rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']

    print(f"RFM计算完成，共 {len(rfm)} 个客户")
    return rfm


def score_rfm(rfm):
    """
    对RFM进行评分

    Args:
        rfm (pd.DataFrame): RFM特征

    Returns:
        pd.DataFrame: 带评分的RFM特征
    """
    print("RFM评分...")

    # Recency评分（越小越好）
    rfm['R_Score'] = pd.qcut(rfm['Recency'], q=5, labels=[5, 4, 3, 2, 1], duplicates='drop')

    # Frequency评分（越大越好）
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')

    # Monetary评分（越大越好）
    rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')

    # 计算RFM总分
    rfm['RFM_Score'] = rfm['R_Score'].astype(int) + rfm['F_Score'].astype(int) + rfm['M_Score'].astype(int)

    print("RFM评分完成")
    return rfm


def segment_customers(rfm):
    """
    客户分层

    Args:
        rfm (pd.DataFrame): 带评分的RFM特征

    Returns:
        pd.DataFrame: 带分层的RFM特征
    """
    print("客户分层...")

    # 根据RFM总分分层
    def get_segment(score):
        if RFM_SCORE_RANGES['bronze'][0] <= score <= RFM_SCORE_RANGES['bronze'][1]:
            return 'Bronze'
        elif RFM_SCORE_RANGES['silver'][0] <= score <= RFM_SCORE_RANGES['silver'][1]:
            return 'Silver'
        else:
            return 'Gold'

    rfm['CustomerSegment'] = rfm['RFM_Score'].apply(get_segment)

    # 计算各层客户数量
    segment_counts = rfm['CustomerSegment'].value_counts()
    print("\n客户分层统计:")
    for segment, count in segment_counts.items():
        percentage = count / len(rfm) * 100
        print(f"  {segment}: {count} ({percentage:.2f}%)")

    return rfm


def get_segment_insights(rfm):
    """
    获取各层的业务洞察

    Args:
        rfm (pd.DataFrame): 带分层的RFM特征

    Returns:
        dict: 各层的业务洞察
    """
    insights = {}

    for segment in ['Gold', 'Silver', 'Bronze']:
        segment_data = rfm[rfm['CustomerSegment'] == segment]

        insights[segment] = {
            'count': len(segment_data),
            'avg_recency': segment_data['Recency'].mean(),
            'avg_frequency': segment_data['Frequency'].mean(),
            'avg_monetary': segment_data['Monetary'].mean(),
            'total_monetary': segment_data['Monetary'].sum()
        }

    return insights


def save_rfm_results(rfm, filepath):
    """
    保存RFM结果

    Args:
        rfm (pd.DataFrame): RFM特征
        filepath (str): 保存路径
    """
    # 确保目录存在
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    rfm.to_csv(filepath, index=False)
    print(f"RFM结果已保存至: {filepath}")


def main():
    """
    主函数
    """
    print("=" * 60)
    print("RFM分析流程")
    print("=" * 60)

    # 1. 加载清洗后的数据
    cleaned_data_path = os.path.join(project_root, CLEANED_DATA_PATH)
    df = pd.read_csv(cleaned_data_path, parse_dates=['InvoiceDate'])
    print(f"加载清洗后的数据: {len(df)} 行")

    # 2. 计算RFM
    rfm = calculate_rfm(df)

    # 3. RFM评分
    rfm = score_rfm(rfm)

    # 4. 客户分层
    rfm = segment_customers(rfm)

    # 5. 业务洞察
    insights = get_segment_insights(rfm)
    print("\n" + "=" * 60)
    print("各层业务洞察:")
    print("=" * 60)
    for segment, metrics in insights.items():
        print(f"\n{segment}层:")
        print(f"  客户数: {metrics['count']:,}")
        print(f"  平均Recency: {metrics['avg_recency']:.1f} 天")
        print(f"  平均Frequency: {metrics['avg_frequency']:.1f} 次")
        print(f"  平均Monetary: £{metrics['avg_monetary']:,.2f}")
        print(f"  总消费: £{metrics['total_monetary']:,.2f}")

    # 6. 保存结果
    rfm_features_path = os.path.join(project_root, RFM_FEATURES_PATH)
    save_rfm_results(rfm, rfm_features_path)

    print("\n" + "=" * 60)
    print("RFM分析完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
