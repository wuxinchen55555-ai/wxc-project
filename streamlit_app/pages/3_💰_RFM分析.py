"""
RFM 分析页面
"""
import streamlit as st
from components.data_loader import load_rfm_data, refresh_data
from components.visualizations import (
    plot_rfm_distribution,
    plot_rfm_relationships,
    plot_segment_distribution,
    plot_rfm_scores
)
from components.metrics import calculate_segment_insights


st.set_page_config(
    page_title="RFM 分析",
    page_icon="💰",
    layout="wide"
)

# 标题
st.title("💰 RFM 客户价值分析")

# 数据加载
with st.spinner("正在加载数据..."):
    df_rfm = load_rfm_data()

if df_rfm is None or df_rfm.empty:
    st.error("❌ 无法加载 RFM 数据，请检查 S3 连接")
    st.info("💡 提示：点击下方按钮刷新数据")
    if st.button("🔄 刷新数据"):
        refresh_data()
    st.stop()

# 数据概览
st.divider()
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("👥 总客户数", f"{len(df_rfm):,}")

with col2:
    avg_monetary = df_rfm['Monetary'].mean()
    st.metric("💵 平均消费金额", f"£{avg_monetary:,.2f}")

with col3:
    active_customers = len(df_rfm[df_rfm['Recency'] < 90])
    st.metric("⚡ 活跃客户数", f"{active_customers:,}")

# 客户分层
st.divider()
st.subheader("🎯 客户分层")

plot_segment_distribution(df_rfm)

# 分层洞察
st.divider()
st.subheader("📊 分层详细分析")

insights = calculate_segment_insights(df_rfm)

for segment in ['Gold', 'Silver', 'Bronze']:
    if segment in insights:
        data = insights[segment]
        
        with st.expander(f"🏆 {segment} 客户群体分析"):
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
            
            st.write(f"**平均 RFM 得分**: {data['avg_rfm_score']:.1f}")
            st.write(f"**总消费金额**: £{data['total_monetary']:,.2f}")

# RFM 分布
st.divider()
plot_rfm_distribution(df_rfm)

# RFM 评分
st.divider()
plot_rfm_scores(df_rfm)

# RFM 关系
st.divider()
plot_rfm_relationships(df_rfm)

# 客户搜索
st.divider()
st.subheader("🔍 客户查询")

search_term = st.text_input("输入客户ID查询", placeholder="例如：12346")

if search_term:
    try:
        customer_id = int(search_term)
        customer_data = df_rfm[df_rfm['CustomerID'] == customer_id]
        
        if len(customer_data) > 0:
            customer = customer_data.iloc[0]
            
            st.success(f"✅ 找到客户 {customer_id}")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("分层", customer['CustomerSegment'])
            
            with col2:
                st.metric("Recency", f"{customer['Recency']} 天")
            
            with col3:
                st.metric("Frequency", f"{customer['Frequency']} 次")
            
            with col4:
                st.metric("Monetary", f"£{customer['Monetary']:,.2f}")
            
            st.metric("RFM 得分", f"{customer['R_Score']} + {customer['F_Score']} + {customer['M_Score']} = {customer['RFM_Score']}")
        else:
            st.warning(f"⚠️ 未找到客户 {customer_id}")
    except ValueError:
        st.error("❌ 请输入有效的客户ID")

# 数据导出
st.divider()
st.subheader("📥 数据导出")

col1, col2 = st.columns(2)

with col1:
    csv = df_rfm.to_csv(index=False)
    st.download_button(
        label="下载完整 RFM 数据 (CSV)",
        data=csv,
        file_name="rfm_features.csv",
        mime="text/csv"
    )

with col2:
    # 导出特定分层
    selected_segment = st.selectbox("选择分层导出", ['All', 'Gold', 'Silver', 'Bronze'])
    
    if selected_segment != 'All':
        df_segment = df_rfm[df_rfm['CustomerSegment'] == selected_segment]
        csv = df_segment.to_csv(index=False)
        st.download_button(
            label=f"下载 {selected_segment} 客户数据 (CSV)",
            data=csv,
            file_name=f"{selected_segment.lower()}_customers.csv",
            mime="text/csv"
        )
