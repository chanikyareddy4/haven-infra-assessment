# Design Notes

## B2 — idempotency key

State exactly what key your `cost_tag_check.py` uses to decide a plan has already been
checked/reported on. Use the word "idempotency" in your explanation.

The idempotency key used by `scripts/cost_tag_check.py` (`compute_plan_idempotency_key`) is the **SHA-256 digest of the canonicalized parsed JSON plan** (`json.dumps(plan, sort_keys=True, separators=(",", ":"))`). Because `check_plan()` is a pure, stateless function of the parsed plan (it does not write to an append-only log, cache, or external store), re-running it against an unchanged plan produces the exact same idempotency key, identical stdout, and the same exit code with no duplicate output or flipped pass/fail result.

## B3 — MCP wrapper

Which MCP transport did you use, and why? What can your tool access, and how did you limit
that? What input does it read that you don't control, and how do you handle it?

- **Transport**: `stdio` (`mcp.run(transport="stdio")`). It runs locally as a subprocess spawned by the MCP client, avoiding any listening network port, firewall exposure, or HTTP authentication surface.
- **Tool access & limits**: The server exposes a single read-only tool (`check_plan`) and never executes `terraform`, spawns subprocesses, writes files, or calls AWS. File reads are confined to `.json` files inside `HAVEN_PLAN_ROOT` (defaulting to the repository root) by resolving symlinks (`Path.resolve()`) and enforcing `is_relative_to(root)`, `is_file()`, `.suffix == ".json"`, and a `10 MiB` (`MAX_PLAN_BYTES`) size cap.
- **Untrusted input & handling**: Both `plan_path` (from the caller) and the Terraform plan JSON file contents (which may come from untrusted PRs or external CI runs) are untrusted. `plan_path` is validated against path traversal and size limits before reading; the file is parsed strictly with `json.loads` (never `eval` or `pickle`), verified to be a JSON object (`dict`), and inspected defensively via `find_missing_landlord_tags()`.

## Any other decision with a non-obvious alternative

- **Scoped Kubernetes RBAC (`k8s/rbac.yaml`)**: Instead of granting `photo-api` read access to all ConfigMaps in the `haven` namespace (or binding a ClusterRole), the `Role` restricts `verbs: ["get"]` to `resourceNames: ["haven-config"]` only, following least privilege.
- **Shared core logic between CLI and MCP server**: Rather than shelling out to `scripts/cost_tag_check.py` from `mcp_server/server.py` and parsing stdout, `find_missing_landlord_tags()` and `compute_plan_idempotency_key()` are exposed as pure functions imported by both the CLI and the MCP tool.
