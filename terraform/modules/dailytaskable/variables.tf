variable "app" {
  description = "App ID: 2 to 20 lowercase letters, digits or hyphens, starting with a letter"
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,19}$", var.app))
    error_message = "app must be 2 to 20 lowercase letters, digits or hyphens, starting with a letter."
  }
}

variable "repo" {
  description = "The repo's name, for people reading the Daily Tasks tab"
  type        = string
}

variable "registry_bucket" {
  description = "The DailyTasks registry bucket (output registry_bucket of the dailytasks stack). Keep it in a git-ignored tfvars file."
  type        = string
}

variable "tasks" {
  description = "Daily tasks by task ID"
  type = map(object({
    title       = string
    lambda_name = string # the task Lambda's function name, in us-east-1 in this account
    when = object({
      on            = list(string)
      daily_at      = optional(string)
      timezone      = optional(string)
      weekdays_only = optional(bool)
    })
    input     = optional(map(any), {})
    timeout   = optional(number, 60)
    keep_days = optional(number, 30)
    enabled   = optional(bool, true)
  }))
  validation {
    condition     = length(var.tasks) >= 1 && length(var.tasks) <= 20 && alltrue([for id, _ in var.tasks : can(regex("^[a-z][a-z0-9-]{1,29}$", id))])
    error_message = "Give 1 to 20 tasks; task IDs are 2 to 30 lowercase letters, digits or hyphens, starting with a letter."
  }
  validation {
    condition     = alltrue([for t in var.tasks : can(regex("^[A-Za-z0-9_-]{1,64}$", t.lambda_name))])
    error_message = "lambda_name must be a Lambda function name (letters, digits, - and _, up to 64)."
  }
  validation {
    condition     = alltrue([for t in var.tasks : alltrue([for o in t.when.on : contains(["mac-login", "daily", "on-demand"], o)]) && length(t.when.on) > 0])
    error_message = "when.on must list one or more of mac-login, daily, on-demand."
  }
  validation {
    condition     = alltrue([for t in var.tasks : t.timeout >= 5 && t.timeout <= 840 && t.keep_days >= 1 && t.keep_days <= 400])
    error_message = "timeout must be 5 to 840 seconds and keep_days 1 to 400."
  }
}
