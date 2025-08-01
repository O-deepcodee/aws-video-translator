// ECS Cluster and Service for Flask API
resource "aws_ecs_cluster" "this" {
  name = "${var.environment}-ecs-cluster"
}

resource "aws_ecs_task_definition" "this" {
  family                   = "${var.environment}-api-task"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = var.execution_role_arn
  task_role_arn            = var.task_role_arn

  container_definitions = jsonencode([
    {
      name      = "api"
      image     = var.api_image
      cpu       = 512
      memory    = 1024
      essential = true
      portMappings = [{ containerPort = 5000, hostPort = 5000 }]
      environment = [ for k, v in var.env : { name = k, value = v } ]
      logConfiguration = { logDriver = "awslogs", options = { 
        "awslogs-region"  = var.aws_region,
        "awslogs-group"   = var.log_group,
        "awslogs-stream-prefix" = "api"
      }}
    }
  ])
}

resource "aws_ecs_service" "this" {
  name            = "${var.environment}-api-service"
  cluster         = aws_ecs_cluster.this.id
  desired_count   = var.desired_count
  launch_type     = "FARGATE"
  task_definition = aws_ecs_task_definition.this.arn
  network_configuration { 
    subnets         = var.subnets
    security_groups = var.security_groups
    assign_public_ip= false
  }

  load_balancer {
    target_group_arn = var.target_group_arn
    container_name   = "api"
    container_port   = 5000
  }

  deployment_controller { type = "ECS" }
  tags = { Environment = var.environment }
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/${var.environment}-api"
  retention_in_days = 14
  tags = { Environment = var.environment }
}
