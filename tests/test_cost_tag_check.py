"""
Write tests here proving:
  1. Happy path: running the check against fixtures/plan.json flags the resources that are
     missing `landlord_account_id` and passes the rest. Work out the right result for every
     entry in the fixture from the rules in scripts/cost_tag_check.py.
  2. Idempotency: running the check twice against the same plan file produces the same
     result both times, with no duplicated output.

Use a test double / your own in-memory plan dict where you don't need a real file on disk —
you don't need to shell out to the real script for every case.
"""
import json
from pathlib import Path

from scripts.cost_tag_check import (
    check_plan,
    compute_plan_idempotency_key,
    find_missing_landlord_tags,
)

FIXTURE_PATH = str(Path(__file__).resolve().parent.parent / "fixtures" / "plan.json")


def test_fixture_plan_flags_expected_resources(capsys):
    exit_code = check_plan(FIXTURE_PATH)
    out = capsys.readouterr().out

    assert exit_code != 0
    lines = [line for line in out.strip().splitlines() if line]
    assert len(lines) == 3
    assert "aws_s3_bucket.listing_media" in out
    assert "aws_lambda_function.mls_feed_sync" in out
    assert "aws_s3_bucket.scratch" in out

    # Passing, non-taggable, delete, and no-op resources must not be flagged
    for ok_addr in [
        "aws_s3_bucket.landlord_media[0]",
        "aws_lambda_function.screening_report_export",
        "aws_s3_bucket_lifecycle_configuration.listing_media_archive",
        "aws_lambda_function.report_worker",
        "aws_s3_bucket.audit_logs",
        "aws_lambda_function.legacy_exporter",
        "aws_lambda_function.notifier",
    ]:
        assert ok_addr not in out


def test_check_plan_is_idempotent(capsys):
    code_1 = check_plan(FIXTURE_PATH)
    out_1 = capsys.readouterr().out

    code_2 = check_plan(FIXTURE_PATH)
    out_2 = capsys.readouterr().out

    assert code_1 == code_2
    assert out_1 == out_2


def test_generic_parsing_with_in_memory_and_temp_plan(tmp_path):
    plan = {
        "format_version": "1.2",
        "resource_changes": [
            {
                "address": "aws_db_instance.primary",
                "type": "aws_db_instance",
                "change": {
                    "actions": ["create"],
                    "after": {"tags": {"landlord_account_id": "   "}},
                },
            },
            {
                "address": "aws_sqs_queue.jobs",
                "type": "aws_sqs_queue",
                "change": {
                    "actions": ["read"],
                    "after": {"tags": {}},
                },
            },
            {
                "address": "aws_sns_topic.alerts",
                "type": "aws_sns_topic",
                "change": {
                    "actions": ["update"],
                    "after": {
                        "tags": {},
                        "tags_all": {"landlord_account_id": "la-009"},
                    },
                },
            },
        ],
    }

    assert find_missing_landlord_tags(plan) == ["aws_db_instance.primary"]
    assert compute_plan_idempotency_key(plan) == compute_plan_idempotency_key(plan)

    # Now fix the missing tag in a temp file and verify exit code 0
    plan["resource_changes"][0]["change"]["after"]["tags"]["landlord_account_id"] = "la-009"
    plan_file = tmp_path / "modified_plan.json"
    plan_file.write_text(json.dumps(plan), encoding="utf-8")

    assert check_plan(str(plan_file)) == 0
