"""
Cohort 留存分析页面
"""
import streamlit as st
import pandas as pd
from components.data_loader import load_cohort_data, refresh_data
from components.visualizations import (
    plot_cohort_heatmap,
    plot_cohort_trend,
    plot_cohort_size
)
from components.metrics import calculate_cohort_insights


st.set_page_config(
    page_title="留存分析",
    page_icon="📈",
    layout="wide"
)

# 标题
st.title("📈 Cohort 客户留存分析")

# 数据加载
with st.spinner("正在加载数据..."):
    df_cohort = load_cohort_data()

if df_cohort is None or df_cohort.empty:
    st.error("❌ 无法加载 Cohort 数据，请检查 S3 连接")
    st.info("💡 提示：点击下方按钮刷新数据")
    if st.button("🔄 刷新数据"):
        refresh_data()
    st.stop()

# 数据预处理
try:
    # 将第一列作为索引
    if df_cohort.shape[1] > 0:
        df_cohort = df_cohort.set_index(df_cohort.columns[0])
    
    # 确保索引是字符串
    df_cohort.index = df_cohort.index.astype(str)
    
    # 确保列是数值
    for col in df_cohort.columns:
        df_cohort[col] = pd.to_numeric(df_cohort[col], errors='coerce')
        
except Exception as e:
    st.error(f"数据处理错误: {str(e)}")
    st.stop()

# 数据概览
st.divider()
insights = calculate_cohort_insights(df_cohort)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📊 Cohort 数量", insights.get('total_cohorts', 0))

with col2:
    avg_size = insights.get('avg_cohort_size', 0)
    st.metric("👥 平均 Cohort 规模", f"{avg_size:,.0f}")

with col3:
    avg_retention = insights.get('avg_retention', 0) * 100
    st.metric("📈 平均留存率", f"{avg_retention:.1f}%")

with col4:
    retention_1m = insights.get('retention_1m', 0) * 100
    st.metric("⭐ 1个月留存", f"{retention_1m:.1f}%")

# 留存率热力图
st.divider()
plot_cohort_heatmap(df_cohort)

# 留存率趋势
st.divider()
plot_cohort_trend(df_cohort)

# Cohort 规模
st.divider()
st.subheader("📊 Cohort 规模分析")
plot_cohort_size(df_cohort)

# 详细留存率数据
st.divider()
st.subheader("📋 详细留存率数据")

# 允许选择显示的 Cohort
num_cohorts_to_show = st.slider(
    "显示 Cohort 数量",
    min_value=5,
    max_value=len(df_cohort),
    value=min(12, len(df_cohort)),
    step=1
)

# 显示最近的几个 Cohort
display_df = df_cohort.tail(num_cohorts_to_show).copy()

# 格式化为百分比
display_df = display_df * 100
display_df = display_df.round(2)

st.dataframe(
    display_df.style.format("{:.2f}%").background_gradient(
        cmap='RdYlGn',
        axis=1,
        vmin=0,
        vmax=100
    ),
    use_container_width=True,
    height=300
)

# 下载
csv = display_df.to_csv()
st.download_button(
    label="下载留存率数据 (CSV)",
    data=csv,
    file_name="cohort_retention_data.csv",
    mime="text/csv"
)

# 留存率洞察
st.divider()
st.subheader("💡 留存率洞察")

col1, col2, col3 = st.columns(3)

with col1:
    retention_1m = insights.get('retention_1m', 0) * 100
    if retention_1m > 30:
        st.success(f"1个月留存率: {retention_1m:.1f}% ✓")
    elif retention_1m > 20:
        st.warning(f"1个月留存率: {retention_1m:.1f}% ⚠")
    else:
        st.error(f"1个月留存率: {retention_1m:.1f}% ✗")

with col2:
    retention_3m = insights.get('retention_3m', 0) * 100
    if retention_3m > 20:
        st.success(f"3个月留存率: {retention_3m:.1f}% ✓")
    elif retention_3m > 10:
        st.warning(f"3个月留存率: {retention_3m:.1f}% ⚠")
    else:
        st.error(f"3个月留存率: {retention_3m:.1f}% ✗")

with col3:
    retention_6m = insights.get('retention_6m', 0) * 100
    if retention_6m > 15:
        st.success(f"6个月留存率: {retention_6m:.1f}% ✓")
    elif retention_6m > 8:
        st.warning(f"6个月留存率: {retention_6m:.1f}% ⚠")
    else:
        st.error(f"6个月留存率: {retention_6m:.1f}% ✗")

# Cohort 对比
st.divider()
st.subheader("🔍 Cohort 对比分析")

# 选择两个 Cohort 进行对比
cohort_options = df_cohort.index.tolist()
col1, col2 = st.columns(2)

with col1:
    cohort_a = st.selectbox("选择 Cohort A", cohort_options, index=len(cohort_options)-1)

with col2:
    cohort_b = st.selectbox("选择 Cohort B", cohort_options, index=max(0, len(cohort_options)-2))

if cohort_a and cohort_b:
    data_a = df_cohort.loc[cohort_a] * 100
    data_b = df_cohort.loc[cohort_b] * 100
    
    import plotly.graph_objects as go
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=data_a.index,
        y=data_a.values,
        mode='lines+markers',
        name=f'Cohort {cohort_a}',
        line=dict(color='#FF6B6B', width=3)
    ))
    fig.add_trace(go.Scatter(
        x=data_b.index,
        y=data_b.values,
        mode='lines+markers',
        name=f'Cohort {cohort_b}',
        line=dict(color='#4ECDC4', width=3)
    ))
    
    fig.update_layout(
        title=f'Cohort {cohort_a} vs {cohort_b} 留存率对比',
        xaxis_title='月数',
        yaxis_title='留存率 (%)',
        yaxis_range=[0, 100],
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # 计算差异
    diff = data_a - data_b
    avg_diff = diff.mean()
    
    if avg_diff > 0:
        st.success(f"Cohort {cohort_a} 的平均留存率比 Cohort {cohort_b} 高 {avg_diff:.2f} 个百分点")
    elif avg_diff < 0:
        st.error(f"Cohort {cohort_a} 的平均留存率比 Cohort {cohort_b} 低 {abs(avg_diff):.2f} 个百分点")
    else:
        st.info(f"Cohort {cohort_a} 和 Cohort {cohort_b} 的平均留存率相近")

# 业务建议
st.divider()
st.subheader("💼 业务建议")

avg_retention = insights.get('avg_retention', 0) * 100

if avg_retention > 30:
    st.success("""
    ✨ **优秀表现**
    
    您的客户留存率表现优秀！建议：
    - 维持当前客户服务水准
    - 分析高留存率 Cohort 的共同特征
    - 将成功经验推广到其他 Cohort
    """)
elif avg_retention > 20:
    st.warning("""
    ⚠️ **需要改进**
    
    您的客户留存率中等，建议：
    - 分析低留存率 Cohort 的流失原因
    - 加强客户关怀和互动
    - 推出客户忠诚度计划
    - 优化产品和用户体验
    """)
else:
    st.error("""
    🚨 **急需改善**
    
    您的客户留存率较低，建议：
    - 立即进行客户流失分析
    - 加强客户成功团队建设
    - 实施客户保留策略
    - 考虑推出订阅或会员计划
    """)
