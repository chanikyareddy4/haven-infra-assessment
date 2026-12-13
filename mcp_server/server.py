"""
B2 — MCP wrapper around scripts/cost_tag_check.py using the official MCP Python SDK.

Exposes a single read-only tool, `check_plan`, over stdio transport.
"""
import json
import os
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from scripts.cost_tag_check import (
    compute_plan_idempotency_key,
    find_missing_landlord_tags,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
MAX_PLAN_BYTES = 10 * 1024 * 1024  # 10 MiB

mcp = MCPServer("haven-cost-tag-checker")


def _resolve_allowed_plan_path(plan_path: str, allowed_root: Path | None = None) -> Path:
    """Resolve `plan_path` and ensure it is a .json file inside `allowed_root`."""
    if not isinstance(plan_path, str) or not plan_path.strip():
        raise ValueError("plan_path must be a non-empty string")

    root = (allowed_root or Path(os.environ.get("HAVEN_PLAN_ROOT", REPO_ROOT))).resolve()
    candidate = Path(plan_path)
    if not candidate.is_absolute():
        candidate = root / candidate
    resolved = candidate.resolve()

    if not resolved.is_relative_to(root):
        raise ValueError(f"Access denied: path must stay within {root}")
    if resolved.suffix.lower() != ".json":
        raise ValueError("Only .json plan files are supported")
    if not resolved.is_file():
        raise FileNotFoundError(f"Plan file not found: {plan_path}")
    if resolved.stat().st_size > MAX_PLAN_BYTES:
        raise ValueError(f"Plan file exceeds {MAX_PLAN_BYTES} byte limit")

    return resolved


@mcp.tool()
def check_plan(plan_path: str) -> dict[str, Any]:
    """
    Check a Terraform `show -json` plan file for taggable resources missing `landlord_account_id`.

    Args:
        plan_path: Path to the Terraform JSON plan file (relative to repo root or inside allowed root).

    Returns:
        Dictionary with `passed` (bool), `missing_addresses` (list[str]), and `idempotency_key` (str).
    """
    resolved = _resolve_allowed_plan_path(plan_path)
    raw = resolved.read_text(encoding="utf-8")
    plan = json.loads(raw)
    if not isinstance(plan, dict):
        raise ValueError("Terraform plan JSON must be an object")

    missing = find_missing_landlord_tags(plan)
    return {
        "passed": len(missing) == 0,
        "missing_addresses": missing,
        "idempotency_key": compute_plan_idempotency_key(plan),
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
