# SNS topic for alerts
resource "aws_sns_topic" "alerts" {
  name = var.sns_topic_name
  tags = { Environment = var.environment }
}

# Email subscription
resource "aws_sns_topic_subscription" "email" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# CloudWatch Alarms for Lambda
resource "aws_cloudwatch_metric_alarm" "lambda_errors" {
  for_each          = toset(var.lambda_functions)
  alarm_name        = "${var.environment}-${each.key}-lambda-errors"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Lambda"
  period              = 300
  statistic           = "Sum"
  threshold           = 1
  dimensions = {FunctionName = each.key}
  alarm_actions       = [aws_sns_topic.alerts.arn]
}

# Lambda Duration alarm
resource "aws_cloudwatch_metric_alarm" "lambda_duration" {
  for_each          = toset(var.lambda_functions)
  alarm_name        = "${var.environment}-${each.key}-lambda-duration"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "Duration"
  namespace           = "AWS/Lambda"
  period              = 300
  statistic           = "Average"
  threshold           = 1000
  dimensions = {FunctionName = each.key}
  alarm_actions       = [aws_sns_topic.alerts.arn]
}

# Step Functions failures
resource "aws_cloudwatch_metric_alarm" "sf_failures" {
  alarm_name          = "${var.environment}-sf-executions-failed"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "ExecutionsFailed"
  namespace           = "AWS/States"
  period              = 300
  statistic           = "Sum"
  dimensions = {StateMachineArn = var.step_function_arn}
  threshold           = 1
  alarm_actions       = [aws_sns_topic.alerts.arn]
}

# Step Functions success rate alarm
resource "aws_cloudwatch_metric_alarm" "sf_success_rate" {
  alarm_name          = "${var.environment}-sf-success-rate-low"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = 1
  metric_name         = "ExecutionsSucceeded"
  namespace           = "AWS/States"
  period              = 300
  statistic           = "Sum"
  dimensions = {StateMachineArn = var.step_function_arn}
  threshold           = 1
  alarm_actions       = [aws_sns_topic.alerts.arn]
}
