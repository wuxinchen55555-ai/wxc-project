"""
零售客户分析仪表板 - 首页
"""
import streamlit as st
import pandas as pd
from datetime import datetime
from components.data_loader import (
    load_clustering_data,
    load_rfm_data,
    load_cohort_data,
    get_last_update_time
)
from components.metrics import calculate_kpis
from components.airflow_integration import (
    display_dag_status_sidebar,
    display_trigger_button,
    display_dag_runs_table
)
from components.data_export import display_full_export

# 页面配置
st.set_page_config(
    page_title="零售客户分析",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.title("🛒 零售客户分析")
    st.divider()
    st.markdown("### 📌 导航")
    st.markdown("""
    - 🏠 首页
    - 📊 数据概览
    - 👥 客户分群
    - 💰 RFM分析
    - 📈 留存分析
    - 🎯 购买预测
    """)
    st.divider()

    # Airflow集成
    display_dag_status_sidebar()
    display_trigger_button()

    st.divider()

    # 数据刷新按钮
    if st.button("🔄 刷新数据"):
        from components.data_loader import refresh_data
        refresh_data()

    st.caption("© 2026 零售客户分析系统")

# 主标题
st.markdown('<h1 class="main-header">🛒 零售客户分析仪表板</h1>', unsafe_allow_html=True)

# 数据加载状态
with st.spinner("正在加载数据..."):
    df_rfm = load_rfm_data()
    df_cluster = load_clustering_data()

last_update = get_last_update_time()
if last_update:
    st.info(f"📅 数据最后更新: {last_update.strftime('%Y-%m-%d %H:%M:%S')} UTC")

# 计算 KPI
kpis = calculate_kpis(df_rfm, df_cluster)

# 关键指标
st.subheader("📊 核心指标概览")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="总客户数",
        value=f"{kpis['total_customers']:,}",
        delta=None
    )

with col2:
    delta_value = f"{kpis['active_customers']/kpis['total_customers']*100:.1f}% 占比" if kpis['total_customers'] > 0 else None
    st.metric(
        label="活跃客户",
        value=f"{kpis['active_customers']:,}",
        delta=delta_value
    )

with col3:
    st.metric(
        label="平均订单金额",
        value=f"£{kpis['avg_monetary']:,.2f}",
        delta=None
    )

with col4:
    st.metric(
        label="重复购买率",
        value=f"{kpis['repurchase_rate']:.1f}%",
        delta=None
    )

# 分析模块
st.divider()
st.subheader("🔍 分析模块")

col1, col2 = st.columns(2)

with col1:
    st.info("""
    **💰 RFM 分析**
    - 基于购买行为分析客户价值
    - 分层：Gold / Silver / Bronze
    - 识别高价值客户群体
    - 点击详情查看完整分析
    """)

with col2:
    st.success("""
    **👥 客户分群**
    - K-Means 聚类算法
    - 3个客户群体
    - 精准营销策略
    - 业务洞察和建议
    """)

col1, col2 = st.columns(2)

with col1:
    st.success("""
    **📈 Cohort 留存分析**
    - 按首购时间分组
    - 追踪客户留存率
    - 识别流失趋势
    - 优化客户生命周期
    """)

with col2:
    st.info("""
    **🎯 购买预测**
    - 机器学习模型
    - 预测购买概率
    - 精准营销支持
    - 提升转化率
    """)

# 快速操作
st.divider()
st.subheader("⚡ 快速操作")

st.markdown("""
| 操作 | 描述 |
|------|------|
| 📊 数据概览 | 查看整体数据统计和分布 |
| 💰 RFM分析 | 分析客户价值和购买行为 |
| 👥 客户分群 | 查看K-Means聚类结果 |
| 📈 留存分析 | Cohort留存率分析 |
| 🎯 购买预测 | 机器学习购买预测 |
""")

# 数据状态
st.divider()
st.subheader("✅ 数据状态")

col1, col2, col3 = st.columns(3)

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
    df_cohort = load_cohort_data()
    if df_cohort is not None and not df_cohort.empty:
        st.success(f"✅ Cohort 数据\n{len(df_cohort)} 个")
    else:
        st.error("❌ Cohort 数据\n未加载")

# DAG运行历史
display_dag_runs_table()

# 数据导出
display_full_export(df_rfm, df_cluster, df_cohort)

# 系统信息
st.divider()
with st.expander("🔧 系统信息"):
    st.write(f"""
    - **应用版本**: v1.0.0
    - **数据源**: AWS S3 (retail-customer-analytics)
    - **部署环境**: AWS ECS Fargate
    - **访问地址**: streamlit-nlb-61e2baea1275af76.elb.us-east-1.amazonaws.com:8501
    - **Airflow地址**: airflow-nlb-aa0efa67291ce3f3.elb.us-east-1.amazonaws.com:8080
    - **数据更新**: {last_update.strftime('%Y-%m-%d %H:%M:%S') if last_update else '未知'}
    """)
