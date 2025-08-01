resource "aws_db_subnet_group" "this" {
  name       = "${var.environment}-db-subnet-group"
  subnet_ids = var.private_subnets
  tags = {
    Environment = var.environment
  }
}

resource "aws_db_instance" "this" {
  identifier              = "${var.environment}-db"
  engine                  = "postgres"
  engine_version          = "13.7"
  instance_class          = "db.t3.medium"
  allocated_storage       = 20
  name                    = var.db_name
  username                = var.db_username
  password                = var.db_password
  parameter_group_name    = "default.postgres13"
  db_subnet_group_name    = aws_db_subnet_group.this.name
  vpc_security_group_ids  = [var.security_group_id]
  backup_retention_period = 7
  skip_final_snapshot     = true
  publicly_accessible     = false
  tags = {
    Environment = var.environment
  }
}
