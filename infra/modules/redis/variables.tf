variable "environment" { type = string }
variable "subnets" { type = list(string) }
variable "node_type" { type = string }
variable "security_group_ids" { type = list(string) }
