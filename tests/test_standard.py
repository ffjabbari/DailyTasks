import pytest

from dailytasks import standard as std

ARN = "arn:aws:lambda:us-east-1:111122223333:function:costaware-cost-report"


def good():
    return {"standard": "dailytask/1", "app": "costaware", "repo": "Costaware",
            "tasks": [{"task": "aws-costs", "title": "AWS costs", "lambda": ARN, "when": {"on": ["mac-login", "daily"], "daily_at": "07:30"},
                       "timeout_seconds": 120, "keep_days": 400, "enabled": True, "input": {}}]}


def test_good_manifest_passes():
    assert std.validate_manifest(good(), folder_app="costaware") == []


@pytest.mark.parametrize("change,expect", [
    (lambda m: m.update(standard="dailytask/2"), "standard"),
    (lambda m: m.update(app="Costaware"), "app must be"),
    (lambda m: m.update(extra=1), "unknown fields"),
    (lambda m: m.update(tasks=[]), "1 to 20"),
    (lambda m: m["tasks"][0].update(task="A"), "task must be"),
    (lambda m: m["tasks"][0].update(**{"lambda": "arn:aws:lambda:us-west-2:111122223333:function:x"}), "us-east-1"),
    (lambda m: m["tasks"][0]["when"].update(on=["hourly"]), "when.on"),
    (lambda m: m["tasks"][0]["when"].update(daily_at="7:30"), "HH:MM"),
    (lambda m: m["tasks"][0].update(timeout_seconds=900), "5 to 840"),
    (lambda m: m["tasks"][0].update(keep_days=0), "1 to 400"),
    (lambda m: m["tasks"][0].update(enabled="yes"), "enabled"),
    (lambda m: m["tasks"].append(dict(m["tasks"][0])), "used twice"),
])
def test_bad_manifests_are_caught(change, expect):
    m = good()
    change(m)
    problems = std.validate_manifest(m, folder_app="costaware")
    assert problems and any(expect in p for p in problems), problems


def test_folder_must_match_app():
    assert any("does not match its folder" in p for p in std.validate_manifest(good(), folder_app="other"))


def test_results():
    assert std.validate_result({"standard": "dailytask/1", "status": "ok", "summary": "fine"}) == []
    assert std.validate_result({"standard": "dailytask/1", "status": "great", "summary": "x"})
    assert std.validate_result({"standard": "dailytask/1", "status": "ok", "summary": ""})
    assert std.validate_result({"standard": "dailytask/1", "status": "ok", "summary": "x", "links": [{"title": "a", "url": "javascript:alert(1)"}]})
    assert std.validate_result({"standard": "dailytask/1", "status": "ok", "summary": "x", "data": "y" * 300_000})
    assert std.validate_result("not a dict")


def test_tags():
    tags = {"dailytask:standard": "dailytask/1", "dailytask:app": "costaware", "dailytask:tasks": "aws-costs idle"}
    assert std.check_tags(tags, "costaware", "aws-costs") is None
    assert std.check_tags(tags, "costaware", "idle") is None
    assert std.check_tags(tags, "costaware", "other")
    assert std.check_tags(tags, "buystock", "aws-costs")
    assert std.check_tags({}, "costaware", "aws-costs") == "lambda not tagged for dailytask/1"


def test_is_dailytask_event():
    assert std.is_dailytask_event({"standard": "dailytask/1"})
    assert not std.is_dailytask_event({"source": "aws.events"})
    assert not std.is_dailytask_event(None)
