"""
Cohort分析脚本
分析客户留存和生命周期
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.constants import CLEANED_DATA_PATH, COHORT_DATA_PATH


def calculate_cohort_index(df):
    """
    计算cohort索引

    Args:
        df (pd.DataFrame): 清洗后的数据

    Returns:
        pd.DataFrame: 带cohort索引的数据
    """
    print("计算cohort索引...")

    # 计算每个客户的首次购买日期
    df['FirstPurchase'] = df.groupby('CustomerID')['InvoiceDate'].transform('min')

    # 转换为月份
    df['CohortMonth'] = df['FirstPurchase'].dt.to_period('M')
    df['OrderMonth'] = df['InvoiceDate'].dt.to_period('M')

    # 计算cohort索引（距离首次购买的月数）
    df['CohortIndex'] = (
        df['OrderMonth'] - df['CohortMonth']
    ).apply(lambda x: x.n)

    print(f"Cohort索引计算完成")
    return df


def create_cohort_data(df):
    """
    创建cohort数据

    Args:
        df (pd.DataFrame): 带cohort索引的数据

    Returns:
        pd.DataFrame: Cohort数据（客户数）
    """
    print("创建cohort数据...")

    # 计算每个cohort每个月的客户数
    cohort_data = df.groupby(
        ['CohortMonth', 'CohortIndex']
    )['CustomerID'].nunique().reset_index()

    cohort_pivot = cohort_data.pivot(
        index='CohortMonth',
        columns='CohortIndex',
        values='CustomerID'
    )

    print(f"Cohort数据创建完成，形状: {cohort_pivot.shape}")
    return cohort_pivot


def calculate_retention_rate(cohort_pivot):
    """
    计算留存率

    Args:
        cohort_pivot (pd.DataFrame): Cohot数据

    Returns:
        pd.DataFrame: 留存率
    """
    print("计算留存率...")

    # 获取每个cohort的初始客户数
    cohort_sizes = cohort_pivot.iloc[:, 0]

    # 计算留存率
    retention = cohort_pivot.divide(cohort_sizes, axis=0)

    print(f"留存率计算完成")
    return retention


def analyze_retention_patterns(retention):
    """
    分析留存率模式

    Args:
        retention (pd.DataFrame): 留存率

    Returns:
        dict: 分析结果
    """
    print("分析留存率模式...")

    analysis = {
        'avg_monthly_retention': {},
        'special_cohorts': [],
        'special_periods': [],
        'trends': []
    }

    # 平均每月留存率
    for month in retention.columns:
        if month > 0:  # 跳过第0个月（初始月份）
            analysis['avg_monthly_retention'][month] = retention[month].mean()

    # 识别特殊cohort
    for cohort in retention.index:
        if retention.loc[cohort, 1] > 0.3:  # 第1个月留存率 > 30%
            analysis['special_cohorts'].append({
                'cohort': str(cohort),
                'retention_rate_month1': retention.loc[cohort, 1]
            })

    # 识别特殊时期（如Black Friday）
    # 假设10月、11月有特殊活动
    for month in retention.columns:
        if month > 0 and retention[month].mean() > 0.25:
            analysis['special_periods'].append({
                'month': month,
                'avg_retention': retention[month].mean()
            })

    # 趋势分析
    if len(analysis['avg_monthly_retention']) > 3:
        recent_retention = list(analysis['avg_monthly_retention'].values())[-3:]
        if recent_retention[-1] > recent_retention[0]:
            analysis['trends'].append("留存率近期呈上升趋势")
        else:
            analysis['trends'].append("留存率近期呈下降趋势")

    print("留存率模式分析完成")
    return analysis


def save_cohort_results(cohort_pivot, retention, filepath):
    """
    保存cohort结果

    Args:
        cohort_pivot (pd.DataFrame): Cohort数据
        retention (pd.DataFrame): 留存率
        filepath (str): 保存路径
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    # 保存cohort数据
    cohort_pivot.to_csv(filepath.replace('.csv', '_cohort_counts.csv'))
    retention.to_csv(filepath.replace('.csv', '_retention.csv'))

    print(f"Cohort结果已保存至: {filepath}")


def main():
    """
    主函数
    """
    print("=" * 60)
    print("Cohort分析流程")
    print("=" * 60)

    # 1. 加载清洗后的数据
    cleaned_path = os.path.join(project_root, CLEANED_DATA_PATH)
    df = pd.read_csv(cleaned_path, parse_dates=['InvoiceDate'])
    print(f"加载数据: {len(df)} 行")

    # 2. 计算cohort索引
    df = calculate_cohort_index(df)

    # 3. 创建cohort数据
    cohort_pivot = create_cohort_data(df)

    # 4. 计算留存率
    retention = calculate_retention_rate(cohort_pivot)

    # 5. 分析留存率模式
    analysis = analyze_retention_patterns(retention)

    # 输出分析结果
    print("\n" + "=" * 60)
    print("留存率分析结果:")
    print("=" * 60)
    print("\n平均每月留存率:")
    for month, rate in analysis['avg_monthly_retention'].items():
        print(f"  第{month}个月: {rate:.2%}")

    if analysis['special_cohorts']:
        print("\n特殊Cohort（第1个月留存率 > 30%）:")
        for cohort in analysis['special_cohorts']:
            print(f"  {cohort['cohort']}: {cohort['retention_rate_month1']:.2%}")

    if analysis['special_periods']:
        print("\n特殊时期（高留存率月份）:")
        for period in analysis['special_periods']:
            print(f"  第{period['month']}个月: {period['avg_retention']:.2%}")

    if analysis['trends']:
        print("\n趋势:")
        for trend in analysis['trends']:
            print(f"  {trend}")

    # 6. 保存结果
    results_path = os.path.join(project_root, COHORT_DATA_PATH)
    save_cohort_results(cohort_pivot, retention, results_path)

    print("\n" + "=" * 60)
    print("Cohort分析完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
