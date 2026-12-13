"""Tests for the B2 MCP server wrapping the cost-tag check."""
import asyncio
import json

import pytest

from mcp_server.server import check_plan, mcp


def test_mcp_server_exposes_only_check_plan_tool():
    tools = asyncio.run(mcp.list_tools())
    assert [t.name for t in tools] == ["check_plan"]


def test_mcp_check_plan_returns_missing_addresses():
    result = asyncio.run(mcp.call_tool("check_plan", {"plan_path": "fixtures/plan.json"}))
    payload = getattr(result, "structured_content", None) or json.loads(result.content[0].text)

    assert payload["passed"] is False
    assert payload["missing_addresses"] == [
        "aws_s3_bucket.listing_media",
        "aws_lambda_function.mls_feed_sync",
        "aws_s3_bucket.scratch",
    ]
    assert isinstance(payload["idempotency_key"], str) and len(payload["idempotency_key"]) == 64


def test_mcp_check_plan_rejects_path_traversal():
    with pytest.raises(ValueError, match="Access denied"):
        check_plan("../outside.json")
