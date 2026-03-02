"""
Airflow集成模块
提供从Streamlit触发Airflow DAG的功能
"""
import boto3
import os
import streamlit as st
import requests
from datetime import datetime


def get_airflow_base_url():
    """获取Airflow基础URL"""
    return os.getenv('AIRFLOW_BASE_URL', 'http://airflow-nlb-aa0efa67291ce3f3.elb.us-east-1.amazonaws.com:8080')


def get_airflow_auth():
    """获取Airflow认证信息"""
    username = os.getenv('AIRFLOW_USERNAME', 'admin')
    password = os.getenv('AIRFLOW_PASSWORD', 'admin')
    return (username, password)


def trigger_dag(dag_id='retail_analytics_pipeline', conf=None):
    """
    触发Airflow DAG

    Args:
        dag_id (str): DAG ID
        conf (dict): DAG配置参数

    Returns:
        dict: 触发结果
    """
    try:
        base_url = get_airflow_base_url()
        auth = get_airflow_auth()

        # 触发DAG
        trigger_url = f"{base_url}/api/v1/dags/{dag_id}/dagRuns"

        payload = {}
        if conf:
            payload['conf'] = conf

        response = requests.post(
            trigger_url,
            json=payload,
            auth=auth,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()
            st.success(f"✅ DAG触发成功！DAG Run ID: {result['dag_run_id']}")
            return {
                'success': True,
                'dag_run_id': result['dag_run_id'],
                'execution_date': result['execution_date']
            }
        else:
            st.error(f"❌ DAG触发失败: {response.status_code}")
            st.error(f"错误信息: {response.text}")
            return {
                'success': False,
                'error': response.text
            }

    except requests.exceptions.ConnectionError:
        st.error("❌ 无法连接到Airflow服务器")
        st.info("💡 请检查Airflow服务是否运行")
        return {'success': False, 'error': 'Connection error'}
    except Exception as e:
        st.error(f"❌ 触发DAG时出错: {str(e)}")
        return {'success': False, 'error': str(e)}


def get_dag_status(dag_id='retail_analytics_pipeline'):
    """
    获取DAG状态

    Args:
        dag_id (str): DAG ID

    Returns:
        dict: DAG状态信息
    """
    try:
        base_url = get_airflow_base_url()
        auth = get_airflow_auth()

        # 获取DAG信息
        status_url = f"{base_url}/api/v1/dags/{dag_id}"

        response = requests.get(
            status_url,
            auth=auth,
            timeout=10
        )

        if response.status_code == 200:
            dag_info = response.json()
            return {
                'success': True,
                'dag_id': dag_info['dag_id'],
                'is_paused': dag_info['is_paused'],
                'is_active': dag_info['is_active'],
                'last_dagrun': dag_info.get('last_dagrun'),
                'next_dagrun': dag_info.get('next_dagrun')
            }
        else:
            return {'success': False, 'error': response.text}

    except Exception as e:
        return {'success': False, 'error': str(e)}


def get_dag_runs(dag_id='retail_analytics_pipeline', limit=5):
    """
    获取最近的DAG运行记录

    Args:
        dag_id (str): DAG ID
        limit (int): 返回记录数

    Returns:
        list: DAG运行记录列表
    """
    try:
        base_url = get_airflow_base_url()
        auth = get_airflow_auth()

        # 获取DAG运行记录
        runs_url = f"{base_url}/api/v1/dags/{dag_id}/dagRuns?limit={limit}&order_by=-execution_date"

        response = requests.get(
            runs_url,
            auth=auth,
            timeout=10
        )

        if response.status_code == 200:
            runs = response.json()['dag_runs']
            return {
                'success': True,
                'runs': runs
            }
        else:
            return {'success': False, 'error': response.text}

    except Exception as e:
        return {'success': False, 'error': str(e)}


def display_dag_status_sidebar():
    """在侧边栏显示DAG状态"""
    st.markdown("### 🔄 ETL 状态")

    # 获取DAG状态
    status = get_dag_status()

    if status['success']:
        if status['is_paused']:
            st.warning("⏸️ DAG 已暂停")
        else:
            st.success("▶️ DAG 运行中")

        # 显示最近运行
        runs = get_dag_runs()

        if runs['success'] and runs['runs']:
            st.markdown("**最近运行：**")

            for run in runs['runs']:
                state_emoji = {
                    'success': '✅',
                    'failed': '❌',
                    'running': '🔄',
                    'queued': '⏳',
                    'upstream_failed': '⚠️'
                }.get(run['state'], '❓')

                execution_date = datetime.fromisoformat(
                    run['execution_date'].replace('Z', '+00:00')
                ).strftime('%m-%d %H:%M')

                st.markdown(f"{state_emoji} {execution_date} - {run['state']}")


def display_trigger_button():
    """显示触发DAG的按钮"""
    st.divider()
    st.markdown("### 🚀 手动触发ETL")

    dag_id = st.selectbox(
        "选择DAG",
        ['retail_analytics_pipeline'],
        index=0,
        key='dag_selector'
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        trigger_button = st.button(
            "🚀 触发ETL流程",
            use_container_width=True,
            type="primary"
        )

    with col2:
        if st.button("🔄 刷新状态", use_container_width=True):
            st.rerun()

    if trigger_button:
        with st.spinner("正在触发DAG..."):
            result = trigger_dag(dag_id)

            if result['success']:
                st.balloons()
                st.info(f"""
                🎉 DAG已成功触发！

                **DAG Run ID**: `{result['dag_run_id']}`
                **执行时间**: `{result['execution_date']}`

                请在Airflow Web UI中查看执行进度:
                http://airflow-nlb-aa0efa67291ce3f3.elb.us-east-1.amazonaws.com:8080
                """)


def display_dag_runs_table():
    """显示DAG运行记录表格"""
    st.divider()
    st.subheader("📊 DAG运行历史")

    runs = get_dag_runs(limit=10)

    if runs['success'] and runs['runs']:
        import pandas as pd

        # 转换为DataFrame
        data = []
        for run in runs['runs']:
            data.append({
                '执行时间': datetime.fromisoformat(
                    run['execution_date'].replace('Z', '+00:00')
                ).strftime('%Y-%m-%d %H:%M:%S'),
                '状态': run['state'],
                'DAG Run ID': run['dag_run_id'],
                '开始时间': run.get('start_date', 'N/A'),
                '结束时间': run.get('end_date', 'N/A')
            })

        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("⚠️ 无法获取DAG运行记录")
