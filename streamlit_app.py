"""
零售客户分析系统 - Streamlit应用
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config.constants import *

# 设置页面配置
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 缓存数据加载
@st.cache_data
def load_data():
    """加载数据"""
    data = {}

    try:
        data['cleaned'] = pd.read_csv(CLEANED_DATA_PATH, parse_dates=['InvoiceDate'])
    except:
        data['cleaned'] = None

    try:
        data['rfm'] = pd.read_csv(RFM_FEATURES_PATH)
    except:
        data['rfm'] = None

    try:
        data['clustering'] = pd.read_csv(CLUSTERING_RESULTS_PATH)
    except:
        data['clustering'] = None

    try:
        data['prediction'] = pd.read_csv(PURCHASE_PREDICTION_PATH)
    except:
        data['prediction'] = None

    try:
        data['cohort'] = pd.read_csv(COHORT_DATA_PATH.replace('.csv', '_retention.csv'), index_col=0)
    except:
        data['cohort'] = None

    return data


def main():
    """主函数"""

    # 标题
    st.markdown('<div class="main-header">📊 零售客户分析系统</div>', unsafe_allow_html=True)

    # 加载数据
    data = load_data()

    # 侧边栏
    st.sidebar.title("导航")
    page = st.sidebar.radio(
        "选择分析模块",
        ["数据概览", "RFM分析", "Cohort分析", "聚类分析", "购买预测"]
    )

    # 数据概览页面
    if page == "数据概览":
        st.header("📈 数据概览")

        if data['cleaned'] is None:
            st.error("数据未加载，请先运行ETL流程")
            return

        df = data['cleaned']

        # 指标卡片
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("总交易数", f"{df['InvoiceNo'].nunique():,}")

        with col2:
            st.metric("总客户数", f"{df['CustomerID'].nunique():,}")

        with col3:
            st.metric("总产品数", f"{df['StockCode'].nunique():,}")

        with col4:
            st.metric("总销售额", f"£{df['TotalPrice'].sum():,.2f}")

        # 时间范围
        st.subheader("时间范围")
        date_range = f"{df['InvoiceDate'].min().strftime('%Y-%m-%d')} 至 {df['InvoiceDate'].max().strftime('%Y-%m-%d')}"
        st.info(date_range)

        # 销售趋势
        st.subheader("销售趋势")
        df['Month'] = df['InvoiceDate'].dt.to_period('M')
        monthly_sales = df.groupby('Month')['TotalPrice'].sum().reset_index()
        monthly_sales['Month'] = monthly_sales['Month'].astype(str)

        fig = px.line(monthly_sales, x='Month', y='TotalPrice', title='月度销售额')
        fig.update_layout(xaxis_title='月份', yaxis_title='销售额')
        st.plotly_chart(fig, use_container_width=True)

        # 国家分布
        st.subheader("按国家分布")
        country_sales = df.groupby('Country')['TotalPrice'].sum().sort_values(ascending=False).head(10)

        fig = px.bar(x=country_sales.index, y=country_sales.values,
                     title='按国家销售额（Top 10）')
        fig.update_layout(xaxis_title='国家', yaxis_title='销售额')
        st.plotly_chart(fig, use_container_width=True)

    # RFM分析页面
    elif page == "RFM分析":
        st.header("🎯 RFM分析")

        if data['rfm'] is None:
            st.error("RFM数据未加载，请先运行ETL流程")
            return

        df = data['rfm']

        # 客户分层统计
        st.subheader("客户分层统计")

        segment_counts = df['CustomerSegment'].value_counts()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Gold客户", f"{segment_counts.get('Gold', 0):,}")

        with col2:
            st.metric("Silver客户", f"{segment_counts.get('Silver', 0):,}")

        with col3:
            st.metric("Bronze客户", f"{segment_counts.get('Bronze', 0):,}")

        # 分层可视化
        fig = px.pie(values=segment_counts.values, names=segment_counts.index,
                     title='客户分层分布')
        st.plotly_chart(fig, use_container_width=True)

        # RFM分布
        st.subheader("RFM得分分布")

        col1, col2, col3 = st.columns(3)

        with col1:
            fig_r = px.histogram(df, x='Recency', nbins=50, title='Recency分布')
            st.plotly_chart(fig_r, use_container_width=True)

        with col2:
            fig_f = px.histogram(df, x='Frequency', nbins=50, title='Frequency分布')
            st.plotly_chart(fig_f, use_container_width=True)

        with col3:
            fig_m = px.histogram(df, x='Monetary', nbins=50, title='Monetary分布')
            st.plotly_chart(fig_m, use_container_width=True)

        # RFM散点图
        st.subheader("RFM关系")

        fig = px.scatter(df, x='Frequency', y='Monetary', color='Recency',
                         title='Frequency vs Monetary (颜色=Recency)')
        st.plotly_chart(fig, use_container_width=True)

    # Cohort分析页面
    elif page == "Cohort分析":
        st.header("👥 Cohort分析")

        if data['cohort'] is None:
            st.error("Cohort数据未加载，请先运行ETL流程")
            return

        retention = data['cohort']

        # 留存率热图
        st.subheader("客户留存率热图")

        fig = px.imshow(
            retention.values,
            labels=dict(x="月数", y="Cohort", color="留存率"),
            x=retention.columns,
            y=[str(c) for c in retention.index],
            color_continuous_scale='viridis',
            title='客户留存率'
        )
        fig.update_layout(
            xaxis_title="距离首次购买的月数",
            yaxis_title="Cohort月份"
        )
        st.plotly_chart(fig, use_container_width=True)

        # 留存率趋势
        st.subheader("平均留存率趋势")

        avg_retention = retention.mean(axis=0)
        fig = px.line(x=avg_retention.index, y=avg_retention.values,
                     title='平均留存率趋势')
        fig.update_layout(xaxis_title='月数', yaxis_title='留存率')
        st.plotly_chart(fig, use_container_width=True)

    # 聚类分析页面
    elif page == "聚类分析":
        st.header("🔍 聚类分析")

        if data['clustering'] is None:
            st.error("聚类数据未加载，请先运行ETL流程")
            return

        df = data['clustering']

        # 聚类统计
        st.subheader("聚类统计")

        cluster_counts = df['Cluster_Label'].value_counts()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("低价值客户", f"{cluster_counts.get('低价值客户', 0):,}")

        with col2:
            st.metric("中等价值客户", f"{cluster_counts.get('中等价值客户', 0):,}")

        with col3:
            st.metric("高价值VIP客户", f"{cluster_counts.get('高价值VIP客户', 0):,}")

        # 聚类特征对比
        st.subheader("聚类特征对比")

        cluster_stats = df.groupby('Cluster_Label')[['Recency', 'Frequency', 'Monetary']].mean()

        fig = go.Figure()

        for cluster in cluster_stats.index:
            fig.add_trace(go.Scatterpolar(
                r=cluster_stats.loc[cluster].values,
                theta=['Recency', 'Frequency', 'Monetary'],
                fill='toself',
                name=cluster
            ))

        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True)),
            showlegend=True,
            title='聚类特征雷达图'
        )
        st.plotly_chart(fig, use_container_width=True)

        # 业务洞察
        st.subheader("业务洞察与营销策略")

        for cluster_id in range(3):
            cluster_data = df[df['Cluster'] == cluster_id]
            if len(cluster_data) > 0:
                with st.expander(f"聚类 {cluster_id}: {cluster_data.iloc[0]['Cluster_Label']}"):
                    st.write(f"**客户数量**: {len(cluster_data):,}")
                    st.write(f"**业务洞察**: {cluster_data.iloc[0]['Business_Insight']}")
                    st.write(f"**营销策略**: {cluster_data.iloc[0]['Marketing_Strategy']}")

    # 购买预测页面
    elif page == "购买预测":
        st.header("🤖 购买预测")

        if data['prediction'] is None:
            st.error("预测数据未加载，请先运行ETL流程")
            return

        df = data['prediction']

        # 模型性能对比
        st.subheader("模型性能对比")

        df_long = df.melt(id_vars='Model', var_name='Metric', value_name='Value')

        fig = px.bar(df_long, x='Model', y='Value', color='Metric',
                     barmode='group', title='模型性能对比')
        fig.update_layout(yaxis_title='得分', xaxis_title='模型')
        st.plotly_chart(fig, use_container_width=True)

        # 详细性能表
        st.subheader("详细性能指标")

        styled_df = df.style.format({
            'Accuracy': '{:.4f}',
            'Precision': '{:.4f}',
            'Recall': '{:.4f}',
            'F1 Score': '{:.4f}',
            'ROC AUC': '{:.4f}'
        })
        st.dataframe(styled_df, use_container_width=True)

        # 最佳模型
        best_model = df.loc[df['Accuracy'].idxmax()]
        st.success(f"最佳模型: {best_model['Model']} (准确率: {best_model['Accuracy']:.4f})")


if __name__ == "__main__":
    main()
