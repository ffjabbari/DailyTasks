"""Live tests against real AWS (work2). Run: AWS_PROFILE=website-deploy .venv/bin/python -m pytest -m live

They use the real runner code with the real S3 and Lambda adapters, a throwaway test app in the registry, and a test results folder in
the registry bucket (not the tab's data). Everything they write is deleted afterwards. The costs task runs once (about $0.02).
"""

from __future__ import annotations

import json
import os

import pytest

boto3 = pytest.importorskip("boto3")
pytestmark = pytest.mark.live

for k in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"):
    os.environ.pop(k, None)

from dailytasks.runner import LambdaFunctions, Runner, S3Store, Settings  # noqa: E402

APP = "zz-livetest"
UNTAGGED = "lending-engine-api"  # a real Lambda with no dailytask tags


@pytest.fixture(scope="module")
def aws():
    session = boto3.Session(profile_name=os.environ.get("AWS_PROFILE", "website-deploy"), region_name="us-east-1")
    account = session.client("sts").get_caller_identity()["Account"]
    return session, account, f"dailytask-registry-{account}"


@pytest.fixture(scope="module")
def run_doc(aws):
    session, account, registry = aws
    s3 = session.client("s3")

    def arn(name):
        return f"arn:aws:lambda:us-east-1:{account}:function:{name}"

    manifest = {"standard": "dailytask/1", "app": APP, "repo": "DailyTasks live test", "tasks": [
        {"task": "untagged", "title": "Untagged Lambda must be refused", "lambda": arn(UNTAGGED), "when": {"on": ["on-demand"]}},
        {"task": "missing", "title": "Missing Lambda", "lambda": arn("dailytask-does-not-exist"), "when": {"on": ["on-demand"]}},
        {"task": "wrong-app", "title": "Lambda tagged for another app", "lambda": arn("costaware-cost-report"), "when": {"on": ["on-demand"]}},
    ]}
    bad = {"standard": "dailytask/1", "app": "zz-wrong-folder", "repo": "x", "tasks": []}
    s3.put_object(Bucket=registry, Key=f"apps/{APP}/dailytask.json", Body=json.dumps(manifest).encode())
    s3.put_object(Bucket=registry, Key="apps/zz-livetest-bad/dailytask.json", Body=json.dumps(bad).encode())
    # costaware's own manifest only runs on mac-login and daily, so we copy it under the test app's trigger
    real = json.loads(s3.get_object(Bucket=registry, Key="apps/costaware/dailytask.json")["Body"].read())
    for t in real["tasks"]:
        t["when"] = {"on": ["on-demand"]}
    s3.put_object(Bucket=registry, Key="apps/costaware-livetest/dailytask.json", Body=json.dumps(real).encode())  # app mismatch: invalid

    def client_for(a, timeout=30):
        from botocore.config import Config
        return session.client("lambda", config=Config(read_timeout=timeout + 5, retries={"max_attempts": 1}))

    runner = Runner(Settings(registry, registry, "livetest/"), S3Store(s3), LambdaFunctions(client_for))
    try:
        out = runner.run("on-demand")
        doc = json.loads(s3.get_object(Bucket=registry, Key="livetest/latest.json")["Body"].read())
        again = runner.run("on-demand")
        yield out, doc, again
    finally:
        for key in [f"apps/{APP}/dailytask.json", "apps/zz-livetest-bad/dailytask.json", "apps/costaware-livetest/dailytask.json"]:
            s3.delete_object(Bucket=registry, Key=key)
        for page in s3.get_paginator("list_objects_v2").paginate(Bucket=registry, Prefix="livetest/"):
            for o in page.get("Contents", []):
                s3.delete_object(Bucket=registry, Key=o["Key"])
        # the registry is versioned: remove the test versions too, so only real manifests remain
        for v in s3.list_object_versions(Bucket=registry, Prefix="apps/zz-").get("Versions", []) + \
                s3.list_object_versions(Bucket=registry, Prefix="apps/costaware-livetest/").get("Versions", []):
            s3.delete_object(Bucket=registry, Key=v["Key"], VersionId=v["VersionId"])
        for v in s3.list_object_versions(Bucket=registry, Prefix="apps/").get("DeleteMarkers", []):
            if v["Key"].startswith(("apps/zz-", "apps/costaware-livetest/")):
                s3.delete_object(Bucket=registry, Key=v["Key"], VersionId=v["VersionId"])


def statuses(doc):
    return {(t["app"], t["task"]): (t["status"], t.get("reason", "")) for t in doc["tasks"]}


def test_untagged_real_lambda_is_refused(run_doc):
    _, doc, _ = run_doc
    assert statuses(doc)[(APP, "untagged")] == ("invalid", "lambda not tagged for dailytask/1")


def test_missing_real_lambda_is_reported(run_doc):
    _, doc, _ = run_doc
    assert statuses(doc)[(APP, "missing")] == ("invalid", "lambda not deployed")


def test_lambda_tagged_for_another_app_is_refused(run_doc):
    _, doc, _ = run_doc
    st, why = statuses(doc)[(APP, "wrong-app")]
    assert st == "invalid" and "costaware" in why


def test_bad_manifests_are_invalid_and_do_not_stop_the_run(run_doc):
    _, doc, _ = run_doc
    assert doc["apps"]["zz-livetest-bad"].startswith("invalid") and "does not match its folder" in doc["apps"]["zz-livetest-bad"]
    assert doc["apps"]["costaware-livetest"].startswith("invalid")
    assert doc["apps"]["costaware"] == "ok"
    assert statuses(doc)[("costaware", "aws-costs")][0] == "skipped"  # its real manifest is not set for on-demand


def test_second_run_same_day_is_a_repeat(run_doc):
    out, _, again = run_doc
    assert again["repeat"] and again["run_id"] == out["run_id"]


def test_runner_role_may_only_invoke_tagged_lambdas(aws):
    """IAM's own evaluation of the runner role: invoke is allowed only with the dailytask/1 resource tag."""
    session, account, _ = aws
    iam = session.client("iam")
    role = f"arn:aws:iam::{account}:role/dailytasks-runner"
    fn = f"arn:aws:lambda:us-east-1:{account}:function:{UNTAGGED}"

    def decision(tag_value):
        ctx = [] if tag_value is None else [{"ContextKeyName": "aws:ResourceTag/dailytask:standard", "ContextKeyValues": [tag_value], "ContextKeyType": "string"}]
        r = iam.simulate_principal_policy(PolicySourceArn=role, ActionNames=["lambda:InvokeFunction"], ResourceArns=[fn], ContextEntries=ctx)
        return r["EvaluationResults"][0]["EvalDecision"]

    assert decision("dailytask/1") == "allowed"
    assert decision(None) == "implicitDeny"
    assert decision("something-else") == "implicitDeny"


def test_runner_role_cannot_write_the_registry(aws):
    session, account, registry = aws
    r = session.client("iam").simulate_principal_policy(
        PolicySourceArn=f"arn:aws:iam::{account}:role/dailytasks-runner", ActionNames=["s3:PutObject", "s3:DeleteObject"],
        ResourceArns=[f"arn:aws:s3:::{registry}/apps/costaware/dailytask.json"])
    assert all(e["EvalDecision"] != "allowed" for e in r["EvaluationResults"])
