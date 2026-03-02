#!/bin/bash

# ECS 服务创建脚本
# 在完成基础部署后运行此脚本

set -e

# 加载配置
if [ -f .aws-config ]; then
    source .aws-config
else
    echo "错误: .aws-config 文件不存在"
    echo "请先运行 ./scripts/deploy_to_ecs.sh"
    exit 1
fi

# 加载环境变量
if [ -f .env ]; then
    source .env
else
    echo "错误: .env 文件不存在"
    exit 1
fi

# 颜色输出
GREEN='\033[0;32m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

# 创建日志组
create_log_groups() {
    log_info "创建 CloudWatch 日志组..."

    aws logs create-log-group \
        --log-group-name /ecs/airflow-webserver \
        --region $AWS_REGION 2>/dev/null || true

    aws logs create-log-group \
        --log-group-name /ecs/airflow-scheduler \
        --region $AWS_REGION 2>/dev/null || true

    aws logs create-log-group \
        --log-group-name /ecs/airflow-worker \
        --region $AWS_REGION 2>/dev/null || true

    log_info "日志组创建完成"
}

# 替换模板变量
replace_template_vars() {
    local input_file=$1
    local output_file=$2

    sed -e "s|{{AWS_ACCOUNT_ID}}|$AWS_ACCOUNT_ID|g" \
        -e "s|{{AWS_REGION}}|$AWS_REGION|g" \
        -e "s|{{ECR_REPO}}|$ECR_REPO|g" \
        -e "s|{{RDS_ENDPOINT}}|$RDS_ENDPOINT|g" \
        -e "s|{{RDS_PORT}}|$RDS_PORT|g" \
        -e "s|{{RDS_DB_NAME}}|$RDS_DB_NAME|g" \
        -e "s|{{RDS_USER}}|$RDS_USER|g" \
        -e "s|{{RDS_PASSWORD}}|$DB_PASSWORD|g" \
        -e "s|{{REDIS_ENDPOINT}}|$REDIS_ENDPOINT|g" \
        -e "s|{{REDIS_PORT}}|$REDIS_PORT|g" \
        -e "s|{{AWS_ACCESS_KEY_ID}}|$AWS_ACCESS_KEY_ID|g" \
        -e "s|{{AWS_SECRET_ACCESS_KEY}}|$AWS_SECRET_ACCESS_KEY|g" \
        -e "s|{{S3_BUCKET_NAME}}|$S3_BUCKET_NAME|g" \
        "$input_file" > "$output_file"
}

# 注册任务定义
register_task_definitions() {
    log_info "注册 ECS 任务定义..."

    # 替换变量
    replace_template_vars ecs-task-definitions/airflow-webserver.json /tmp/airflow-webserver.json
    replace_template_vars ecs-task-definitions/airflow-scheduler.json /tmp/airflow-scheduler.json
    replace_template_vars ecs-task-definitions/airflow-worker.json /tmp/airflow-worker.json

    # 注册任务定义
    aws ecs register-task-definition \
        --cli-input-json file:///tmp/airflow-webserver.json \
        --region $AWS_REGION

    aws ecs register-task-definition \
        --cli-input-json file:///tmp/airflow-scheduler.json \
        --region $AWS_REGION

    aws ecs register-task-definition \
        --cli-input-json file:///tmp/airflow-worker.json \
        --region $AWS_REGION

    log_info "任务定义注册完成"
}

# 创建 ECS 服务
create_services() {
    log_info "创建 ECS 服务..."

    # Webserver
    aws ecs create-service \
        --cluster ${PROJECT_NAME}-cluster \
        --service-name airflow-webserver \
        --task-definition airflow-webserver \
        --desired-count 1 \
        --launch-type FARGATE \
        --network-configuration "awsvpcConfiguration={subnets=[$SUBNET1_ID,$SUBNET2_ID],securityGroups=[$SECURITY_GROUP_ID],assignPublicIp=ENABLED}" \
        --deployment-configuration "maximumPercent=200,minimumHealthyPercent=50" \
        --region $AWS_REGION

    log_info "Webserver 服务已创建"

    # Scheduler
    aws ecs create-service \
        --cluster ${PROJECT_NAME}-cluster \
        --service-name airflow-scheduler \
        --task-definition airflow-scheduler \
        --desired-count 1 \
        --launch-type FARGATE \
        --network-configuration "awsvpcConfiguration={subnets=[$SUBNET1_ID,$SUBNET2_ID],securityGroups=[$SECURITY_GROUP_ID],assignPublicIp=ENABLED}" \
        --deployment-configuration "maximumPercent=200,minimumHealthyPercent=50" \
        --region $AWS_REGION

    log_info "Scheduler 服务已创建"

    # Worker
    aws ecs create-service \
        --cluster ${PROJECT_NAME}-cluster \
        --service-name airflow-worker \
        --task-definition airflow-worker \
        --desired-count 2 \
        --launch-type FARGATE \
        --network-configuration "awsvpcConfiguration={subnets=[$SUBNET1_ID,$SUBNET2_ID],securityGroups=[$SECURITY_GROUP_ID],assignPublicIp=ENABLED}" \
        --deployment-configuration "maximumPercent=200,minimumHealthyPercent=50" \
        --region $AWS_REGION

    log_info "Worker 服务已创建"
}

