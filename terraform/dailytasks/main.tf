# DailyTasks stack (work2): the shared registry, the DailyTask runner, its daily schedule, and the Mac hook's invoke-only IAM user.
# Design: Docs/004-architecture.html. Registered in Costaware's minimize-cost.yaml as protected (other repos write into the registry).

terraform {
  required_version = ">= 1.6"
  required_providers {
    aws     = { source = "hashicorp/aws", version = "~> 5.0" }
    archive = { source = "hashicorp/archive", version = "~> 2.4" }
  }
  backend "s3" {}
}

provider "aws" {
  region  = "us-east-1"
  profile = var.aws_profile
  default_tags {
    tags = {
      "costaware:system" = "dailytasks"
      "managed-by"       = "terraform"
      "repo"             = "DailyTasks"
    }
  }
}

data "aws_caller_identity" "me" {}

locals {
  account        = data.aws_caller_identity.me.account_id
  registry       = "dailytask-registry-${local.account}"
  runner_name    = "dailytasks-runner"
  results_prefix = "docs2/dailytasks/data/"
}

# ---------- Registry: one private bucket, a folder per app (apps/<app>/dailytask.json) ----------

resource "aws_s3_bucket" "registry" {
  bucket = local.registry
  tags   = { "costaware:component" = "registry" }
}

resource "aws_s3_bucket_public_access_block" "registry" {
  bucket                  = aws_s3_bucket.registry.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "registry" {
  bucket = aws_s3_bucket.registry.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "registry" {
  bucket = aws_s3_bucket.registry.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "registry" {
  bucket = aws_s3_bucket.registry.id
  rule {
    id     = "old-manifest-versions"
    status = "Enabled"
    filter {}
    noncurrent_version_expiration { noncurrent_days = 30 }
  }
}

resource "aws_s3_bucket_policy" "registry" {
  bucket = aws_s3_bucket.registry.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "TlsOnly"
      Effect    = "Deny"
      Principal = "*"
      Action    = "s3:*"
      Resource  = [aws_s3_bucket.registry.arn, "${aws_s3_bucket.registry.arn}/*"]
      Condition = { Bool = { "aws:SecureTransport" = "false" } }
    }]
  })
}

# ---------- The daily-suite event bus (shared by every Daily app; Docs/003 of each Daily repo) ----------

resource "aws_cloudwatch_event_bus" "suite" {
  name = "daily-suite"
  tags = { "costaware:component" = "event-bus" }
}

# The website's contact form runs in the work account; it may put only contact.message.received events on the suite bus.
resource "aws_cloudwatch_event_bus_policy" "suite" {
  event_bus_name = aws_cloudwatch_event_bus.suite.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "WebsiteContactForm"
      Effect    = "Allow"
      Principal = { AWS = var.contact_form_role_arn }
      Action    = "events:PutEvents"
      Resource  = aws_cloudwatch_event_bus.suite.arn
      Condition = { StringEquals = { "events:detail-type" = "contact.message.received", "events:source" = "website" } }
    }]
  })
}

# ---------- Runner ----------

data "archive_file" "runner" {
  type        = "zip"
  source_dir  = "${path.module}/../../src"
  output_path = "${path.module}/build/runner.zip"
  excludes = ["dailytasks.egg-info/PKG-INFO", "dailytasks.egg-info/SOURCES.txt", "dailytasks.egg-info/dependency_links.txt",
    "dailytasks.egg-info/requires.txt", "dailytasks.egg-info/top_level.txt", "dailytasks/__pycache__/__init__.cpython-312.pyc",
  "dailytasks/__pycache__/runner.cpython-312.pyc", "dailytasks/__pycache__/standard.cpython-312.pyc"]
}

resource "aws_iam_role" "runner" {
  name = local.runner_name
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "lambda.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
  tags = { "costaware:component" = "runner" }
}

