"""
季节性趋势分析模块
分析销售的季节性和周期性模式
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.constants import DATA_CLEANED_PATH, DATA_PROCESSED_PATH


def main():
    """
    执行季节性趋势分析
    """
    print("\n" + "=" * 60)
    print("季节性趋势分析")
    print("=" * 60 + "\n")

    # 读取清洗后的数据
    cleaned_path = project_root / DATA_CLEANED_PATH
    df = pd.read_csv(cleaned_path / 'cleaned_retail.csv')

    print(f"✓ 加载数据: {len(df):,} 行\n")

    # 转换日期
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

    # 时间维度
    df['Year'] = df['InvoiceDate'].dt.year
    df['Month'] = df['InvoiceDate'].dt.month
    df['Quarter'] = df['InvoiceDate'].dt.quarter
    df['DayOfWeek'] = df['InvoiceDate'].dt.dayofweek
    df['Hour'] = df['InvoiceDate'].dt.hour
    df['Week'] = df['InvoiceDate'].dt.isocalendar().week
    df['Day'] = df['InvoiceDate'].dt.day

    # 月度分析
    print("[1] 月度销售趋势")
    print("-" * 60)

    monthly_sales = df.groupby(['Year', 'Month']).agg({
        'InvoiceNo': 'nunique',
        'Quantity': 'sum',
        'TotalPrice': 'sum',
        'CustomerID': 'nunique'
    }).round(2)
    monthly_sales.columns = ['订单数', '销量', '总销售额', '客户数']
    print(monthly_sales.tail(12))
    print()

    # 季度分析
    print("[2] 季度销售对比")
    print("-" * 60)

    quarterly_sales = df.groupby(['Year', 'Quarter']).agg({
        'InvoiceNo': 'nunique',
        'TotalPrice': 'sum',
        'CustomerID': 'nunique'
    }).round(2)
    quarterly_sales.columns = ['订单数', '总销售额', '客户数']
    print(quarterly_sales)
    print()

    # 星期分析
    print("[3] 星期销售分布")
    print("-" * 60)

    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weekday_sales = df.groupby('DayOfWeek').agg({
        'InvoiceNo': 'nunique',
        'TotalPrice': 'sum'
    }).round(2)
    weekday_sales.index = day_names
    weekday_sales.columns = ['订单数', '总销售额']
    print(weekday_sales)
    print()

    # 小时分析
    print("[4] 小时销售分布")
    print("-" * 60)

    hourly_sales = df.groupby('Hour').agg({
        'InvoiceNo': 'nunique',
        'TotalPrice': 'sum',
        'Quantity': 'sum'
    }).round(2)
    hourly_sales.columns = ['订单数', '总销售额', '销量']
    print(hourly_sales)
    print()

    # 年度对比
    print("[5] 年度销售对比")
    print("-" * 60)

    yearly_sales = df.groupby('Year').agg({
        'InvoiceNo': 'nunique',
        'Quantity': 'sum',
        'TotalPrice': 'sum',
        'CustomerID': 'nunique'
    }).round(2)
    yearly_sales.columns = ['订单数', '总销量', '总销售额', '客户数']
    print(yearly_sales)

    # 计算同比增长
    if len(yearly_sales) >= 2:
        prev_year = yearly_sales.iloc[-2]
        curr_year = yearly_sales.iloc[-1]

        growth_rate = (curr_year - prev_year) / prev_year * 100
        print(f"\n年度同比增长率:")
        print(f"  订单数: {growth_rate['订单数']:.1f}%")
        print(f"  销量: {growth_rate['总销量']:.1f}%")
        print(f"  销售额: {growth_rate['总销售额']:.1f}%")
        print(f"  客户数: {growth_rate['客户数']:.1f}%")

    print()

    # 保存月度数据
    output_path = project_root / DATA_PROCESSED_PATH

    monthly_summary = df.groupby(['Year', 'Month']).agg({
        'InvoiceNo': 'nunique',
        'Quantity': 'sum',
        'TotalPrice': 'sum',
        'CustomerID': 'nunique',
        'UnitPrice': 'mean'
    }).round(2)
    monthly_summary.columns = ['OrderCount', 'TotalQuantity', 'TotalRevenue', 'UniqueCustomers', 'AvgUnitPrice']
    monthly_summary.to_csv(output_path / 'monthly_sales_analysis.csv')
    print(f"✓ 保存月度分析: {output_path / 'monthly_sales_analysis.csv'}")

    # 保存季度数据
    quarterly_summary = df.groupby(['Year', 'Quarter']).agg({
        'InvoiceNo': 'nunique',
        'TotalPrice': 'sum',
        'CustomerID': 'nunique'
    }).round(2)
    quarterly_summary.columns = ['OrderCount', 'TotalRevenue', 'UniqueCustomers']
    quarterly_summary.to_csv(output_path / 'quarterly_sales_analysis.csv')
    print(f"✓ 保存季度分析: {output_path / 'quarterly_sales_analysis.csv'}")

    # 保存星期数据
    weekday_summary = df.groupby('DayOfWeek').agg({
        'InvoiceNo': 'nunique',
        'TotalPrice': 'sum',
        'Quantity': 'sum'
    }).round(2)
    weekday_summary.index.name = 'DayOfWeek'
    weekday_summary.columns = ['OrderCount', 'TotalRevenue', 'TotalQuantity']
    weekday_summary.to_csv(output_path / 'weekday_sales_analysis.csv')
    print(f"✓ 保存星期分析: {output_path / 'weekday_sales_analysis.csv'}")

    print("\n" + "=" * 60)
    print("✓ 季节性趋势分析完成!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
