"""
AWS S3上传模块
将处理后的数据上传到S3存储桶
"""

import boto3
import os
from pathlib import Path
from botocore.exceptions import ClientError
import sys
from dotenv import load_dotenv

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.constants import DATA_PROCESSED_PATH

def load_env_vars():
    """加载环境变量"""
    load_dotenv()
    return {
        'AWS_ACCESS_KEY_ID': os.getenv('AWS_ACCESS_KEY_ID'),
        'AWS_SECRET_ACCESS_KEY': os.getenv('AWS_SECRET_ACCESS_KEY'),
        'AWS_REGION': os.getenv('AWS_REGION', 'us-east-1'),
        'S3_BUCKET_NAME': os.getenv('S3_BUCKET_NAME', 'retail-customer-analytics')
    }


def create_s3_client():
    """
    创建S3客户端

    Returns:
        boto3.client: S3客户端
    """
    try:
        env_vars = load_env_vars()
        s3_client = boto3.client(
            's3',
            aws_access_key_id=env_vars['AWS_ACCESS_KEY_ID'],
            aws_secret_access_key=env_vars['AWS_SECRET_ACCESS_KEY'],
            region_name=env_vars['AWS_REGION']
        )
        print("✓ S3客户端创建成功")
        return s3_client
    except Exception as e:
        print(f"✗ S3客户端创建失败: {e}")
        raise


def create_bucket(s3_client, bucket_name):
    """
    创建S3存储桶（如果不存在）

    Args:
        s3_client: S3客户端
        bucket_name (str): 存储桶名称
    """
    try:
        # 检查存储桶是否存在
        s3_client.head_bucket(Bucket=bucket_name)
        print(f"✓ 存储桶 {bucket_name} 已存在")
    except ClientError as e:
        error_code = int(e.response['Error']['Code'])
        if error_code == 404:
            try:
                s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={
                        'LocationConstraint': AWS_REGION
                    }
                )
                print(f"✓ 存储桶 {bucket_name} 创建成功")
            except Exception as create_error:
                # 某些区域（如us-east-1）不支持LocationConstraint
                s3_client.create_bucket(Bucket=bucket_name)
                print(f"✓ 存储桶 {bucket_name} 创建成功")
        else:
            raise


def upload_file_to_s3(s3_client, file_path, bucket_name, s3_key=None):
    """
    上传文件到S3

    Args:
        s3_client: S3客户端
        file_path (str): 本地文件路径
        bucket_name (str): S3存储桶名称
        s3_key (str): S3对象键（可选，默认为文件名）

    Returns:
        str: S3对象URI
    """
    try:
        if s3_key is None:
            s3_key = os.path.basename(file_path)

        # 上传文件
        s3_client.upload_file(
            file_path,
            bucket_name,
            s3_key
        )

        s3_uri = f"s3://{bucket_name}/{s3_key}"
        print(f"✓ 文件上传成功: {file_path} -> {s3_uri}")
        return s3_uri

    except Exception as e:
        print(f"✗ 文件上传失败: {e}")
        raise


def upload_processed_data():
    """
    上传所有处理后的数据到S3

    Returns:
        list: 上传的文件URI列表
    """
    print("=" * 60)
    print("上传处理后的数据到S3")
    print("=" * 60)

    # 创建S3客户端
    s3_client = create_s3_client()

    # 获取环境变量
    env_vars = load_env_vars()
    bucket_name = env_vars['S3_BUCKET_NAME']

    # 创建存储桶
    create_bucket(s3_client, bucket_name)

    # 定义要上传的文件映射
    files_to_upload = {
        'rfm_features.csv': 'processed/rfm_features.csv',
        'clustering_results.csv': 'processed/clustering_results.csv',
        'cohort_data_retention.csv': 'processed/cohort_data_retention.csv',
        'purchase_prediction_results.csv': 'processed/purchase_prediction_results.csv',
        'category_analysis.csv': 'processed/category_analysis.csv',
        'churn_prediction_results.csv': 'processed/churn_prediction_results.csv',
        'monthly_sales_analysis.csv': 'processed/monthly_sales_analysis.csv',
        'quarterly_sales_analysis.csv': 'processed/quarterly_sales_analysis.csv',
        'weekday_sales_analysis.csv': 'processed/weekday_sales_analysis.csv'
    }

    uploaded_uris = []
    processed_path = os.path.join(project_root, DATA_PROCESSED_PATH)

    # 上传每个文件
    for local_file, s3_key in files_to_upload.items():
        file_path = os.path.join(processed_path, local_file)

        if os.path.exists(file_path):
            try:
                uri = upload_file_to_s3(s3_client, file_path, bucket_name, s3_key)
                uploaded_uris.append(uri)
            except Exception as e:
                print(f"✗ 上传 {local_file} 失败: {e}")
                raise
        else:
            print(f"⚠ 文件不存在: {file_path}")
            raise FileNotFoundError(f"文件不存在，无法上传: {file_path}")

    # 上传模型文件
    model_files = [
        'kmeans_model.pkl',
        'xgboost_model.pkl',
        'random_forest_model.pkl',
        'gradient_boosting_model.pkl',
        'pca_model.pkl',
        'scaler.pkl',
        'churn_prediction_model.pkl',
        'churn_scaler.pkl'
    ]

    model_path = os.path.join(project_root, 'models')
    for model_file in model_files:
        file_path = os.path.join(model_path, model_file)
        if os.path.exists(file_path):
            try:
                uri = upload_file_to_s3(s3_client, file_path, bucket_name, f'models/{model_file}')
                uploaded_uris.append(uri)
            except Exception as e:
                print(f"✗ 上传 {model_file} 失败: {e}")
                raise
        else:
            print(f"⚠ 模型文件不存在: {file_path}")
            raise FileNotFoundError(f"模型文件不存在，无法上传: {file_path}")

    print("\n" + "=" * 60)
    print(f"成功上传 {len(uploaded_uris)} 个文件到S3")
    print("=" * 60)

    return uploaded_uris


def list_s3_objects(s3_client, bucket_name, prefix=''):
    """
    列出S3存储桶中的对象

    Args:
        s3_client: S3客户端
        bucket_name (str): 存储桶名称
        prefix (str): 前缀过滤

    Returns:
        list: 对象列表
    """
    try:
        response = s3_client.list_objects_v2(
            Bucket=bucket_name,
            Prefix=prefix
        )

        if 'Contents' in response:
            objects = response['Contents']
            print(f"\n✓ 存储桶 {bucket_name} 中的对象（前缀: {prefix}）:")
            for obj in objects:
                print(f"  - {obj['Key']} ({obj['Size']} bytes)")
            return objects
        else:
            print(f"\n✓ 存储桶 {bucket_name} 中没有对象（前缀: {prefix}）")
            return []

    except Exception as e:
        print(f"✗ 列出对象失败: {e}")
        return []


if __name__ == "__main__":
    # 上传处理后的数据
    upload_processed_data()

    # 列出上传的文件
    s3_client = create_s3_client()
    env_vars = load_env_vars()
    list_s3_objects(s3_client, env_vars['S3_BUCKET_NAME'])
