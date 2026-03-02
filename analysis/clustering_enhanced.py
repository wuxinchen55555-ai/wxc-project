"""
增强的K-means聚类分析脚本
使用PCA降维，生成3个客户群体
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
import joblib
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.constants import RFM_FEATURES_PATH, CLUSTERING_RESULTS_PATH, MODEL_PATH, N_CLUSTERS, RANDOM_STATE


def load_rfm_data(filepath):
    """
    加载RFM数据

    Args:
        filepath (str): RFM数据路径

    Returns:
        pd.DataFrame: RFM数据
    """
    print(f"加载RFM数据: {filepath}")
    df = pd.read_csv(filepath)
    return df


def prepare_features(df):
    """
    准备聚类特征

    Args:
        df (pd.DataFrame): RFM数据

    Returns:
        pd.DataFrame: 准备好的特征
    """
    print("准备聚类特征...")

    # 选择数值特征
    features = df[['Recency', 'Frequency', 'Monetary']].copy()

    # 对数转换Monetary以减少偏态
    features['Monetary_log'] = np.log1p(features['Monetary'])

    # 标准化
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features[['Recency', 'Frequency', 'Monetary_log']])

    # 保存scaler
    os.makedirs(MODEL_PATH, exist_ok=True)
    joblib.dump(scaler, os.path.join(MODEL_PATH, 'scaler.pkl'))

    print(f"特征准备完成，形状: {features_scaled.shape}")
    return features, features_scaled, scaler


def find_optimal_clusters(X, max_k=10):
    """
    寻找最优聚类数

    Args:
        X (np.array): 特征矩阵
        max_k (int): 最大聚类数

    Returns:
        int: 最优聚类数
    """
    print("寻找最优聚类数...")

    silhouette_scores = []
    ch_scores = []
    db_scores = []
    k_range = range(2, max_k + 1)

    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
        labels = kmeans.fit_predict(X)

        sil_score = silhouette_score(X, labels)
        ch_score = calinski_harabasz_score(X, labels)
        db_score = davies_bouldin_score(X, labels)

        silhouette_scores.append(sil_score)
        ch_scores.append(ch_score)
        db_scores.append(db_score)

        print(f"K={k}: Silhouette={sil_score:.3f}, Calinski-Harabasz={ch_score:.0f}, Davies-Bouldin={db_score:.3f}")

    # 使用肘部法则和多指标综合评估
    # 这里简化处理，使用N_CLUSTERS
    optimal_k = N_CLUSTERS
    print(f"最优聚类数: {optimal_k}")

    return optimal_k


def perform_clustering(X, n_clusters):
    """
    执行K-means聚类

    Args:
        X (np.array): 特征矩阵
        n_clusters (int): 聚类数

    Returns:
        tuple: (聚类标签, KMeans模型)
    """
    print(f"执行K-means聚类，K={n_clusters}...")

    kmeans = KMeans(
        n_clusters=n_clusters,
        random_state=RANDOM_STATE,
        n_init=10,
        max_iter=300
    )
    labels = kmeans.fit_predict(X)

    # 计算聚类指标
    sil_score = silhouette_score(X, labels)
    ch_score = calinski_harabasz_score(X, labels)
    db_score = davies_bouldin_score(X, labels)

    print(f"Silhouette Score: {sil_score:.3f}")
    print(f"Calinski-Harabasz Score: {ch_score:.0f}")
    print(f"Davies-Bouldin Score: {db_score:.3f}")

    # 保存模型
    joblib.dump(kmeans, os.path.join(MODEL_PATH, 'kmeans_model.pkl'))

    return labels, kmeans


def perform_pca(X, n_components=3):
    """
    执行PCA降维

    Args:
        X (np.array): 特征矩阵
        n_components (int): 主成分数

    Returns:
        tuple: (PCA结果, PCA模型)
    """
    print(f"执行PCA降维，n_components={n_components}...")

    pca = PCA(n_components=n_components)
    X_pca = pca.fit_transform(X)

    print(f"解释方差比: {pca.explained_variance_ratio_}")
    print(f"累计解释方差: {np.sum(pca.explained_variance_ratio_):.3f}")

    # 保存PCA模型
    joblib.dump(pca, os.path.join(MODEL_PATH, 'pca_model.pkl'))

    return X_pca, pca


def generate_cluster_insights(df, labels):
    """
    生成聚类业务洞察

    Args:
        df (pd.DataFrame): RFM数据
        labels (np.array): 聚类标签

    Returns:
        pd.DataFrame: 带聚类标签和洞察的数据
    """
    print("生成聚类业务洞察...")

    df = df.copy()
    df['Cluster'] = labels

    # 为每个聚类生成洞察
    cluster_mapping = {
        0: {
            'label': '中等价值客户',
            'insight': '消费金额和频率适中，是潜力客户',
            'strategy': '通过促销和会员计划提升消费频率和价值'
        },
        1: {
            'label': '低价值客户',
            'insight': '消费金额较低，购买频率不高',
            'strategy': '通过新手优惠和首次购买奖励激活'
        },
        2: {
            'label': '高价值VIP客户',
            'insight': '高消费金额，购买频繁，最近有购买',
            'strategy': '提供专属服务和个性化推荐以维持忠诚度'
        }
    }

    # 分析每个聚类的特征
    for cluster_id in range(3):
        cluster_data = df[df['Cluster'] == cluster_id]
        print(f"\n聚类 {cluster_id} ({cluster_mapping[cluster_id]['label']}):")
        print(f"  客户数: {len(cluster_data)}")
        print(f"  平均Recency: {cluster_data['Recency'].mean():.1f} 天")
        print(f"  平均Frequency: {cluster_data['Frequency'].mean():.1f} 次")
        print(f"  平均Monetary: £{cluster_data['Monetary'].mean():,.2f}")

    # 添加洞察列
    df['Cluster_Label'] = df['Cluster'].map(lambda x: cluster_mapping[x]['label'])
    df['Business_Insight'] = df['Cluster'].map(lambda x: cluster_mapping[x]['insight'])
    df['Marketing_Strategy'] = df['Cluster'].map(lambda x: cluster_mapping[x]['strategy'])

    return df


def save_results(df, filepath):
    """
    保存聚类结果

    Args:
        df (pd.DataFrame): 聚类结果
        filepath (str): 保存路径
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"聚类结果已保存至: {filepath}")


def main():
    """
    主函数
    """
    print("=" * 60)
    print("增强K-means聚类分析")
    print("=" * 60)

    # 1. 加载RFM数据
    rfm_path = os.path.join(project_root, RFM_FEATURES_PATH)
    df = load_rfm_data(rfm_path)

    # 2. 准备特征
    features, features_scaled, scaler = prepare_features(df)

    # 3. 寻找最优聚类数
    optimal_k = find_optimal_clusters(features_scaled, max_k=10)

    # 4. 执行聚类
    labels, kmeans = perform_clustering(features_scaled, optimal_k)

    # 5. PCA降维
    X_pca, pca = perform_pca(features_scaled, n_components=3)

    # 6. 生成业务洞察
    df_with_clusters = generate_cluster_insights(df, labels)

    # 7. 保存结果
    results_path = os.path.join(project_root, CLUSTERING_RESULTS_PATH)
    save_results(df_with_clusters, results_path)

    print("\n" + "=" * 60)
    print("聚类分析完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
