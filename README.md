# DailyTasks

Runs every DailyTaskable repo's daily tasks and shows the results on a private Daily Tasks tab on ffjconsultingllc.com
(`/docs2/dailytasks/`, behind the Docs2 sign-in with MFA). Standard: `dailytask/1`. Design: `Docs/` (open `Docs/index.html`).

## Run it

```bash
python3.12 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pytest                         # runner and standard tests (no AWS)
.venv/bin/pytest -m live                 # the same cases against real AWS (after the stack is applied)
```

## Where things are

| Path | What |
|---|---|
| `src/dailytasks/standard.py` | The dailytask/1 standard: manifest, event and result checks, tags |
| `src/dailytasks/runner.py` | The DailyTask runner Lambda |
| `terraform/dailytasks/` | Stack in work2: registry bucket, runner, daily schedule, the Mac hook's invoke-only IAM user |
| `terraform/modules/dailytaskable/` | Module any repo uses to become DailyTaskable (writes its manifest, returns its Lambda tags) |
| `dashboard/` | The Daily Tasks tab (React, Vite) |
| `scripts/morning.py` | The Mac hook's script |
| `scripts/install-mac-hook.py` | Install, test or remove the LaunchAgent |
| `scripts/create-hook-key.py` | Create the invoke-only access key as profile `dailytasks-invoke` (never prints the secret) |
| `scripts/publish-tab.py` | Build and upload the tab (`--push`) |

## Deploy (in order, each with Fred's yes)

```bash
cd terraform/dailytasks && cp backend.s3.tfbackend.example backend.s3.tfbackend && cp terraform.tfvars.example terraform.tfvars  # fill in
env -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY terraform init -backend-config=backend.s3.tfbackend
env -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY terraform apply
cd ../.. && python3 scripts/create-hook-key.py
python3 scripts/publish-tab.py --push      # needs publish.env (git-ignored)
python3 scripts/install-mac-hook.py --test
```

## Making another repo DailyTaskable

Add the `dailytaskable` module to its Terraform (see `Docs/002-standard.html`), merge `module.dailytask.lambda_tags["<task>"]` into its
Lambda's tags, and have the Lambda answer events with `"standard": "dailytask/1"`. The next run picks it up. First example: Costaware's
cost report (`terraform/cost-report`).
