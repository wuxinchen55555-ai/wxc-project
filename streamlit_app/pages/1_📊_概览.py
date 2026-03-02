"""
数据概览页面
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from components.data_loader import load_rfm_data, load_clustering_data, load_cohort_data, refresh_data
from components.metrics import calculate_kpis


st.set_page_config(
    page_title="数据概览",
    page_icon="📊",
    layout="wide"
)

# 标题
st.title("📊 数据概览与分析总览")

# 数据加载
with st.spinner("正在加载数据..."):
    df_rfm = load_rfm_data()
    df_cluster = load_clustering_data()
    df_cohort = load_cohort_data()

if df_rfm is None:
    st.error("❌ 无法加载数据，请检查 S3 连接")
    if st.button("🔄 刷新数据"):
        refresh_data()
    st.stop()

# 计算 KPI
kpis = calculate_kpis(df_rfm, df_cluster)

# 核心指标
st.divider()
st.subheader("🎯 核心业务指标")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        label="👥 总客户数",
        value=f"{kpis['total_customers']:,}",
        delta=None
    )

with col2:
    st.metric(
        label="⚡ 活跃客户",
        value=f"{kpis['active_customers']:,}",
        delta=f"{kpis['active_customers']/kpis['total_customers']*100:.1f}% 占比"
    )

with col3:
    st.metric(
        label="💵 平均消费金额",
        value=f"£{kpis['avg_monetary']:,.2f}",
        delta=None
    )

with col4:
    st.metric(
        label="🔄 重复购买率",
        value=f"{kpis['repurchase_rate']:.1f}%",
        delta=None
    )

with col5:
    st.metric(
        label="💰 总收入",
        value=f"£{kpis['total_revenue']:,.0f}",
        delta=None
    )

# 数据质量检查
st.divider()
st.subheader("✅ 数据质量检查")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if df_rfm is not None and not df_rfm.empty:
        st.success(f"✅ RFM 数据\n{len(df_rfm):,} 行")
    else:
        st.error("❌ RFM 数据\n未加载")

with col2:
    if df_cluster is not None and not df_cluster.empty:
        st.success(f"✅ 聚类数据\n{len(df_cluster):,} 行")
    else:
        st.error("❌ 聚类数据\n未加载")

with col3:
    if df_cohort is not None and not df_cohort.empty:
        st.success(f"✅ Cohort 数据\n{len(df_cohort)} 个 Cohort")
    else:
        st.error("❌ Cohort 数据\n未加载")

with col4:
    st.info(f"📅 最后更新\n{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}")

# RFM 概览
st.divider()
st.subheader("💰 RFM 客户价值概览")

if df_rfm is not None:
    col1, col2 = st.columns(2)
    
    with col1:
        # 客户分层分布
        segment_counts = df_rfm['CustomerSegment'].value_counts()
        
        fig = px.pie(
            values=segment_counts.values,
            names=segment_counts.index,
            title='客户分层分布',
            color_discrete_map={
                'Gold': '#FFD700',
                'Silver': '#C0C0C0',
                'Bronze': '#CD7F32'
            },
            hole=0.4
        )
        fig.update_traces(
            textinfo='percent+label',
            textfont_size=14
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 分层统计
        segment_stats = []
        for segment in ['Gold', 'Silver', 'Bronze']:
            if segment in segment_counts.index:
                seg_data = df_rfm[df_rfm['CustomerSegment'] == segment]
                segment_stats.append({
                    '分层': segment,
                    '客户数': len(seg_data),
                    '占比': f"{len(seg_data)/len(df_rfm)*100:.1f}%",
                    '平均 Recency': f"{seg_data['Recency'].mean():.0f} 天",
                    '平均 Frequency': f"{seg_data['Frequency'].mean():.1f} 次",
                    '平均 Monetary': f"£{seg_data['Monetary'].mean():,.2f}"
                })
        
        st.dataframe(
            pd.DataFrame(segment_stats),
            use_container_width=True,
            height=150
        )

# 聚类概览
st.divider()
st.subheader("👥 客户分群概览")

if df_cluster is not None:
    col1, col2 = st.columns(2)
    
    with col1:
        # 聚类分布
        cluster_counts = df_cluster['Cluster_Label'].value_counts()
        
        fig = px.pie(
            values=cluster_counts.values,
            names=cluster_counts.index,
            title='客户聚类分布',
            color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#95E1D3'],
            hole=0.4
        )
        fig.update_traces(
            textinfo='percent+label',
            textfont_size=14
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 聚类统计
        cluster_stats = []
        for cluster_id in sorted(df_cluster['Cluster'].unique()):
            cluster_data = df_cluster[df_cluster['Cluster'] == cluster_id]
            if len(cluster_data) > 0:
                cluster_stats.append({
                    '聚类': cluster_data['Cluster_Label'].iloc[0],
                    '客户数': len(cluster_data),
                    '占比': f"{len(cluster_data)/len(df_cluster)*100:.1f}%",
                    '平均 Recency': f"{cluster_data['Recency'].mean():.0f} 天",
                    '平均 Frequency': f"{cluster_data['Frequency'].mean():.1f} 次",
                    '平均 Monetary': f"£{cluster_data['Monetary'].mean():,.2f}"
                })
        
        st.dataframe(
            pd.DataFrame(cluster_stats),
            use_container_width=True,
            height=150
        )

# Cohort 概览
st.divider()
st.subheader("📈 客户留存概览")

if df_cohort is not None:
    col1, col2 = st.columns(2)
    
    with col1:
        # 留存率趋势
        try:
            # 处理数据格式
            if df_cohort.shape[1] > 0:
                temp_df = df_cohort.copy()
                if not isinstance(temp_df.index, pd.DatetimeIndex):
                    temp_df = temp_df.set_index(temp_df.columns[0])
                
                # 确保数值类型
                for col in temp_df.columns:
                    temp_df[col] = pd.to_numeric(temp_df[col], errors='coerce')
                
                # 计算平均留存率
                avg_retention = temp_df.mean() * 100
                
                fig = px.line(
                    x=avg_retention.index,
                    y=avg_retention.values,
                    title='平均留存率趋势',
                    labels={'x': '月数', 'y': '留存率 (%)'},
                    markers=True
                )
                fig.update_traces(line=dict(color='#FF6B6B', width=3))
                fig.update_layout(yaxis_range=[0, 100], height=350)
                st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"处理 Cohort 数据时出错: {str(e)}")
    
    with col2:
        # 留存率关键指标
        try:
            if df_cohort is not None and len(df_cohort) > 0:
                temp_df = df_cohort.copy()
                if not isinstance(temp_df.index, pd.DatetimeIndex):
                    temp_df = temp_df.set_index(temp_df.columns[0])
                
                for col in temp_df.columns:
                    temp_df[col] = pd.to_numeric(temp_df[col], errors='coerce')
                
                retention_1m = temp_df.iloc[:, 1].mean() * 100 if temp_df.shape[1] > 1 else 0
                retention_3m = temp_df.iloc[:, 3].mean() * 100 if temp_df.shape[1] > 3 else 0
                retention_6m = temp_df.iloc[:, 6].mean() * 100 if temp_df.shape[1] > 6 else 0
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if retention_1m > 30:
                        st.success(f"📈 1个月留存\n{retention_1m:.1f}%")
                    else:
                        st.warning(f"📊 1个月留存\n{retention_1m:.1f}%")
                
                with col2:
                    if retention_3m > 20:
                        st.success(f"📈 3个月留存\n{retention_3m:.1f}%")
                    else:
                        st.warning(f"📊 3个月留存\n{retention_3m:.1f}%")
                
                with col3:
                    if retention_6m > 15:
                        st.success(f"📈 6个月留存\n{retention_6m:.1f}%")
                    else:
                        st.warning(f"📊 6个月留存\n{retention_6m:.1f}%")
                
                st.info(f"""
                **Cohort 分析洞察：**
                - 总计 {len(temp_df)} 个 Cohort
                - 平均 Cohort 规模: {temp_df.iloc[:, 0].mean():.0f} 客户
                - 整体平均留存率: {temp_df.mean().mean() * 100:.1f}%
                """)
        except Exception as e:
            st.error(f"计算留存指标时出错: {str(e)}")

# 快速导航
st.divider()
st.subheader("🚀 快速导航")

st.markdown("""
| 📊 RFM 分析 | 👥 客户分群 | 📈 留存分析 | 🎯 购买预测 |
|------------|------------|------------|------------|
| 查看客户价值分层 | 查看K-Means聚类结果 | 查看Cohort留存率 | 查看购买预测模型 |
""")

# 业务洞察总结
st.divider()
st.subheader("💡 业务洞察总结")

col1, col2 = st.columns(2)

with col1:
    st.success("""
    **优势分析：**
    
    ✅ 客户基础稳定：总客户数 {total:,}
    ✅ 活跃客户占比：{active_pct:.1f}%
    ✅ 重复购买率：{repurchase:.1f}%
    ✅ 客户分层合理：Gold {gold_pct:.1f}% / Silver {silver_pct:.1f}% / Bronze {bronze_pct:.1f}%
    """.format(
        total=kpis['total_customers'],
        active_pct=kpis['active_customers']/kpis['total_customers']*100,
        repurchase=kpis['repurchase_rate'],
        gold_pct=len(df_rfm[df_rfm['CustomerSegment']=='Gold'])/len(df_rfm)*100 if df_rfm is not None else 0,
        silver_pct=len(df_rfm[df_rfm['CustomerSegment']=='Silver'])/len(df_rfm)*100 if df_rfm is not None else 0,
        bronze_pct=len(df_rfm[df_rfm['CustomerSegment']=='Bronze'])/len(df_rfm)*100 if df_rfm is not None else 0
    ))

with col2:
    st.info("""
    **改进建议：**
    
    💡 提升活跃客户数：针对非活跃客户制定激活策略
    💡 优化高价值客户体验：加强 Gold 客户的服务
    💡 提高 Bronze 客户价值：通过促销提升其购买频率
    💡 分析流失原因：改进 Cohort 留存率
    """)

# 系统信息
st.divider()
with st.expander("🔧 系统信息"):
    st.write(f"""
    - **应用版本**: v1.0.0
    - **数据源**: AWS S3 (retail-customer-analytics)
    - **部署环境**: AWS ECS Fargate
    - **Python 版本**: 3.11
    - **Streamlit 版本**: 1.54.0
    - **数据更新时间**: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')} UTC
    """)
