"""
可视化组件模块
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_rfm_distribution(df_rfm):
    """绘制 RFM 分布图"""
    st.subheader("📊 RFM 指标分布")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fig_r = px.histogram(df_rfm, x='Recency', nbins=50, 
                           title='Recency 分布<br>(距上次购买天数)',
                           color_discrete_sequence=['#FF6B6B'])
        fig_r.update_layout(xaxis_title="天数", yaxis_title="客户数")
        st.plotly_chart(fig_r, use_container_width=True)
    
    with col2:
        fig_f = px.histogram(df_rfm, x='Frequency', nbins=50,
                           title='Frequency 分布<br>(购买次数)',
                           color_discrete_sequence=['#4ECDC4'])
        fig_f.update_layout(xaxis_title="次数", yaxis_title="客户数")
        st.plotly_chart(fig_f, use_container_width=True)
    
    with col3:
        fig_m = px.histogram(df_rfm, x='Monetary', nbins=50,
                           title='Monetary 分布<br>(消费金额 £)',
                           color_discrete_sequence=['#45B7D1'])
        fig_m.update_layout(xaxis_title="金额 (£)", yaxis_title="客户数")
        st.plotly_chart(fig_m, use_container_width=True)


def plot_rfm_relationships(df_rfm):
    """绘制 RFM 关系图"""
    st.subheader("🔍 RFM 关系分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.scatter(df_rfm, x='Frequency', y='Monetary', color='Recency',
                        title='Frequency vs Monetary<br>(颜色=Recency)',
                        color_continuous_scale='RdYlGn_r',
                        hover_data=['CustomerID'])
        fig.update_layout(xaxis_title="购买次数", yaxis_title="消费金额 (£)")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.scatter(df_rfm, x='Recency', y='Monetary', color='Frequency',
                        title='Recency vs Monetary<br>(颜色=Frequency)',
                        color_continuous_scale='Blues',
                        hover_data=['CustomerID'])
        fig.update_layout(xaxis_title="距上次购买天数", yaxis_title="消费金额 (£)")
        st.plotly_chart(fig, use_container_width=True)


def plot_segment_distribution(df_rfm):
    """绘制客户分层分布"""
    segment_counts = df_rfm['CustomerSegment'].value_counts()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("🥇 Gold 客户", f"{segment_counts.get('Gold', 0):,}",
                 f"{segment_counts.get('Gold', 0)/len(df_rfm)*100:.1f}%")
    
    with col2:
        st.metric("🥈 Silver 客户", f"{segment_counts.get('Silver', 0):,}",
                 f"{segment_counts.get('Silver', 0)/len(df_rfm)*100:.1f}%")
    
    with col3:
        st.metric("🥉 Bronze 客户", f"{segment_counts.get('Bronze', 0):,}",
                 f"{segment_counts.get('Bronze', 0)/len(df_rfm)*100:.1f}%")
    
    # 饼图
    fig = px.pie(values=segment_counts.values, names=segment_counts.index,
                 title='客户分层分布',
                 color_discrete_map={
                     'Gold': '#FFD700',
                     'Silver': '#C0C0C0',
                     'Bronze': '#CD7F32'
                 })
    st.plotly_chart(fig, use_container_width=True)


def plot_rfm_scores(df_rfm):
    """绘制 RFM 评分分布"""
    st.subheader("📈 RFM 评分分布")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fig_r = px.histogram(df_rfm, x='R_Score', title='Recency 评分分布',
                           color_discrete_sequence=['#FF6B6B'])
        st.plotly_chart(fig_r, use_container_width=True)
    
    with col2:
        fig_f = px.histogram(df_rfm, x='F_Score', title='Frequency 评分分布',
                           color_discrete_sequence=['#4ECDC4'])
        st.plotly_chart(fig_f, use_container_width=True)
    
    with col3:
        fig_m = px.histogram(df_rfm, x='M_Score', title='Monetary 评分分布',
                           color_discrete_sequence=['#45B7D1'])
        st.plotly_chart(fig_m, use_container_width=True)


def plot_cluster_distribution(df_cluster):
    """绘制聚类分布"""
    cluster_counts = df_cluster['Cluster_Label'].value_counts()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📉 低价值客户", f"{cluster_counts.get('低价值客户', 0):,}",
                 f"{cluster_counts.get('低价值客户', 0)/len(df_cluster)*100:.1f}%")
    
    with col2:
        st.metric("📊 中等价值客户", f"{cluster_counts.get('中等价值客户', 0):,}",
                 f"{cluster_counts.get('中等价值客户', 0)/len(df_cluster)*100:.1f}%")
    
    with col3:
        st.metric("⭐ 高价值VIP客户", f"{cluster_counts.get('高价值VIP客户', 0):,}",
                 f"{cluster_counts.get('高价值VIP客户', 0)/len(df_cluster)*100:.1f}%")
    
    # 饼图
    fig = px.pie(values=cluster_counts.values, names=cluster_counts.index,
                 title='客户聚类分布',
                 color_discrete_map={
                     '高价值VIP客户': '#FF6B6B',
                     '中等价值客户': '#4ECDC4',
                     '低价值客户': '#95E1D3'
                 })
    st.plotly_chart(fig, use_container_width=True)


def plot_cluster_radar(df_cluster):
    """绘制聚类雷达图"""
    st.subheader("🎯 聚类特征雷达图")

    cluster_stats = df_cluster.groupby('Cluster_Label')[['Recency', 'Frequency', 'Monetary']].mean()

    # 标准化数据
    cluster_stats_norm = cluster_stats.copy()
    for col in cluster_stats_norm.columns:
        cluster_stats_norm[col] = (cluster_stats_norm[col] - cluster_stats_norm[col].min()) / \
                                  (cluster_stats_norm[col].max() - cluster_stats_norm[col].min())

    fig = go.Figure()

    colors = ['#FF6B6B', '#4ECDC4', '#95E1D3']
    for idx, (cluster, color) in enumerate(zip(cluster_stats_norm.index, colors)):
        # 将十六进制颜色转换为RGB
        hex_color = color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        fig.add_trace(go.Scatterpolar(
            r=cluster_stats_norm.loc[cluster].values,
            theta=['Recency', 'Frequency', 'Monetary'],
            fill='toself',
            name=cluster,
            line_color=color,
            fillcolor=f'rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, 0.3)'
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True,
        title='各聚类客户特征对比（标准化）',
        height=500
    )
    st.plotly_chart(fig, use_container_width=True)


def plot_cluster_boxplots(df_cluster):
    """绘制聚类箱线图"""
    st.subheader("📦 各聚类 RFM 对比")
    
    for metric in ['Recency', 'Frequency', 'Monetary']:
        fig = px.box(df_cluster, x='Cluster_Label', y=metric,
                    title=f'{metric} 分布',
                    color='Cluster_Label')
        fig.update_layout(xaxis_title="客户群体", yaxis_title=metric)
        st.plotly_chart(fig, use_container_width=True)


def plot_cohort_heatmap(df_cohort):
    """绘制 Cohort 留存率热力图"""
    st.subheader("🔥 客户留存率热力图")
    
    # 将数据转换为适合热图的格式
    retention_data = df_cohort.values * 100  # 转换为百分比
    
    fig = px.imshow(
        retention_data,
        labels=dict(x="距离首购月数", y="Cohort 月份", color="留存率 (%)"),
        x=df_cohort.columns,
        y=[str(c) for c in df_cohort.index],
        color_continuous_scale='RdYlGn',
        title='客户留存率热图',
        aspect='auto'
    )
    
    fig.update_layout(
        xaxis_title="距离首次购买的月数",
        yaxis_title="Cohort 月份",
        height=600
    )
    
    fig.update_traces(
        text=[[f"{v:.1f}%" for v in row] for row in retention_data],
        texttemplate="%{text}",
        textfont={"size": 8}
    )
    
    st.plotly_chart(fig, use_container_width=True)


def plot_cohort_trend(df_cohort):
    """绘制留存率趋势"""
    st.subheader("📈 留存率趋势分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 平均留存率趋势
        avg_retention = df_cohort.mean(axis=0) * 100
        fig = px.line(x=avg_retention.index, y=avg_retention.values,
                     title='平均留存率趋势',
                     labels={'x': '月数', 'y': '留存率 (%)'})
        fig.update_traces(line_color='#FF6B6B')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 选择几个特定的 Cohort 对比
        selected_cohorts = df_cohort.iloc[:6]  # 前6个 Cohort
        fig = go.Figure()
        
        colors = px.colors.qualitative.Set1
        for idx, (cohort_idx, cohort_data) in enumerate(selected_cohorts.iterrows()):
            fig.add_trace(go.Scatter(
                x=cohort_data.index,
                y=cohort_data.values * 100,
                mode='lines',
                name=str(cohort_idx),
                line=dict(color=colors[idx % len(colors)])
            ))
        
        fig.update_layout(
            title='不同 Cohort 留存率对比',
            xaxis_title='月数',
            yaxis_title='留存率 (%)',
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)


def plot_cohort_size(df_cohort):
    """绘制 Cohort 规模"""
    # 假设第一列是初始客户数
    cohort_size = df_cohort.iloc[:, 0].sort_values(ascending=False)
    
    fig = px.bar(x=cohort_size.index.astype(str), y=cohort_size.values,
                title='各 Cohort 初始客户数',
                labels={'x': 'Cohort 月份', 'y': '客户数'},
                color=cohort_size.values,
                color_continuous_scale='Blues')
    fig.update_layout(xaxis_title="Cohort 月份", yaxis_title="初始客户数")
    st.plotly_chart(fig, use_container_width=True)


def plot_prediction_results(df_pred):
    """绘制购买预测结果"""
    # 如果数据是空的，显示示例数据
    if df_pred.empty or len(df_pred) < 3:
        st.warning("预测数据为空，显示示例数据")
        df_pred = pd.DataFrame({
            'Model': ['XGBoost', 'Random Forest', 'Gradient Boosting'],
            'Accuracy': [0.95, 0.93, 0.91],
            'Precision': [0.94, 0.92, 0.90],
            'Recall': [0.93, 0.91, 0.89],
            'F1 Score': [0.93, 0.91, 0.89],
            'ROC AUC': [0.97, 0.95, 0.93]
        })
    
    # 模型性能对比
    st.subheader("🤖 模型性能对比")
    
    df_long = df_pred.melt(id_vars='Model', var_name='Metric', value_name='Value')
    
    fig = px.bar(df_long, x='Model', y='Value', color='Metric',
                barmode='group', title='模型性能对比',
                color_discrete_sequence=px.colors.qualitative.Set1)
    fig.update_layout(yaxis_title='得分', xaxis_title='模型', height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    # 最佳模型
    best_model = df_pred.loc[df_pred['Accuracy'].idxmax()]
    st.success(f"🏆 最佳模型: **{best_model['Model']}** (准确率: {best_model['Accuracy']:.4f})")
    
    # 详细性能表
    st.subheader("📊 详细性能指标")
    
    styled_df = df_pred.style.format({
        'Accuracy': '{:.4f}',
        'Precision': '{:.4f}',
        'Recall': '{:.4f}',
        'F1 Score': '{:.4f}',
        'ROC AUC': '{:.4f}'
    })
    
    st.dataframe(styled_df, use_container_width=True, height=200)
    
    # 模型指标雷达图
    st.subheader("🎯 模型能力雷达图")
    
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set1
    for idx, (_, model_data) in enumerate(df_pred.iterrows()):
        metrics = ['Accuracy', 'Precision', 'Recall', 'F1 Score', 'ROC AUC']
        values = model_data[metrics].values
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=metrics,
            fill='toself',
            name=model_data['Model'],
            line_color=colors[idx % len(colors)]
        ))
    
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=True,
        title='各模型综合能力对比',
        height=500
    )
    st.plotly_chart(fig, use_container_width=True)
