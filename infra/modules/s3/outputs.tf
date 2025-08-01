output "inputs_bucket" {
  description = "Name of the inputs S3 bucket"
  value       = aws_s3_bucket.inputs.bucket
}

output "intermediate_bucket" {
  description = "Name of the intermediate S3 bucket"
  value       = aws_s3_bucket.intermediate.bucket
}

output "outputs_bucket" {
  description = "Name of the outputs S3 bucket"
  value       = aws_s3_bucket.outputs.bucket
}
