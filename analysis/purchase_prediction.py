"""
购买预测脚本
使用多种机器学习模型预测客户购买行为
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, classification_report
from xgboost import XGBClassifier
import joblib
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.constants import RFM_FEATURES_PATH, PURCHASE_PREDICTION_PATH, MODEL_PATH, RANDOM_STATE, TEST_SIZE


def load_data(filepath):
    """
    加载RFM数据

    Args:
        filepath (str): RFM数据路径

    Returns:
        pd.DataFrame: RFM数据
    """
    print(f"加载数据: {filepath}")
    df = pd.read_csv(filepath)
    return df


def prepare_features(df):
    """
    准备预测特征和目标变量

    Args:
        df (pd.DataFrame): RFM数据

    Returns:
        tuple: (X, y, feature_names)
    """
    print("准备预测特征...")

    # 选择特征
    feature_names = ['Recency', 'Frequency', 'Monetary', 'RFM_Score']

    X = df[feature_names].copy()

    # 对Monetary进行对数转换
    X['Monetary_log'] = np.log1p(X['Monetary'])
    feature_names.append('Monetary_log')

    # 创建目标变量：高价值客户（RFM_Score > 8）
    y = (df['RFM_Score'] > 8).astype(int)

    print(f"目标变量分布:")
    print(f"  低价值客户 (0): {sum(y == 0)} ({sum(y == 0) / len(y) * 100:.2f}%)")
    print(f"  高价值客户 (1): {sum(y == 1)} ({sum(y == 1) / len(y) * 100:.2f}%)")

    return X, y, feature_names


def train_models(X_train, y_train):
    """
    训练多个模型

    Args:
        X_train (pd.DataFrame): 训练特征
        y_train (pd.Series): 训练目标

    Returns:
        dict: 训练好的模型
    """
    print("训练模型...")

    models = {}

    # 1. XGBoost
    print("  训练XGBoost...")
    xgb_model = XGBClassifier(
        random_state=RANDOM_STATE,
        n_estimators=100,
        max_depth=3,
        learning_rate=0.1
    )
    xgb_model.fit(X_train, y_train)
    models['XGBoost'] = xgb_model

    # 2. Random Forest
    print("  训练Random Forest...")
    rf_model = RandomForestClassifier(
        random_state=RANDOM_STATE,
        n_estimators=100,
        max_depth=10
    )
    rf_model.fit(X_train, y_train)
    models['Random Forest'] = rf_model

    # 3. Gradient Boosting
    print("  训练Gradient Boosting...")
    gb_model = GradientBoostingClassifier(
        random_state=RANDOM_STATE,
        n_estimators=100,
        max_depth=3,
        learning_rate=0.1
    )
    gb_model.fit(X_train, y_train)
    models['Gradient Boosting'] = gb_model

    print("模型训练完成")
    return models


def evaluate_models(models, X_test, y_test):
    """
    评估模型性能

    Args:
        models (dict): 训练好的模型
        X_test (pd.DataFrame): 测试特征
        y_test (pd.Series): 测试目标

    Returns:
        pd.DataFrame: 模型性能对比
    """
    print("评估模型性能...")

    results = []

    for name, model in models.items():
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]

        result = {
            'Model': name,
            'Accuracy': accuracy_score(y_test, y_pred),
            'Precision': precision_score(y_test, y_pred, average='binary'),
            'Recall': recall_score(y_test, y_pred, average='binary'),
            'F1 Score': f1_score(y_test, y_pred, average='binary'),
            'ROC AUC': roc_auc_score(y_test, y_pred_proba)
        }

        results.append(result)
        print(f"\n{name}:")
        print(f"  Accuracy: {result['Accuracy']:.4f}")
        print(f"  Precision: {result['Precision']:.4f}")
        print(f"  Recall: {result['Recall']:.4f}")
        print(f"  F1 Score: {result['F1 Score']:.4f}")
        print(f"  ROC AUC: {result['ROC AUC']:.4f}")

    comparison_df = pd.DataFrame(results)
    return comparison_df


def save_models(models):
    """
    保存模型

    Args:
        models (dict): 训练好的模型
    """
    os.makedirs(MODEL_PATH, exist_ok=True)

    for name, model in models.items():
        filename = name.lower().replace(' ', '_') + '_model.pkl'
        joblib.dump(model, os.path.join(MODEL_PATH, filename))
        print(f"模型已保存: {filename}")


def save_results(comparison_df, filepath):
    """
    保存结果

    Args:
        comparison_df (pd.DataFrame): 模型性能对比
        filepath (str): 保存路径
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    comparison_df.to_csv(filepath, index=False)
    print(f"结果已保存至: {filepath}")


def main():
    """
    主函数
    """
    print("=" * 60)
    print("购买预测分析")
    print("=" * 60)

    # 1. 加载数据
    rfm_path = os.path.join(project_root, RFM_FEATURES_PATH)
    df = load_data(rfm_path)

    # 2. 准备特征
    X, y, feature_names = prepare_features(df)

    # 3. 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    print(f"\n数据划分:")
    print(f"  训练集: {len(X_train)} 样本")
    print(f"  测试集: {len(X_test)} 样本")

    # 4. 训练模型
    models = train_models(X_train, y_train)

    # 5. 评估模型
    comparison_df = evaluate_models(models, X_test, y_test)

    # 6. 保存模型
    save_models(models)

    # 7. 保存结果
    results_path = os.path.join(project_root, PURCHASE_PREDICTION_PATH)
    save_results(comparison_df, results_path)

    # 8. 输出最佳模型
    print("\n" + "=" * 60)
    print("模型性能对比:")
    print("=" * 60)
    print(comparison_df.to_string(index=False))

    best_model = comparison_df.loc[comparison_df['Accuracy'].idxmax()]
    print(f"\n最佳模型: {best_model['Model']}")
    print(f"准确率: {best_model['Accuracy']:.4f}")

    print("\n" + "=" * 60)
    print("购买预测分析完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
