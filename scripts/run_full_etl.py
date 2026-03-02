"""
完整ETL流程运行脚本
依次执行：数据清洗 -> RFM分析 -> Cohort分析 -> 聚类分析 -> 购买预测
        -> 商品品类分析 -> 季节性分析 -> 客户流失预测
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from etls.retail_etl import main as run_etl
from analysis.rfm_analysis import main as run_rfm
from analysis.cohort_analysis import main as run_cohort
from analysis.clustering_enhanced import main as run_clustering
from analysis.purchase_prediction import main as run_prediction
from analysis.category_analysis import main as run_category
from analysis.seasonal_analysis import main as run_seasonal
from analysis.churn_prediction import main as run_churn


def main():
    """
    运行完整ETL流程
    """
    print("\n" + "=" * 80)
    print("开始完整ETL流程")
    print("=" * 80 + "\n")

    # 1. 数据清洗
    print("\n[步骤 1/8] 数据清洗")
    print("-" * 80)
    try:
        run_etl()
    except Exception as e:
        print(f"数据清洗失败: {e}")
        raise

    # 2. RFM分析
    print("\n[步骤 2/8] RFM分析")
    print("-" * 80)
    try:
        run_rfm()
    except Exception as e:
        print(f"RFM分析失败: {e}")
        raise

    # 3. Cohort分析
    print("\n[步骤 3/8] Cohort分析")
    print("-" * 80)
    try:
        run_cohort()
    except Exception as e:
        print(f"Cohort分析失败: {e}")
        raise

    # 4. 聚类分析
    print("\n[步骤 4/8] 聚类分析")
    print("-" * 80)
    try:
        run_clustering()
    except Exception as e:
        print(f"聚类分析失败: {e}")
        raise

    # 5. 购买预测
    print("\n[步骤 5/8] 购买预测")
    print("-" * 80)
    try:
        run_prediction()
    except Exception as e:
        print(f"购买预测失败: {e}")
        raise

    # 6. 商品品类分析
    print("\n[步骤 6/8] 商品品类分析")
    print("-" * 80)
    try:
        run_category()
    except Exception as e:
        print(f"商品品类分析失败: {e}")
        raise

    # 7. 季节性趋势分析
    print("\n[步骤 7/8] 季节性趋势分析")
    print("-" * 80)
    try:
        run_seasonal()
    except Exception as e:
        print(f"季节性趋势分析失败: {e}")
        raise

    # 8. 客户流失预测
    print("\n[步骤 8/8] 客户流失预测")
    print("-" * 80)
    try:
        run_churn()
    except Exception as e:
        print(f"客户流失预测失败: {e}")
        raise

    print("\n" + "=" * 80)
    print("完整ETL流程成功完成!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
