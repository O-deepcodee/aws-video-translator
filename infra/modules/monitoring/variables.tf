variable "environment" { description = "Deployment environment" type = string }
variable "alarm_email" { description = "Email to notify on alarms" type = string }
variable "lambda_functions" { description = "List of Lambda function names to monitor" type = list(string) }
variable "step_function_arn" { description = "ARN of the Step Functions state machine" type = string }
variable "sns_topic_name" { description = "Name for SNS topic for alerts" type = string default = "${var.environment}-alerts" }
