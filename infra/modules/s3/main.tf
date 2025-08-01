resource "aws_s3_bucket" "inputs" {
  bucket = "${var.bucket_prefix}-inputs"
  acl    = "private"
  versioning { enabled = true }
  server_side_encryption_configuration {
    rule { apply_server_side_encryption_by_default { sse_algorithm = "AES256" } }
  }
}

resource "aws_s3_bucket" "intermediate" {
  bucket = "${var.bucket_prefix}-intermediate"
  acl    = "private"
  versioning { enabled = true }
  server_side_encryption_configuration {
    rule { apply_server_side_encryption_by_default { sse_algorithm = "AES256" } }
  }
}

resource "aws_s3_bucket" "outputs" {
  bucket = "${var.bucket_prefix}-outputs"
  acl    = "private"
  versioning { enabled = true }
  server_side_encryption_configuration {
    rule { apply_server_side_encryption_by_default { sse_algorithm = "AES256" } }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "inputs_lifecycle" {
  bucket = aws_s3_bucket.inputs.id
  rule {
    id     = "abort-multipart"
    status = "Enabled"
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "intermediate_lifecycle" {
  bucket = aws_s3_bucket.intermediate.id
  rule {
    id     = "expire-intermediate"
    status = "Enabled"
    expiration {
      days = 7
    }
    prefix = ""
  }
}
