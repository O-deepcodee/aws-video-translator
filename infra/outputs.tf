output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "rds_endpoint" {
  description = "RDS endpoint"
  value       = module.rds.db_endpoint
}

output "redis_endpoint" {
  description = "Redis endpoint"
  value       = module.redis.cache_endpoint
}

output "s3_buckets" {
  description = "S3 bucket names"
  value = {
    inputs      = module.s3.inputs_bucket
    intermediate= module.s3.intermediate_bucket
    outputs     = module.s3.outputs_bucket
  }
}

output "step_functions_arn" {
  description = "State Machine ARN"
  value       = module.step_functions.state_machine_arn
}
