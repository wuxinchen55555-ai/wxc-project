#!/bin/bash

# ECS/Fargate Airflow 部署脚本
# 使用方法: ./scripts/deploy_to_ecs.sh [region]

set -e

# 配置变量
REGION="${1:-us-east-1}"
PROJECT_NAME="airflow-retail-analytics"
VPC_CIDR="10.0.0.0/16"
SUBNET1_CIDR="10.0.1.0/24"
SUBNET2_CIDR="10.0.2.0/24"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查 AWS CLI 和 Docker
check_prerequisites() {
    log_info "检查先决条件..."

    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI 未安装。请访问 https://aws.amazon.com/cli/"
        exit 1
    fi

    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装。请访问 https://docs.docker.com/get-docker/"
        exit 1
    fi

    # 检查 AWS 凭证
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "AWS 凭证未配置。请运行 'aws configure'"
        exit 1
    fi

    ACCOUNT_ID=$(aws sts get-caller-identity --query 'Account' --output text)
    log_info "AWS 账户: $ACCOUNT_ID"
    log_info "区域: $REGION"
}

# 创建 IAM 角色
create_iam_roles() {
    log_info "创建 IAM 角色..."

    # ECS 任务执行角色
    log_info "创建 ecsTaskExecutionRole..."
    aws iam create-role \
        --role-name ecsTaskExecutionRole \
        --assume-role-policy-document '{
            "Version": "2012-10-17",
            "Statement": [{
                "Effect": "Allow",
                "Principal": {"Service": "ecs-tasks.amazonaws.com"},
                "Action": "sts:AssumeRole"
            }]
        }' 2>/dev/null || log_warn "ecsTaskExecutionRole 已存在"

    aws iam attach-role-policy \
        --role-name ecsTaskExecutionRole \
        --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy

    # Airflow 任务角色
    log_info "创建 airflowTaskRole..."
    aws iam create-role \
        --role-name airflowTaskRole \
        --assume-role-policy-document '{
            "Version": "2012-10-17",
            "Statement": [{
                "Effect": "Allow",
                "Principal": {"Service": "ecs-tasks.amazonaws.com"},
                "Action": "sts:AssumeRole"
            }]
        }' 2>/dev/null || log_warn "airflowTaskRole 已存在"

    # 附加策略
    aws iam attach-role-policy \
        --role-name airflowTaskRole \
        --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess

    aws iam attach-role-policy \
        --role-name airflowTaskRole \
        --policy-arn arn:aws:iam::aws:policy/AmazonRDSFullAccess

    aws iam attach-role-policy \
        --role-name airflowTaskRole \
        --policy-arn arn:aws:iam::aws:policy/AmazonElastiCacheFullAccess

    aws iam attach-role-policy \
        --role-name airflowTaskRole \
        --policy-arn arn:aws:iam::aws:policy/CloudWatchLogsFullAccess

    log_info "IAM 角色创建完成"
}