# 初始化 Airflow 数据库
init_airflow_db() {
    log_info "初始化 Airflow 数据库..."

    # 运行初始化任务
    TASK_ARN=$(aws ecs run-task \
        --cluster ${PROJECT_NAME}-cluster \
        --task-definition airflow-webserver \
        --launch-type FARGATE \
        --count 1 \
        --network-configuration "awsvpcConfiguration={subnets=[$SUBNET1_ID],securityGroups=[$SECURITY_GROUP_ID],assignPublicIp=ENABLED}" \
        --overrides '{
            "containerOverrides": [
                {
                    "name": "airflow-webserver",
                    "command": ["bash", "-c", "airflow db init && airflow db upgrade && airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@retail-analytics.com --password admin"]
                }
            ]
        }' \
        --region $AWS_REGION \
        --query 'tasks[0].taskArn' \
        --output text)

    log_info "初始化任务已提交: $TASK_ARN"
    log_info "请等待任务完成后访问 Airflow UI"

    # 获取任务 IP
    log_info "等待任务启动..."
    sleep 30

    TASK_ID=$(echo $TASK_ARN | awk -F'/' '{print $NF}')

    # 检查任务状态
    for i in {1..10}; do
        TASK_STATUS=$(aws ecs describe-tasks \
            --cluster ${PROJECT_NAME}-cluster \
            --tasks $TASK_ID \
            --region $AWS_REGION \
            --query 'tasks[0].lastStatus' \
            --output text)

        log_info "任务状态: $TASK_STATUS"

        if [ "$TASK_STATUS" = "STOPPED" ]; then
            log_info "初始化任务完成"
            break
        fi

        sleep 10
    done
}

# 获取 Webserver 访问地址
get_webserver_url() {
    log_info "等待 Webserver 服务启动..."
    sleep 30

    # 获取任务
    TASK_ARN=$(aws ecs list-tasks \
        --cluster ${PROJECT_NAME}-cluster \
        --service-name airflow-webserver \
        --region $AWS_REGION \
        --query 'taskArns[0]' \
        --output text)

    if [ -z "$TASK_ARN" ]; then
        log_info "未找到运行中的 Webserver 任务"
        return
    fi

    TASK_ID=$(echo $TASK_ARN | awk -F'/' '{print $NF}')

    # 获取任务 IP
    for i in {1..10}; do
        PRIVATE_IP=$(aws ecs describe-tasks \
            --cluster ${PROJECT_NAME}-cluster \
            --tasks $TASK_ID \
            --region $AWS_REGION \
            --query 'tasks[0].attachments[0].details[?name==`privateIPv4Address`].value' \
            --output text)

        if [ -n "$PRIVATE_IP" ]; then
            log_info "========================================"
            log_info "  Airflow Web UI"
            log_info "========================================"
            log_info "URL: http://$PRIVATE_IP:8080"
            log_info "用户名: admin"
            log_info "密码: admin"
            log_info "========================================"

            # 保存访问信息
            echo "AIRFLOW_URL=http://$PRIVATE_IP:8080" >> .aws-config
            break
        fi

        log_info "等待任务 IP 获取..."
        sleep 10
    done
}

# 主函数
main() {
    echo "========================================"
    echo "  创建 ECS 服务"
    echo "========================================"
    echo

    read -sp "请输入 RDS 密码: " DB_PASSWORD
    echo
    echo

    create_log_groups
    register_task_definitions
    create_services
    init_airflow_db
    get_webserver_url

    echo
    log_info "========================================"
    log_info "  部署完成!"
    log_info "========================================"
    echo
    log_info "下一步:"
    echo "  1. 访问 Airflow Web UI"
    echo "  2. 验证 DAG 已加载"
    echo "  3. 手动触发 DAG 运行"
    echo
    log_info "查看日志:"
    echo "  aws logs tail /ecs/airflow-webserver --follow"
    echo "  aws logs tail /ecs/airflow-scheduler --follow"
    echo "  aws logs tail /ecs/airflow-worker --follow"
}

# 运行主函数
main
