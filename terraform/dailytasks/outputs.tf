output "registry_bucket" {
  value = aws_s3_bucket.registry.id
}

output "runner_arn" {
  value = aws_lambda_function.runner.arn
}

output "runner_role_arn" {
  value = aws_iam_role.runner.arn
}

output "suite_bus_name" {
  value = aws_cloudwatch_event_bus.suite.name
}

output "suite_bus_arn" {
  value = aws_cloudwatch_event_bus.suite.arn
}

output "hook_user" {
  value = aws_iam_user.hook.name
}