# 创建 VPC 和网络
create_networking() {
    log_info "创建网络基础设施..."

    # 创建 VPC
    log_info "创建 VPC..."
    VPC_ID=$(aws ec2 create-vpc \
        --cidr-block $VPC_CIDR \
        --tag-specifications "ResourceType=vpc,Tags=[{Key=Name,Value=$PROJECT_NAME-vpc}]" \
        --query 'Vpc.VpcId' \
        --output text)

    log_info "VPC ID: $VPC_ID"

    # 启用 DNS 支持
    aws ec2 modify-vpc-attribute --vpc-id $VPC_ID --enable-dns-support "{\"Value\":true}"
    aws ec2 modify-vpc-attribute --vpc-id $VPC_ID --enable-dns-hostnames "{\"Value\":true}"

    # 创建子网
    log_info "创建子网..."
    SUBNET1_ID=$(aws ec2 create-subnet \
        --vpc-id $VPC_ID \
        --cidr-block $SUBNET1_CIDR \
        --availability-zone ${REGION}a \
        --tag-specifications "ResourceType=subnet,Tags=[{Key=Name,Value=$PROJECT_NAME-subnet-1}]" \
        --query 'Subnet.SubnetId' \
        --output text)

    SUBNET2_ID=$(aws ec2 create-subnet \
        --vpc-id $VPC_ID \
        --cidr-block $SUBNET2_CIDR \
        --availability-zone ${REGION}b \
        --tag-specifications "ResourceType=subnet,Tags=[{Key=Name,Value=$PROJECT_NAME-subnet-2}]" \
        --query 'Subnet.SubnetId' \
        --output text)

    log_info "子网 1: $SUBNET1_ID"
    log_info "子网 2: $SUBNET2_ID"

    # 创建安全组
    log_info "创建安全组..."
    SECURITY_GROUP_ID=$(aws ec2 create-security-group \
        --group-name $PROJECT_NAME-sg \
        --description "Airflow security group" \
        --vpc-id $VPC_ID \
        --query 'GroupId' \
        --output text)

    # 添加入站规则
    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 8080 \
        --cidr 0.0.0.0/0

    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 8793 \
        --source-group $SECURITY_GROUP_ID

    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 5432 \
        --source-group $SECURITY_GROUP_ID

    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 6379 \
        --source-group $SECURITY_GROUP_ID

    log_info "安全组 ID: $SECURITY_GROUP_ID"

    # 创建互联网网关
    log_info "创建互联网网关..."
    IGW_ID=$(aws ec2 create-internet-gateway \
        --query 'InternetGateway.InternetGatewayId' \
        --output text)

    aws ec2 attach-internet-gateway --internet-gateway-id $IGW_ID --vpc-id $VPC_ID

    # 创建路由表
    log_info "创建路由表..."
    ROUTE_TABLE_ID=$(aws ec2 create-route-table \
        --vpc-id $VPC_ID \
        --query 'RouteTable.RouteTableId' \
        --output text)

    aws ec2 create-route \
        --route-table-id $ROUTE_TABLE_ID \
        --destination-cidr-block 0.0.0.0/0 \
        --gateway-id $IGW_ID

    # 关联子网到路由表
    aws ec2 associate-route-table --route-table-id $ROUTE_TABLE_ID --subnet-id $SUBNET1_ID
    aws ec2 associate-route-table --route-table-id $ROUTE_TABLE_ID --subnet-id $SUBNET2_ID

    log_info "网络创建完成"
}

# 等待 RDS 可用
wait_for_rds() {
    local db_identifier=$1
    log_info "等待 RDS 实例可用..."
    aws rds wait db-instance-available \
        --db-instance-identifier $db_identifier
    log_info "RDS 实例已可用"
}

# 创建 RDS PostgreSQL
create_rds() {
    log_info "创建 RDS PostgreSQL 实例..."

    # 读取密码
    read -sp "请输入 RDS 主用户密码: " DB_PASSWORD
    echo

    # 创建子网组
    log_info "创建 RDS 子网组..."
    aws rds create-db-subnet-group \
        --db-subnet-group-name ${PROJECT_NAME}-subnet-group \
        --db-subnet-group-description "Airflow RDS subnet group" \
        --subnet-ids $SUBNET1_ID $SUBNET2_ID

    # 创建数据库实例
    log_info "创建 RDS 实例（这可能需要 10-15 分钟）..."
    RDS_ENDPOINT=$(aws rds create-db-instance \
        --db-instance-identifier $PROJECT_NAME-db \
        --db-instance-class db.t3.micro \
        --engine postgres \
        --engine-version 14.10 \
        --allocated-storage 20 \
        --master-username airflow \
        --master-user-password "$DB_PASSWORD" \
        --db-name airflow \
        --vpc-security-group-ids $SECURITY_GROUP_ID \
        --db-subnet-group-name ${PROJECT_NAME}-subnet-group \
        --publicly-accessible \
        --query 'DBInstance.Endpoint.Address' \
        --output text)

    log_info "RDS 端点: $RDS_ENDPOINT"

    # 等待实例可用
    wait_for_rds $PROJECT_NAME-db

    log_info "RDS 创建完成"
}

