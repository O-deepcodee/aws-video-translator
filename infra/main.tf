terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 4.0" }
  }
  backend "s3" {
    bucket = "${var.bucket_prefix}-terraform-state"
    key    = "infra/terraform.tfstate"
    region = var.aws_region
  }
}

provider "aws" {
  region = var.aws_region
}

module "vpc" {
  source         = "./modules/vpc"
  vpc_cidr       = var.vpc_cidr
  public_subnets = var.public_subnets
  private_subnets= var.private_subnets
  environment    = var.environment
}

module "rds" {
  source         = "./modules/rds"
  vpc_id         = module.vpc.vpc_id
  private_subnets= module.vpc.private_subnets
  db_name        = var.db_name
  db_username    = var.db_username
  db_password    = var.db_password
  environment    = var.environment
}

module "redis" {
  source         = "./modules/redis"
  vpc_id         = module.vpc.vpc_id
  subnets        = module.vpc.private_subnets
  node_type      = var.redis_node_type
  environment    = var.environment
}

module "s3" {
  source      = "./modules/s3"
  bucket_prefix = var.bucket_prefix
  region      = var.aws_region
  environment = var.environment
}

module "iam" {
  source      = "./modules/iam"
  aws_region  = var.aws_region
  environment = var.environment
}

module "step_functions" {
  source              = "./modules/step_functions"
  state_machine_name  = "${var.environment}-video-translator"
  definition          = file("./step_functions/definition.json")
  role_arn            = module.iam.step_functions_role_arn
  environment         = var.environment
}

module "monitoring" {
  source           = "./modules/monitoring"
  environment      = var.environment
  alarm_email      = var.alarm_email
  lambda_functions = [for name, fn in module.lambdas.functions : fn.function_name]
  step_function_arn= module.step_functions.state_machine_arn
}

module "alb" {
  source         = "./modules/alb"
  environment    = var.environment
  public_subnets = var.public_subnets
  security_groups= [module.vpc.lambda_sg_id]
  vpc_id         = module.vpc.vpc_id
  certificate_arn= var.certificate_arn
}

module "ecs" {
  source            = "./modules/ecs"
  environment       = var.environment
  aws_region        = var.aws_region
  execution_role_arn= module.iam.lambda_role_arn
  task_role_arn     = module.iam.lambda_role_arn
  api_image         = var.api_image
  subnets           = module.vpc.private_subnets
  security_groups   = [module.vpc.lambda_sg_id]
  desired_count     = 2
  log_group         = aws_cloudwatch_log_group.api.name
  target_group_arn  = module.alb.api_target_group_arn
}
