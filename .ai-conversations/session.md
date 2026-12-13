# AI Conversation Log — Haven Platform Infrastructure Assessment

## 1. B0 — Debugging `photo-api` on `kind`

**Prompt:**
> Inspect `service/app.py` and the manifests in `k8s/`. Don't modify anything under `service/`. Explain why the `photo-api` pod fails to become Ready on `kind`, propose least-privilege fixes in `k8s/`, and verify with `kubectl describe pod` before and after.

**AI Output (accepted):**
- Identified three root causes:
  1. `k8s/deployment.yaml` probes hit `/health` (404), whereas `service/app.py` serves `/ready` (readiness) and `/healthz` (liveness).
  2. `k8s/service.yaml` set `targetPort: 8081`, whereas the container listens on `8080`.
  3. Missing RBAC: `service/app.py` queries `GET /api/v1/namespaces/{namespace}/configmaps/haven-config` using the `photo-api` ServiceAccount token. Added `k8s/rbac.yaml` with a `Role` scoped strictly to `resourceNames: ["haven-config"]` and `verbs: ["get"]`, plus a `RoleBinding`.
- Verified on `kind` (`haven` cluster): `photo-api` rolled out to `1/1 Running` with `0` restarts and `curl http://127.0.0.1:18080/` returned `{"service": "photo-api", "config": {"max_upload_mb": "25", "region": "us-east-1"}}`.

---

## 2. Pre-B1 — Domain Model & `ASK.md`

**Prompt:**
> Before writing any B1 code, review `README.md`, `app/models.py`, and `app/seed_data.py`. Confirm which field defines the billing and authorization boundary, and draft 5 product owner questions with fail-safe assumptions in `ASK.md`.

**AI Output (accepted):**
- Confirmed `LandlordAccount` (`landlord_account_id`) is the billing and authorization unit (`LandlordAccount -> Property -> Tenant -> ScreeningReport`, with `PropertyManager` scoped to one `LandlordAccount`), rather than `tenant_id` which appears in the fixture.
- Drafted 5 questions and assumptions in `ASK.md` (covering multi-landlord scope, fail-closed missing records, tag format validation, shared resources, and `tags_all` precedence).

---

## 3. B1 — Access Control & Cost-Tagging Check

**Prompt:**
> Implement `can_access_screening_report` in `app/access_control.py` (fail-closed) and `scripts/cost_tag_check.py` per its docstring. Keep the plan parser generic (not tied to `fixtures/plan.json` resource names) and stateless/idempotent using a SHA-256 key over the canonicalized plan. Add unit tests using `conftest.py` fixtures and an in-memory/temp plan.

**AI Output (accepted):**
- Implemented `can_access_screening_report` resolving `ScreeningReport -> Tenant -> Property -> LandlordAccount`.
- Implemented `compute_plan_idempotency_key`, `find_missing_landlord_tags`, and `check_plan` in `scripts/cost_tag_check.py`.
- All 6 B1 tests passed (`tests/test_access_control.py` and `tests/test_cost_tag_check.py`).

---

## 4. B2 — MCP Server Wrapper (Caught & Corrected AI Mistake)

**Prompt:**
> Wrap the cost-tag check in `mcp_server/server.py` using the official MCP Python SDK over `stdio` transport, exposing one read-only `check_plan(plan_path)` tool with path-traversal confinement. Add tests in `tests/test_mcp_server.py`.

**AI Output (initial issue caught):**
- The initial test in `tests/test_mcp_server.py` assumed `mcp.call_tool(...)` returned a subscriptable tuple/list (the `mcp` v1 `FastMCP` pattern):
  ```python
  payload = result[1] if isinstance(result, tuple) else json.loads(result[0].text)
  ```
- Running `python -m pytest -v` failed with:
  `TypeError: 'CallToolResult' object is not subscriptable`

**Correction:**
- Caught that the environment uses `mcp 2.3.0` (`MCPServer`), where `call_tool()` returns a `CallToolResult` object rather than a tuple/list.
- Updated `tests/test_mcp_server.py` to read `result.structured_content` (falling back to `json.loads(result.content[0].text)`), and added `mcp>=2.0.0` to `requirements.txt`.
- Re-ran `python -m pytest -v`: all 9 tests passed.
