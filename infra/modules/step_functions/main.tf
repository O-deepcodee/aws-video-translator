resource "aws_sfn_state_machine" "this" {
  name     = var.state_machine_name
  role_arn = var.role_arn
  definition = var.definition
  tags = { Environment = var.environment }
}

output "state_machine_arn" {
  value = aws_sfn_state_machine.this.arn
}
