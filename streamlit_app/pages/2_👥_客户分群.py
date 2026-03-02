"""
客户分群页面
"""
import streamlit as st
import pandas as pd
from components.data_loader import load_clustering_data, refresh_data
from components.visualizations import (
    plot_cluster_distribution,
    plot_cluster_radar,
    plot_cluster_boxplots
)
from components.metrics import calculate_cluster_insights


st.set_page_config(
    page_title="客户分群",
    page_icon="👥",
    layout="wide"
)

# 标题
st.title("👥 K-Means 客户分群分析")

# 数据加载
with st.spinner("正在加载数据..."):
    df_cluster = load_clustering_data()

if df_cluster is None or df_cluster.empty:
    st.error("❌ 无法加载聚类数据，请检查 S3 连接")
    st.info("💡 提示：点击下方按钮刷新数据")
    if st.button("🔄 刷新数据"):
        refresh_data()
    st.stop()

# 数据概览
st.divider()
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("📊 聚类数量", df_cluster['Cluster'].nunique())

with col2:
    st.metric("👥 总客户数", f"{len(df_cluster):,}")

with col3:
    avg_silhouette = 0.45  # 示例值，实际应该从模型获取
    st.metric("🎯 轮廓系数", f"{avg_silhouette:.3f}")

# 聚类分布
st.divider()
st.subheader("🎨 客户分群分布")

plot_cluster_distribution(df_cluster)

# 聚类特征对比
st.divider()
plot_cluster_radar(df_cluster)

# 箱线图对比
st.divider()
plot_cluster_boxplots(df_cluster)

# 聚类详细洞察
st.divider()
st.subheader("💡 业务洞察与营销策略")

insights = calculate_cluster_insights(df_cluster)

for cluster_id in sorted(insights.keys()):
    data = insights[cluster_id]
    
    with st.expander(f"🔹 聚类 {cluster_id}: {data['label']}", expanded=(cluster_id == 0)):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("客户数", f"{data['count']:,}",
                     f"{data['percentage']:.1f}%")
        
        with col2:
            st.metric("平均 Recency", f"{data['avg_recency']:.1f} 天")
        
        with col3:
            st.metric("平均 Frequency", f"{data['avg_frequency']:.1f} 次")
        
        with col4:
            st.metric("平均 Monetary", f"£{data['avg_monetary']:,.2f}")
        
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **💡 业务洞察**
            {data['business_insight']}
            """)
        
        with col2:
            st.success(f"""
            **🎯 营销策略**
            {data['marketing_strategy']}
            """)

# 客户列表
st.divider()
st.subheader("📋 客户列表")

selected_cluster = st.selectbox(
    "选择聚类查看客户",
    options=df_cluster['Cluster'].unique(),
    format_func=lambda x: f"聚类 {x}"
)

if selected_cluster is not None:
    cluster_customers = df_cluster[df_cluster['Cluster'] == selected_cluster]
    
    # 显示摘要
    st.info(f"该聚类共有 {len(cluster_customers):,} 位客户")
    
    # 搜索功能
    search_term = st.text_input("🔍 搜索客户ID（可选）", placeholder="输入客户ID进行筛选")
    
    if search_term:
        try:
            search_id = int(search_term)
            cluster_customers = cluster_customers[cluster_customers['CustomerID'] == search_id]
        except ValueError:
            pass
    
    # 显示数据
    display_columns = ['CustomerID', 'Cluster_Label', 'Recency', 'Frequency', 'Monetary',
                      'R_Score', 'F_Score', 'M_Score', 'CustomerSegment']
    
    st.dataframe(
        cluster_customers[display_columns].head(100).style.format({
            'Monetary': '£{:,.2f}',
            'Recency': '{:.0f}',
            'Frequency': '{:.0f}'
        }),
        use_container_width=True,
        height=400
    )
    
    # 导出
    csv = cluster_customers[display_columns].to_csv(index=False)
    st.download_button(
        label=f"下载聚类 {selected_cluster} 客户数据 (CSV)",
        data=csv,
        file_name=f"cluster_{selected_cluster}_customers.csv",
        mime="text/csv"
    )

# 聚类对比表
st.divider()
st.subheader("📊 聚类特征对比表")

comparison_data = []
for cluster_id in sorted(insights.keys()):
    data = insights[cluster_id]
    comparison_data.append({
        '聚类': data['label'],
        '客户数': data['count'],
        '占比': f"{data['percentage']:.1f}%",
        'Recency': f"{data['avg_recency']:.1f}",
        'Frequency': f"{data['avg_frequency']:.1f}",
        'Monetary': f"£{data['avg_monetary']:,.2f}",
        'RFM得分': f"{data['avg_rfm_score']:.1f}"
    })

st.dataframe(
    pd.DataFrame(comparison_data),
    use_container_width=True
)

# 客户 ID 搜索
st.divider()
st.subheader("🔍 单个客户查询")

customer_search = st.text_input("输入客户ID查询其所属聚类", placeholder="例如：12346")

if customer_search:
    try:
        customer_id = int(customer_search)
        customer_data = df_cluster[df_cluster['CustomerID'] == customer_id]
        
        if len(customer_data) > 0:
            customer = customer_data.iloc[0]
            
            st.success(f"✅ 客户 {customer_id} 属于 **{customer['Cluster_Label']}** (聚类 {customer['Cluster']})")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("RFM 得分", f"{customer['RFM_Score']}")
            
            with col2:
                st.metric("客户分层", customer['CustomerSegment'])
            
            with col3:
                st.metric("Recency", f"{customer['Recency']} 天")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Frequency", f"{customer['Frequency']} 次")
            
            with col2:
                st.metric("Monetary", f"£{customer['Monetary']:,.2f}")
            
            st.info(f"""
            **业务洞察**: {customer['Business_Insight']}
            
            **营销策略**: {customer['Marketing_Strategy']}
            """)
        else:
            st.warning(f"⚠️ 未找到客户 {customer_id}")
    except ValueError:
        st.error("❌ 请输入有效的客户ID")
