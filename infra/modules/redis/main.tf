resource "aws_elasticache_subnet_group" "this" {
  name       = "${var.environment}-redis-subnet-group"
  subnet_ids = var.subnets
  tags = { Environment = var.environment }
}

resource "aws_elasticache_cluster" "this" {
  cluster_id           = "${var.environment}-redis"
  engine               = "redis"
  node_type            = var.node_type
  num_cache_nodes      = 1
  subnet_group_name    = aws_elasticache_subnet_group.this.name
  security_group_ids   = var.security_group_ids
  parameter_group_name = "default.redis6.x"
  tags = { Environment = var.environment }
}

output "cache_endpoint" {
  value = aws_elasticache_cluster.this.cache_nodes[0].address
}
