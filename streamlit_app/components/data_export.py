"""
数据导出模块
提供CSV/Excel数据导出功能
"""
import pandas as pd
import streamlit as st
from io import BytesIO
from datetime import datetime


@st.cache_data
def convert_df_to_csv(df):
    """将DataFrame转换为CSV"""
    return df.to_csv(index=False).encode('utf-8')


@st.cache_data
def convert_df_to_excel(df):
    """将DataFrame转换为Excel"""
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Data')
    processed_data = output.getvalue()
    return processed_data


def export_dataframe(df, filename_prefix='export', format='csv'):
    """
    导出DataFrame

    Args:
        df (pd.DataFrame): 要导出的数据
        filename_prefix (str): 文件名前缀
        format (str): 导出格式 ('csv' 或 'excel')

    Returns:
        None (直接触发下载)
    """
    if df is None or df.empty:
        st.warning("⚠️ 没有可导出的数据")
        return

    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{filename_prefix}_{timestamp}"

    if format == 'csv':
        csv_data = convert_df_to_csv(df)
        st.download_button(
            label="📥 下载 CSV",
            data=csv_data,
            file_name=f"{filename}.csv",
            mime='text/csv',
            use_container_width=True
        )
    elif format == 'excel':
        excel_data = convert_df_to_excel(df)
        st.download_button(
            label="📥 下载 Excel",
            data=excel_data,
            file_name=f"{filename}.xlsx",
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            use_container_width=True
        )


def export_multiple_dfs(dfs_dict, filename_prefix='export'):
    """
    导出多个DataFrame到一个Excel文件

    Args:
        dfs_dict (dict): {sheet_name: df} 的字典
        filename_prefix (str): 文件名前缀

    Returns:
        None (直接触发下载)
    """
    if not dfs_dict:
        st.warning("⚠️ 没有可导出的数据")
        return

    # 生成Excel文件
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for sheet_name, df in dfs_dict.items():
            df.to_excel(writer, index=False, sheet_name=sheet_name[:31])  # Excel sheet名称最长31字符

    processed_data = output.getvalue()

    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{filename_prefix}_{timestamp}.xlsx"

    st.download_button(
        label="📥 下载完整报告 (Excel)",
        data=processed_data,
        file_name=filename,
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        use_container_width=True
    )


def display_export_section(df, filename_prefix, title="数据导出"):
    """
    显示导出区域

    Args:
        df (pd.DataFrame): 要导出的数据
        filename_prefix (str): 文件名前缀
        title (str): 标题
    """
    if df is None or df.empty:
        return

    st.subheader(f"📤 {title}")

    col1, col2 = st.columns(2)

    with col1:
        st.write(f"📊 数据行数: {len(df):,}")
        st.write(f"📋 数据列数: {len(df.columns)}")

    with col2:
        export_format = st.radio(
            "导出格式",
            ['csv', 'excel'],
            horizontal=True,
            label_visibility='collapsed',
            key=f"export_format_{filename_prefix}"
        )

    export_dataframe(df, filename_prefix, export_format)


def create_summary_report(df_rfm, df_cluster, df_cohort):
    """
    创建综合分析报告

    Args:
        df_rfm (pd.DataFrame): RFM数据
        df_cluster (pd.DataFrame): 聚类数据
        df_cohort (pd.DataFrame): Cohort数据

    Returns:
        dict: {sheet_name: df} 的字典
    """
    summary = {}

    # 1. RFM分析摘要
    if df_rfm is not None and not df_rfm.empty:
        rfm_summary = df_rfm.groupby('CustomerSegment').agg({
            'CustomerID': 'count',
            'Recency': 'mean',
            'Frequency': 'mean',
            'Monetary': ['mean', 'sum']
        }).round(2)
        rfm_summary.columns = ['客户数', '平均Recency', '平均Frequency', '平均Monetary', '总Monetary']
        summary['RFM分析摘要'] = rfm_summary

    # 2. 客户分群摘要
    if df_cluster is not None and not df_cluster.empty:
        cluster_summary = df_cluster.groupby(['Cluster', 'Cluster_Label']).agg({
            'CustomerID': 'count',
            'Recency': 'mean',
            'Frequency': 'mean',
            'Monetary': 'mean'
        }).round(2)
        cluster_summary.columns = ['客户数', '平均Recency', '平均Frequency', '平均Monetary']
        summary['客户分群摘要'] = cluster_summary

    # 3. Cohort留存率
    if df_cohort is not None and not df_cohort.empty:
        summary['Cohort留存率'] = df_cohort

    return summary


def display_full_export(df_rfm, df_cluster, df_cohort):
    """
    显示完整导出界面

    Args:
        df_rfm (pd.DataFrame): RFM数据
        df_cluster (pd.DataFrame): 聚类数据
        df_cohort (pd.DataFrame): Cohort数据
    """
    st.divider()
    st.subheader("📦 批量导出")

    tabs = st.tabs(["完整报告", "RFM数据", "客户分群", "Cohort数据"])

    with tabs[0]:
        st.info("📄 将所有分析结果导出到一个Excel文件，包含多个工作表")

        summary_report = create_summary_report(df_rfm, df_cluster, df_cohort)

        if summary_report:
            export_multiple_dfs(summary_report, 'retail_analytics_full_report')
        else:
            st.warning("⚠️ 没有可导出的数据")

    with tabs[1]:
        if df_rfm is not None and not df_rfm.empty:
            display_export_section(df_rfm, 'rfm_features', 'RFM分析数据')
        else:
            st.warning("⚠️ RFM数据不可用")

    with tabs[2]:
        if df_cluster is not None and not df_cluster.empty:
            display_export_section(df_cluster, 'clustering_results', '客户分群数据')
        else:
            st.warning("⚠️ 聚类数据不可用")

    with tabs[3]:
        if df_cohort is not None and not df_cohort.empty:
            display_export_section(df_cohort, 'cohort_retention', 'Cohort留存数据')
        else:
            st.warning("⚠️ Cohort数据不可用")
