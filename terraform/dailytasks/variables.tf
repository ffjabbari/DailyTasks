variable "aws_profile" {
  description = "AWS CLI profile for work2 (admin profile, for Terraform only)"
  type        = string
  default     = "website-deploy"
}

variable "results_bucket" {
  description = "The website's private bucket (behind the Docs2 sign-in). Results go under docs2/dailytasks/data/. Set in terraform.tfvars."
  type        = string
}

variable "daily_cron" {
  description = "EventBridge Scheduler expression for the backup daily run, in America/Chicago"
  type        = string
  default     = "cron(30 7 * * ? *)"
}

variable "account_roles" {
  description = "Roles to assume for task Lambdas in other accounts: { \"<account id>\" = \"<role arn>\" }. Empty until a task lives in work."
  type        = map(string)
  default     = {}
}

variable "contact_form_role_arn" {
  description = "The website contact form Lambda's role in the work account (may put contact.message.received on the suite bus). Set in terraform.tfvars."
  type        = string
}
