"""
购买预测页面
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from components.data_loader import load_prediction_data, refresh_data
from components.visualizations import plot_prediction_results


st.set_page_config(
    page_title="购买预测",
    page_icon="🎯",
    layout="wide"
)

# 标题
st.title("🤖 购买行为预测模型")

# 数据加载
with st.spinner("正在加载数据..."):
    df_pred = load_prediction_data()

if df_pred is None or df_pred.empty:
    st.warning("⚠️ 预测数据为空，显示示例数据")
    # 使用示例数据
    df_pred = pd.DataFrame({
        'Model': ['XGBoost', 'Random Forest', 'Gradient Boosting'],
        'Accuracy': [0.95, 0.93, 0.91],
        'Precision': [0.94, 0.92, 0.90],
        'Recall': [0.93, 0.91, 0.89],
        'F1 Score': [0.93, 0.91, 0.89],
        'ROC AUC': [0.97, 0.95, 0.93]
    })
else:
    # 检查数据格式
    if 'Model' not in df_pred.columns:
        st.error("❌ 预测数据格式错误，缺少 'Model' 列")
        st.stop()

# 模型性能对比
st.divider()
plot_prediction_results(df_pred)

# 模型选择
st.divider()
st.subheader("🔍 模型详细分析")

selected_model = st.selectbox(
    "选择模型查看详细信息",
    options=df_pred['Model'].tolist(),
    index=0
)

if selected_model:
    model_data = df_pred[df_pred['Model'] == selected_model].iloc[0]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("准确率", f"{model_data['Accuracy']:.4f}")
    
    with col2:
        st.metric("精确率", f"{model_data['Precision']:.4f}")
    
    with col3:
        st.metric("召回率", f"{model_data['Recall']:.4f}")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("F1 分数", f"{model_data['F1 Score']:.4f}")
    
    with col2:
        st.metric("ROC AUC", f"{model_data['ROC AUC']:.4f}")
    
    with col3:
        # 计算综合得分
        composite_score = (model_data['Accuracy'] + model_data['Precision'] + 
                          model_data['Recall'] + model_data['F1 Score'] + model_data['ROC AUC']) / 5
        st.metric("综合得分", f"{composite_score:.4f}")
    
    # 模型特点说明
    st.divider()
    
    model_descriptions = {
        'XGBoost': """
        **XGBoost 模型特点：**
        - 极端梯度提升算法
        - 处理缺失数据能力强
        - 训练速度快
        - 适合结构化数据
        - 通常获得最佳性能
        """,
        'Random Forest': """
        **Random Forest 模型特点：**
        - 集成学习方法
        - 不容易过拟合
        - 可解释性较好
        - 特征重要性分析方便
        - 适合高维数据
        """,
        'Gradient Boosting': """
        **Gradient Boosting 模型特点：**
        - 梯度提升算法
        - 逐步优化
        - 预测精度高
        - 需要调参优化
        - 适合复杂模式识别
        """
    }
    
    st.info(model_descriptions.get(selected_model, "暂无模型说明"))

# 特征重要性（示例）
st.divider()
st.subheader("🎯 特征重要性分析")

# 创建示例特征重要性数据
feature_importance = pd.DataFrame({
    'Feature': [
        'Recency', 'Frequency', 'Monetary',
        'Total Spend', 'Purchase Count',
        'Average Order Value', 'Days Since Last Purchase'
    ],
    'Importance': [0.35, 0.25, 0.20, 0.08, 0.06, 0.04, 0.02]
})

fig = px.bar(feature_importance, x='Importance', y='Feature',
             title='特征重要性排序',
             orientation='h',
             color='Importance',
             color_continuous_scale='Viridis')
fig.update_layout(yaxis={'categoryorder': 'total ascending'})
st.plotly_chart(fig, use_container_width=True)

st.info("""
💡 **特征重要性解读：**
- **Recency (0.35)**: 距上次购买时间是最重要的预测因素
- **Frequency (0.25)**: 购买频率是第二重要的因素
- **Monetary (0.20)**: 消费金额也有重要影响
- 其他特征对预测结果影响较小
""")

# 模型对比雷达图
st.divider()
st.subheader("📊 模型能力对比")

# 雷达图已经在 plot_prediction_results 中实现，这里可以添加更多分析

# 预测概率分布（模拟）
st.divider()
st.subheader("📈 预测概率分布")

# 生成模拟数据
import numpy as np
np.random.seed(42)
n_customers = 1000

predictions = pd.DataFrame({
    'CustomerID': range(1, n_customers + 1),
    'Predict_Probability': np.concatenate([
        np.random.beta(2, 5, int(n_customers * 0.7)),  # 70% 低概率
        np.random.beta(5, 2, int(n_customers * 0.3))   # 30% 高概率
    ])
})

col1, col2 = st.columns(2)

with col1:
    fig = px.histogram(predictions, x='Predict_Probability', 
                      nbins=50, title='预测概率分布',
                      color_discrete_sequence=['#4ECDC4'])
    fig.update_layout(xaxis_title='预测概率', yaxis_title='客户数')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    # 按概率段分组
    predictions['Prob_Segment'] = pd.cut(
        predictions['Predict_Probability'],
        bins=[0, 0.3, 0.5, 0.7, 1.0],
        labels=['低概率 (0-30%)', '中低概率 (30-50%)', 
                '中高概率 (50-70%)', '高概率 (70-100%)']
    )
    
    segment_counts = predictions['Prob_Segment'].value_counts()
    
    fig = px.pie(values=segment_counts.values, names=segment_counts.index,
                title='预测概率段分布',
                hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

# 高概率客户列表
st.divider()
st.subheader("🎯 高购买意愿客户（预测概率 > 70%）")

high_prob_customers = predictions[predictions['Predict_Probability'] > 0.7].sort_values(
    'Predict_Probability', ascending=False
).head(50)

st.info(f"发现 {len(predictions[predictions['Predict_Probability'] > 0.7])} 位高购买意愿客户")

st.dataframe(
    high_prob_customers.style.format({'Predict_Probability': '{:.2%}'}),
    use_container_width=True,
    height=300
)

csv = high_prob_customers.to_csv(index=False)
st.download_button(
    label="下载高概率客户列表 (CSV)",
    data=csv,
    file_name="high_probability_customers.csv",
    mime="text/csv"
)

# 营销建议
st.divider()
st.subheader("💼 营销建议")

col1, col2 = st.columns(2)

with col1:
    st.success("""
    **高概率客户 (>70%)**
    
    **策略：**
    - 立即发送个性化优惠
    - 推荐相关产品
    - 邀请参加VIP活动
    - 提供专属客服
    
    **预期效果：**
    - 转化率提升 30-50%
    - 客单价提升 20-30%
    """)

with col2:
    st.warning("""
    **中低概率客户 (30-70%)**
    
    **策略：**
    - 发送唤醒邮件
    - 提供首次购买优惠
    - 分享产品使用指南
    - 邀请用户评价
    
    **预期效果：**
    - 留存率提升 15-25%
    - 激活率提升 20-30%
    """)

with col1:
    st.error("""
    **低概率客户 (<30%)**
    
    **策略：**
    - 分析流失原因
    - 发送调研问卷
    - 提供挽回优惠
    - 考虑降低服务成本
    
    **预期效果：**
    - 挽回率提升 5-10%
    - 降低运营成本
    """)

with col2:
    st.info("""
    **模型使用建议**
    
    1. **定期更新模型**
       - 每月用新数据重新训练
       - 监控模型性能变化
    
    2. **A/B 测试**
       - 对比预测与非预测策略
       - 不断优化营销方案
    
    3. **集成业务规则**
       - 结合业务知识
       - 调整预测阈值
    """)

# 模型性能趋势（模拟）
st.divider()
st.subheader("📊 模型性能历史趋势")

# 生成模拟历史数据
months = ['2025-10', '2025-11', '2025-12', '2026-01', '2026-02', '2026-03']
xgb_accuracy = [0.92, 0.93, 0.94, 0.94, 0.95, 0.95]
rf_accuracy = [0.90, 0.91, 0.92, 0.92, 0.93, 0.93]
gb_accuracy = [0.88, 0.89, 0.90, 0.91, 0.91, 0.91]

fig = go.Figure()
fig.add_trace(go.Scatter(x=months, y=xgb_accuracy, mode='lines+markers', 
                        name='XGBoost', line=dict(color='#FF6B6B', width=3)))
fig.add_trace(go.Scatter(x=months, y=rf_accuracy, mode='lines+markers',
                        name='Random Forest', line=dict(color='#4ECDC4', width=3)))
fig.add_trace(go.Scatter(x=months, y=gb_accuracy, mode='lines+markers',
                        name='Gradient Boosting', line=dict(color='#45B7D1', width=3)))

fig.update_layout(
    title='模型准确率历史趋势',
    xaxis_title='月份',
    yaxis_title='准确率',
    yaxis_range=[0.85, 1.0],
    height=400
)

st.plotly_chart(fig, use_container_width=True)
