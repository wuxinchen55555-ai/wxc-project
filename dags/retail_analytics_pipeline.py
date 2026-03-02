"""
零售客户分析 - Airflow DAG
调度零售数据的ETL、分析和上传到S3的完整流程
"""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from etls.aws_s3_upload import upload_processed_data, list_s3_objects
from scripts.run_full_etl import main as run_full_etl

# 默认参数
default_args = {
    'owner': 'retail-analytics',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=2),
}

# 创建DAG
dag = DAG(
    'retail_analytics_pipeline',
    default_args=default_args,
    description='零售客户分析ETL流程',
    schedule_interval='@daily',  # 每天执行一次
    catchup=False,
    tags=['retail', 'etl', 'analytics', 'customer-segmentation'],
    max_active_runs=1
)

# Task 1: 运行完整ETL流程
run_etl_task = PythonOperator(
    task_id='run_full_etl',
    python_callable=run_full_etl,
    dag=dag
)

# Task 2: 上传处理后的数据到S3
upload_to_s3_task = PythonOperator(
    task_id='upload_to_s3',
    python_callable=upload_processed_data,
    retries=3,
    retry_delay=timedelta(minutes=1),
    dag=dag
)

# Task 3: 列出S3中的文件（验证）
def list_s3_files(**context):
    """列出S3中的文件"""
    from etls.aws_s3_upload import create_s3_client
    s3_client = create_s3_client()
    bucket_name = os.getenv('S3_BUCKET_NAME', 'retail-customer-analytics')
    return list_s3_objects(s3_client, bucket_name, prefix='processed/')

list_s3_files_task = PythonOperator(
    task_id='list_s3_files',
    python_callable=list_s3_files,
    dag=dag
)

# Task 4: 清理临时文件（可选）
cleanup_task = BashOperator(
    task_id='cleanup_temp_files',
    bash_command=f'find {project_root}/logs -name "*.log" -mtime +7 -delete',
    dag=dag
)

# 定义任务依赖
run_etl_task >> upload_to_s3_task >> list_s3_files_task >> cleanup_task
