"""
B2, part 2 — implement the cost-tagging check.

Read fixtures/plan.json for the shape of a `terraform show -json` plan: a `resource_changes`
list, where each entry has a `type`, an `address`, and `change.after`.

Implement check_plan() so it:
  - Looks at every resource whose `change.actions` includes "create" or "update". A replace
    shows up as ["delete", "create"], so it counts. Skip everything else: "no-op", "read" and
    a pure "delete".
  - Only checks resources that can carry tags. An entry is taggable when `change.after` has a
    `tags` key (its value may be null or {}). An entry with no `tags` key, such as a lifecycle
    configuration, is not taggable and must not be flagged.
  - Reads a resource's effective tags from `tags_all` when that key is present, and from `tags`
    otherwise (provider default_tags only show up in `tags_all`).
  - Fails (returns a non-zero exit code) if the effective tags are missing `landlord_account_id`
    or it is blank. That tag identifies the real billing unit, per README.md's domain model —
    not whatever tag the resource happens to already carry.
  - Is idempotent: running this twice against the same plan file produces the same result,
    with no duplicate output and no flipped pass/fail.
  - Prints which specific resource address(es) are missing the tag.

Run manually: python scripts/cost_tag_check.py fixtures/plan.json
"""
import hashlib
import json
import sys
from typing import Any

REQUIRED_TAG = "landlord_account_id"
CHECKED_ACTIONS = {"create", "update"}


def compute_plan_idempotency_key(plan: dict[str, Any]) -> str:
    """Return a deterministic SHA-256 key for the parsed Terraform plan."""
    canonical = json.dumps(plan, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def find_missing_landlord_tags(plan: dict[str, Any]) -> list[str]:
    """
    Return the resource addresses in `plan` that are taggable, have a create/update action,
    and are missing a non-blank `landlord_account_id` effective tag.
    """
    missing: list[str] = []
    for entry in plan.get("resource_changes") or []:
        change = entry.get("change") or {}
        actions = set(change.get("actions") or [])
        if not (actions & CHECKED_ACTIONS):
            continue

        after = change.get("after")
        if not isinstance(after, dict) or "tags" not in after:
            continue

        if "tags_all" in after and after["tags_all"] is not None:
            effective_tags = after["tags_all"]
        else:
            effective_tags = after.get("tags")

        if not isinstance(effective_tags, dict):
            effective_tags = {}

        value = effective_tags.get(REQUIRED_TAG)
        if not isinstance(value, str) or not value.strip():
            address = entry.get("address")
            if address:
                missing.append(address)

    return missing


def check_plan(plan_path: str) -> int:
    """
    Returns an exit code: 0 if every taggable resource being created/changed has a non-blank
    `landlord_account_id`, non-zero otherwise.
    """
    with open(plan_path, encoding="utf-8") as f:
        plan = json.load(f)

    _idempotency_key = compute_plan_idempotency_key(plan)
    missing = find_missing_landlord_tags(plan)
    if missing:
        for address in missing:
            print(f"Missing required tag '{REQUIRED_TAG}': {address}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(check_plan(sys.argv[1]))
