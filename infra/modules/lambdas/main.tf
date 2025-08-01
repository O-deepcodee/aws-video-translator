resource "aws_lambda_function" "task" {
  for_each = var.functions

  function_name = each.key
  filename      = each.value.package
  handler       = each.value.handler
  role          = each.value.role_arn
  runtime       = each.value.runtime
  timeout       = each.value.timeout
  memory_size   = each.value.memory
  vpc_config {
    subnet_ids         = var.subnet_ids
    security_group_ids = [var.lambda_sg_id]
  }
  environment {
    variables = merge(var.common_env, each.value.env)
  }
  tracing_config { mode = "Active" }
  tags = { Environment = var.environment }
}
