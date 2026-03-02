"""
客户流失预测模块
使用机器学习预测客户流失风险
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import joblib

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.constants import DATA_PROCESSED_PATH, MODELS_PATH
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import xgboost as xgb


def prepare_churn_features(df_rfm):
    """
    准备流失预测特征

    Args:
        df_rfm (pd.DataFrame): RFM数据

    Returns:
        pd.DataFrame: 特征数据
    """
    # 复制数据
    df = df_rfm.copy()

    # 定义流失标签
    # 规则: Recency > 90天 且 Frequency < 2
    df['Churn_Label'] = ((df['Recency'] > 90) & (df['Frequency'] < 2)).astype(int)

    # 特征工程
    df['RFM_Score_Squared'] = df['RFM_Score'] ** 2
    df['Recency_Frequency_Interaction'] = df['Recency'] * df['Frequency']

    # 对数变换
    df['Log_Monetary'] = np.log1p(df['Monetary'])

    # 特征列表
    feature_columns = [
        'Recency',
        'Frequency',
        'Monetary',
        'RFM_Score',
        'RFM_Score_Squared',
        'Recency_Frequency_Interaction',
        'Log_Monetary'
    ]

    return df[['CustomerID', 'Churn_Label'] + feature_columns]


def train_churn_models(X_train, y_train):
    """
    训练多个流失预测模型

    Args:
        X_train: 训练特征
        y_train: 训练标签

    Returns:
        dict: 模型字典
    """
    models = {}

    # XGBoost
    xgb_model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        eval_metric='logloss'
    )
    xgb_model.fit(X_train, y_train)
    models['XGBoost'] = xgb_model

    # Random Forest
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42
    )
    rf_model.fit(X_train, y_train)
    models['Random Forest'] = rf_model

    # Gradient Boosting
    gb_model = GradientBoostingClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42
    )
    gb_model.fit(X_train, y_train)
    models['Gradient Boosting'] = gb_model

    return models


def evaluate_models(models, X_test, y_test):
    """
    评估模型性能

    Args:
        models: 模型字典
        X_test: 测试特征
        y_test: 测试标签

    Returns:
        pd.DataFrame: 性能对比
    """
    results = []

    for name, model in models.items():
        # 预测
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        # 指标
        report = classification_report(y_test, y_pred, output_dict=True)
        auc = roc_auc_score(y_test, y_prob)

        results.append({
            'Model': name,
            'Accuracy': report['accuracy'],
            'Precision': report['weighted avg']['precision'],
            'Recall': report['weighted avg']['recall'],
            'F1-Score': report['weighted avg']['f1-score'],
            'AUC': auc
        })

    return pd.DataFrame(results)


def main():
    """
    执行客户流失预测
    """
    print("\n" + "=" * 60)
    print("客户流失预测")
    print("=" * 60 + "\n")

    # 读取RFM数据
    processed_path = project_root / DATA_PROCESSED_PATH
    df_rfm = pd.read_csv(processed_path / 'rfm_features.csv')

    print(f"✓ 加载RFM数据: {len(df_rfm):,} 行\n")

    # 准备特征
    df = prepare_churn_features(df_rfm)
    print(f"✓ 准备特征数据")
    print(f"  - 流失客户: {df['Churn_Label'].sum():,} ({df['Churn_Label'].mean()*100:.2f}%)")
    print(f"  - 活跃客户: {(1-df['Churn_Label']).sum():,} ({(1-df['Churn_Label']).mean()*100:.2f}%)\n")

    # 特征和标签
    feature_columns = [
        'Recency',
        'Frequency',
        'Monetary',
        'RFM_Score',
        'RFM_Score_Squared',
        'Recency_Frequency_Interaction',
        'Log_Monetary'
    ]

    X = df[feature_columns]
    y = df['Churn_Label']
    customer_ids = df['CustomerID']

    # 数据标准化
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )

    print("[1] 训练模型")
    print("-" * 60)

    models = train_churn_models(X_train, y_train)
    print(f"✓ 训练完成 {len(models)} 个模型\n")

    # 评估模型
    print("[2] 评估模型性能")
    print("-" * 60)

    performance = evaluate_models(models, X_test, y_test)
    print(performance.to_string(index=False))
    print()

    # 选择最佳模型
    best_model_name = performance.loc[performance['AUC'].idxmax(), 'Model']
    best_model = models[best_model_name]

    print(f"✓ 最佳模型: {best_model_name} (AUC: {performance.loc[performance['AUC'].idxmax(), 'AUC']:.4f})\n")

    # 预测所有客户
    print("[3] 预测客户流失风险")
    print("-" * 60)

    all_predictions = best_model.predict_proba(X_scaled)[:, 1]

    # 保存预测结果
    results = pd.DataFrame({
        'CustomerID': customer_ids,
        'Churn_Probability': all_predictions,
        'Churn_Risk_Level': pd.cut(
            all_predictions,
            bins=[0, 0.3, 0.7, 1],
            labels=['Low', 'Medium', 'High']
        ),
        'Actual_Churn': y
    })

    results = results.merge(df_rfm[['CustomerID', 'Recency', 'Frequency', 'Monetary']], on='CustomerID')
    results = results.sort_values('Churn_Probability', ascending=False)

    results.to_csv(processed_path / 'churn_prediction_results.csv', index=False)
    print(f"✓ 保存预测结果: {processed_path / 'churn_prediction_results.csv'}")

    # 保存模型
    models_path = project_root / MODELS_PATH
    models_path.mkdir(exist_ok=True)

    joblib.dump(best_model, models_path / 'churn_prediction_model.pkl')
    joblib.dump(scaler, models_path / 'churn_scaler.pkl')

    print(f"✓ 保存模型: {models_path / 'churn_prediction_model.pkl'}")

    # 打印高风险客户
    high_risk_customers = results[results['Churn_Risk_Level'] == 'High'].head(10)
    print("\n[4] 高风险客户 (Top 10)")
    print("-" * 60)
    print(high_risk_customers[['CustomerID', 'Churn_Probability', 'Recency', 'Frequency', 'Monetary']].to_string(index=False))

    print("\n" + "=" * 60)
    print("✓ 客户流失预测完成!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