# 创建 ElastiCache Redis
create_elasticache() {
    log_info "创建 ElastiCache Redis 集群..."

    # 创建子网组
    log_info "创建 ElastiCache 子网组..."
    aws elasticache create-cache-subnet-group \
        --cache-subnet-group-name ${PROJECT_NAME}-cache-subnet-group \
        --cache-subnet-group-description "Airflow ElastiCache subnet group" \
        --subnet-ids $SUBNET1_ID $SUBNET2_ID

    # 创建 Redis 集群
    log_info "创建 Redis 集群（这可能需要 5-10 分钟）..."
    REDIS_ENDPOINT=$(aws elasticache create-replication-group \
        --replication-group-id ${PROJECT_NAME}-redis \
        --replication-group-description "Airflow Redis cluster" \
        --engine redis \
        --engine-version 7.0 \
        --cache-node-type cache.t3.micro \
        --num-node-groups 1 \
        --replicas-per-node-group 0 \
        --cache-subnet-group-name ${PROJECT_NAME}-cache-subnet-group \
        --security-group-ids $SECURITY_GROUP_ID \
        --query 'ReplicationGroups[0].PrimaryEndpoint.Address' \
        --output text)

    log_info "Redis 端点: $REDIS_ENDPOINT"

    # 等待集群可用
    log_info "等待 Redis 集群可用..."
    aws elasticache wait replication-group-available \
        --replication-group-id ${PROJECT_NAME}-redis

    log_info "ElastiCache 创建完成"
}

# 创建 ECR 仓库
create_ecr() {
    log_info "创建 ECR 仓库..."

    aws ecr create-repository \
        --repository-name $PROJECT_NAME \
        --region $REGION

    log_info "ECR 仓库: ${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/$PROJECT_NAME"
}

# 构建并推送镜像
build_and_push_image() {
    log_info "构建 Docker 镜像..."

    # 登录 ECR
    log_info "登录 ECR..."
    aws ecr get-login-password --region $REGION | \
        docker login --username AWS --password-stdin \
        ${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com

    # 构建镜像
    log_info "构建 Airflow 镜像..."
    docker build -f Dockerfile.aws -t $PROJECT_NAME:latest .

    # 标记镜像
    docker tag $PROJECT_NAME:latest ${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/$PROJECT_NAME:latest

    # 推送镜像
    log_info "推送镜像到 ECR..."
    docker push ${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/$PROJECT_NAME:latest

    log_info "镜像推送完成"
}

# 创建 ECS 集群和任务定义
create_ecs_resources() {
    log_info "创建 ECS 集群..."

    aws ecs create-cluster \
        --cluster-name $PROJECT_NAME-cluster

    log_info "ECS 集群创建完成"
}

# 保存配置
save_config() {
    log_info "保存配置信息..."

    cat > .aws-config << EOF
# ECS/Fargate Airflow 部署配置
# 生成时间: $(date)

AWS_ACCOUNT_ID=$ACCOUNT_ID
AWS_REGION=$REGION

# 网络配置
VPC_ID=$VPC_ID
SUBNET1_ID=$SUBNET1_ID
SUBNET2_ID=$SUBNET2_ID
SECURITY_GROUP_ID=$SECURITY_GROUP_ID

# 数据库配置
RDS_ENDPOINT=$RDS_ENDPOINT
RDS_PORT=5432
RDS_DB_NAME=airflow
RDS_USER=airflow

# Redis 配置
REDIS_ENDPOINT=$REDIS_ENDPOINT
REDIS_PORT=6379

# ECR 配置
ECR_REPO=${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/$PROJECT_NAME

# 项目名称
PROJECT_NAME=$PROJECT_NAME
EOF

    log_info "配置已保存到 .aws-config"
}

# 主函数
main() {
    echo "========================================"
    echo "  ECS/Fargate Airflow 部署脚本"
    echo "========================================"
    echo

    # 检查先决条件
    check_prerequisites

    # 确认
    echo
    log_warn "此脚本将创建以下 AWS 资源:"
    echo "  - VPC, 子网, 安全组"
    echo "  - RDS PostgreSQL"
    echo "  - ElastiCache Redis"
    echo "  - ECR 仓库"
    echo "  - ECS 集群"
    echo
    read -p "确认继续? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "部署已取消"
        exit 0
    fi

    # 创建资源
    create_iam_roles
    create_networking
    create_rds
    create_elasticache
    create_ecr
    build_and_push_image
    create_ecs_resources

    # 保存配置
    save_config

    echo
    log_info "========================================"
    log_info "  基础设施部署完成!"
    log_info "========================================"
    echo
    log_info "下一步:"
    echo "  1. 查看 .aws-config 文件获取配置信息"
    echo "  2. 更新 ECS 任务定义文件"
    echo "  3. 创建 ECS 服务"
    echo "  4. 初始化 Airflow 数据库"
    echo
    log_info "请参阅 ECS_AIRFLOW_DEPLOYMENT.md 获取详细步骤"
}

# 运行主函数
main
