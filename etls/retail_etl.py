"""
零售数据ETL脚本
数据清洗、转换和加载
"""

import pandas as pd
import numpy as np
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.constants import RAW_DATA_PATH, CLEANED_DATA_PATH


def load_data(filepath):
    """
    加载原始数据

    Args:
        filepath (str): 原始数据文件路径

    Returns:
        pd.DataFrame: 原始数据
    """
    print(f"正在加载数据: {filepath}")
    df = pd.read_csv(filepath, encoding='latin1')
    print(f"数据加载完成，共 {len(df)} 行，{len(df.columns)} 列")
    return df


def clean_data(df):
    """
    清洗数据

    Args:
        df (pd.DataFrame): 原始数据

    Returns:
        pd.DataFrame: 清洗后的数据
    """
    print("开始数据清洗...")

    # 删除缺失的CustomerID
    original_count = len(df)
    df = df.dropna(subset=['Customer ID'])
    print(f"删除缺失CustomerID的记录: {original_count - len(df)} 行")

    # 2. 删除负数量和负价格的记录
    original_count = len(df)
    df = df[(df['Quantity'] > 0) & (df['Price'] > 0)]
    print(f"删除负数量或负价格的记录: {original_count - len(df)} 行")

    # 3. 转换数据类型
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Customer ID'] = df['Customer ID'].astype(int)

    # 4. 删除重复记录
    original_count = len(df)
    df = df.drop_duplicates()
    print(f"删除重复记录: {original_count - len(df)} 行")

    # 5. 添加计算字段
    df['TotalPrice'] = df['Quantity'] * df['Price']

    # 重命名列以匹配后续分析
    df = df.rename(columns={
        'Invoice': 'InvoiceNo',
        'Price': 'UnitPrice',
        'Customer ID': 'CustomerID'
    })

    print(f"数据清洗完成，最终数据量: {len(df)} 行")
    return df


def filter_data(df, start_date='2010-01-01', end_date='2011-12-09'):
    """
    按日期范围过滤数据

    Args:
        df (pd.DataFrame): 清洗后的数据
        start_date (str): 开始日期
        end_date (str): 结束日期

    Returns:
        pd.DataFrame: 过滤后的数据
    """
    print(f"按日期过滤: {start_date} 至 {end_date}")
    df = df[(df['InvoiceDate'] >= start_date) & (df['InvoiceDate'] <= end_date)]
    print(f"过滤后数据量: {len(df)} 行")
    return df


def save_data(df, filepath):
    """
    保存清洗后的数据

    Args:
        df (pd.DataFrame): 清洗后的数据
        filepath (str): 保存路径
    """
    # 确保目录存在
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    df.to_csv(filepath, index=False)
    print(f"数据已保存至: {filepath}")


def get_data_summary(df):
    """
    获取数据摘要

    Args:
        df (pd.DataFrame): 数据

    Returns:
        dict: 数据摘要
    """
    summary = {
        'total_records': len(df),
        'total_customers': df['CustomerID'].nunique(),
        'total_products': df['StockCode'].nunique(),
        'total_transactions': df['InvoiceNo'].nunique(),
        'date_range': {
            'start': df['InvoiceDate'].min().strftime('%Y-%m-%d'),
            'end': df['InvoiceDate'].max().strftime('%Y-%m-%d')
        },
        'total_revenue': df['TotalPrice'].sum(),
        'countries': df['Country'].nunique()
    }
    return summary


def main():
    """
    主函数
    """
    print("=" * 60)
    print("零售数据ETL流程")
    print("=" * 60)

    # 1. 加载数据
    raw_data_path = os.path.join(project_root, RAW_DATA_PATH)
    df = load_data(raw_data_path)

    # 2. 清洗数据
    df_cleaned = clean_data(df)

    # 3. 过滤数据
    df_filtered = filter_data(df_cleaned)

    # 4. 数据摘要
    summary = get_data_summary(df_filtered)
    print("\n" + "=" * 60)
    print("数据摘要:")
    print("=" * 60)
    for key, value in summary.items():
        if isinstance(value, dict):
            print(f"{key}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key}: {value:,}")

    # 5. 保存数据
    cleaned_data_path = os.path.join(project_root, CLEANED_DATA_PATH)
    save_data(df_filtered, cleaned_data_path)

    print("\n" + "=" * 60)
    print("ETL流程完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
