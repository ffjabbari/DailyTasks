# Makes a repo DailyTaskable (Docs/002-standard.html): writes apps/<app>/dailytask.json to the registry and returns the tags to put
# on the repo's own task Lambdas. It creates no Lambdas.

terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
}

data "aws_caller_identity" "me" {}

locals {
  # The function name, not its ARN, comes in, so a repo can tag its Lambda with lambda_tags without a dependency cycle.
  arn = { for id, t in var.tasks : id => "arn:aws:lambda:us-east-1:${data.aws_caller_identity.me.account_id}:function:${t.lambda_name}" }

  manifest = {
    standard = "dailytask/1"
    app      = var.app
    repo     = var.repo
    tasks = [for id, t in var.tasks : merge(
      {
        task            = id
        title           = t.title
        lambda          = local.arn[id]
        when            = { for k, v in t.when : k => v if v != null }
        input           = t.input
        timeout_seconds = t.timeout
        keep_days       = t.keep_days
        enabled         = t.enabled
      }
    )]
  }

  # One Lambda may do several tasks: its dailytask:tasks tag lists them all.
  tasks_by_lambda = { for n in distinct([for t in var.tasks : t.lambda_name]) : n => sort([for id, t in var.tasks : id if t.lambda_name == n]) }

  lambda_tags = { for id, t in var.tasks : id => {
    "dailytask:standard" = "dailytask/1"
    "dailytask:app"      = var.app
    "dailytask:tasks"    = join(" ", local.tasks_by_lambda[t.lambda_name])
  } }
}

resource "aws_s3_object" "manifest" {
  bucket        = var.registry_bucket
  key           = "apps/${var.app}/dailytask.json"
  content       = jsonencode(local.manifest)
  content_type  = "application/json"
  cache_control = "no-cache"
}
