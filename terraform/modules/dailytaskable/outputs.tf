output "lambda_tags" {
  description = "Tags to merge into each task Lambda's tags, by task ID"
  value       = local.lambda_tags
}

output "manifest_key" {
  value = aws_s3_object.manifest.key
}

output "manifest_json" {
  value = jsonencode(local.manifest)
}