resource "aws_iam_role_policy" "runner" {
  name = "dailytasks-runner"
  role = aws_iam_role.runner.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "ListRegistry", Effect = "Allow", Action = "s3:ListBucket", Resource = aws_s3_bucket.registry.arn,
      Condition = { StringLike = { "s3:prefix" = ["apps/*"] } } },
      { Sid = "ReadManifests", Effect = "Allow", Action = "s3:GetObject", Resource = "${aws_s3_bucket.registry.arn}/apps/*" },
      { Sid = "ListResults", Effect = "Allow", Action = "s3:ListBucket", Resource = "arn:aws:s3:::${var.results_bucket}",
      Condition = { StringLike = { "s3:prefix" = ["${local.results_prefix}*"] } } },
      { Sid = "WriteResults", Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"],
      Resource = "arn:aws:s3:::${var.results_bucket}/${local.results_prefix}*" },
      { Sid = "ReadTaskTags", Effect = "Allow", Action = ["lambda:ListTags", "lambda:GetFunction"],
      Resource = "arn:aws:lambda:us-east-1:${local.account}:function:*" },
      { Sid      = "InvokeTaggedTasksOnly", Effect = "Allow", Action = "lambda:InvokeFunction",
        Resource = "arn:aws:lambda:us-east-1:${local.account}:function:*",
      Condition = { StringEquals = { "aws:ResourceTag/dailytask:standard" = "dailytask/1" } } },
      { Sid = "Logs", Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.runner.arn}:*" },
      { Sid = "SuiteEvents", Effect = "Allow", Action = "events:PutEvents", Resource = aws_cloudwatch_event_bus.suite.arn },
    ]
  })
}

resource "aws_cloudwatch_log_group" "runner" {
  name              = "/aws/lambda/${local.runner_name}"
  retention_in_days = 14
  tags              = { "costaware:component" = "runner" }
}

resource "aws_lambda_function" "runner" {
  function_name    = local.runner_name
  description      = "DailyTasks: reads the registry and invokes each app's tagged daily-task Lambdas (dailytask/1)"
  role             = aws_iam_role.runner.arn
  runtime          = "python3.12"
  architectures    = ["arm64"]
  handler          = "dailytasks.runner.handler"
  filename         = data.archive_file.runner.output_path
  source_code_hash = data.archive_file.runner.output_base64sha256
  memory_size      = 256
  timeout          = 900
  environment {
    variables = {
      REGISTRY_BUCKET = aws_s3_bucket.registry.id
      RESULTS_BUCKET  = var.results_bucket
      RESULTS_PREFIX  = local.results_prefix
      ACCOUNT_ROLES   = jsonencode(var.account_roles)
      BUS_NAME        = aws_cloudwatch_event_bus.suite.name
    }
  }
  depends_on = [aws_cloudwatch_log_group.runner]
  tags       = { "costaware:component" = "runner" }
}

# ---------- Daily schedule (backup when the Mac stays closed) ----------

resource "aws_iam_role" "scheduler" {
  name = "dailytasks-scheduler"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "scheduler.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
  tags = { "costaware:component" = "schedule" }
}

resource "aws_iam_role_policy" "scheduler" {
  name   = "invoke-runner"
  role   = aws_iam_role.scheduler.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Action = "lambda:InvokeFunction", Resource = aws_lambda_function.runner.arn }] })
}

resource "aws_scheduler_schedule" "daily" {
  name                         = "dailytasks-daily"
  schedule_expression          = var.daily_cron
  schedule_expression_timezone = "America/Chicago"
  flexible_time_window { mode = "OFF" }
  target {
    arn      = aws_lambda_function.runner.arn
    role_arn = aws_iam_role.scheduler.arn
    input    = jsonencode({ trigger = "daily" })
    retry_policy { maximum_retry_attempts = 1 }
  }
}

# ---------- Mac hook: an IAM user that may only invoke the runner ----------
# Its access key is created with the AWS CLI (scripts/create-hook-key.py), not here, so no secret lands in Terraform state.

resource "aws_iam_user" "hook" {
  name = "dailytasks-invoke"
  tags = { "costaware:component" = "mac-hook" }
}

resource "aws_iam_user_policy" "hook" {
  name = "invoke-runner-only"
  user = aws_iam_user.hook.name
  policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Action = "lambda:InvokeFunction", Resource = [aws_lambda_function.runner.arn,
  replace(aws_lambda_function.runner.arn, ":function:dailytasks-runner", ":function:dailynotes-reminder")] }] }) # DailyNotes reminders, pulled by scripts/reminders.py
}
