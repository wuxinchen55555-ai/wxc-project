"""
商品品类分析模块
分析不同商品品类的销售表现和客户偏好
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.constants import DATA_CLEANED_PATH, DATA_PROCESSED_PATH


def extract_category(description):
    """
    从商品描述中提取品类信息

    Args:
        description (str): 商品描述

    Returns:
        str: 商品品类
    """
    if pd.isna(description):
        return 'Unknown'

    desc = str(description).lower()

    # 定义品类关键词
    categories = {
        'Home Decor': ['glass', 'jar', 'vase', 'candle', 'frame', 'decoration', 'box', 'sign'],
        'Kitchen': ['spoon', 'fork', 'knife', 'plate', 'bowl', 'cup', 'mug', 'teapot', 'pan', 'cake', 'baking'],
        'Toys & Games': ['game', 'toy', 'puzzle', 'ball', 'doll', 'play', 'lego', 'building'],
        'Accessories': ['bag', 'purse', 'wallet', 'belt', 'jewelry', 'necklace', 'bracelet', 'ring', 'earring'],
        'Clothing': ['shirt', 'dress', 'coat', 'jacket', 'skirt', 'trouser', 't-shirt', 'cardigan', 'jumper'],
        'Office': ['notebook', 'pen', 'pencil', 'eraser', 'ruler', 'folder', 'paper', 'stapler'],
        'Gifts & Decor': ['gift', 'card', 'wrap', 'ribbon', 'christmas', 'holiday', 'ornament'],
        'Storage': ['basket', 'container', 'organizer', 'box', 'crate', 'drawer'],
        'Garden': ['plant', 'flower', 'pot', 'watering', 'gardening', 'seeds'],
        'Health & Beauty': ['cream', 'soap', 'lotion', 'perfume', 'makeup', 'brush', 'comb']
    }

    # 匹配品类
    for category, keywords in categories.items():
        if any(keyword in desc for keyword in keywords):
            return category

    return 'Other'


def main():
    """
    执行商品品类分析
    """
    print("\n" + "=" * 60)
    print("商品品类分析")
    print("=" * 60 + "\n")

    # 读取清洗后的数据
    cleaned_path = project_root / DATA_CLEANED_PATH
    df = pd.read_csv(cleaned_path / 'cleaned_retail.csv')

    print(f"✓ 加载数据: {len(df):,} 行\n")

    # 提取品类
    df['Category'] = df['Description'].apply(extract_category)

    # 品类销售统计
    print("[1] 品类销售统计")
    print("-" * 60)

    category_sales = df.groupby('Category').agg({
        'InvoiceNo': 'count',
        'Quantity': 'sum',
        'UnitPrice': 'mean',
        'TotalPrice': 'sum'
    }).round(2)
    category_sales.columns = ['订单数', '销量', '平均单价', '总销售额']
    category_sales = category_sales.sort_values('总销售额', ascending=False)

    print(category_sales)
    print()

    # 品类客户偏好
    print("[2] 品类客户偏好")
    print("-" * 60)

    category_customers = df.groupby('Category')['CustomerID'].nunique()
    category_customers = category_customers.sort_values(ascending=False)

    for category, customers in category_customers.items():
        percentage = customers / df['CustomerID'].nunique() * 100
        print(f"{category}: {customers:,} 客户 ({percentage:.1f}%)")
    print()

    # 品类季节性分析
    print("[3] 品类季节性分析")
    print("-" * 60)

    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Month'] = df['InvoiceDate'].dt.month
    df['Quarter'] = df['InvoiceDate'].dt.quarter

    seasonal_sales = df.pivot_table(
        index='Category',
        columns='Quarter',
        values='TotalPrice',
        aggfunc='sum',
        fill_value=0
    ).round(2)
    print("各品类季度销售额:")
    print(seasonal_sales)
    print()

    # 保存结果
    output_path = project_root / DATA_PROCESSED_PATH
    category_analysis = pd.DataFrame({
        'Category': category_sales.index,
        'OrderCount': category_sales['订单数'].values,
        'TotalQuantity': category_sales['销量'].values,
        'AvgUnitPrice': category_sales['平均单价'].values,
        'TotalRevenue': category_sales['总销售额'].values,
        'UniqueCustomers': category_customers.values,
        'CustomerPercentage': (category_customers.values / df['CustomerID'].nunique() * 100).round(2)
    })

    category_analysis.to_csv(output_path / 'category_analysis.csv', index=False)
    print(f"✓ 保存品类分析: {output_path / 'category_analysis.csv'}")

    # 保存品类详细数据
    df.to_csv(output_path / 'data_with_category.csv', index=False)
    print(f"✓ 保存品类数据: {output_path / 'data_with_category.csv'}")

    print("\n" + "=" * 60)
    print("✓ 商品品类分析完成!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
