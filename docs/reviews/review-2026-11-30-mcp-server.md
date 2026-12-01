# Review, feat/0002-mcp-server, 2026-11-30

**Reviewed by**: fresh reviewer (Sonnet 5.5 session; author model not confirmed)
**Scope**: 24 files (one commit, mostly `mcp-server/`), branch vs main
**Verdict**: Changes requested

## Summary
Adds the FastMCP server: 61 tools (8+2+7+12+4+6+15+7, counted), `/health`, Host-header guard (421), JSONL audit log with secret redaction, Dockerfile and compose. `pytest` passes (38). I checked every tool's flags against the Go CLI. Two destructive tools always fail because they omit `--yes`, and the 7 SparkForge tools need an unmerged branch.

## Major
### Major: `watchforge_delete` never works, `mcp-server/src/forge_mcp/tools/watchforge.py:79`
**Problem**: it runs `forge watchforge delete --monitor X --output json` with no `--yes`. The CLI calls `mustConfirm` (`core/cmd/watchforge.go:556`), which returns an error when `--output json` is set and `--yes` is not (`core/cmd/root.go:114-115`).
**Why it matters**: every call returns "destructive operation requires --yes". The tool is advertised and the agent can never delete a monitor. `forge_uninstall`, `forge_secrets_delete`, `smeltforge_delete` and `sparkforge_channel_delete` all pass `--yes`; this one was missed.
**Suggested fix**: pass `--yes`, as the other delete tools do.

### Major: `hearthforge_delete_dev` never works, `mcp-server/src/forge_mcp/tools/hearthforge.py:66`
**Problem**: same cause. `runHFDeleteDev` calls `mustConfirm` (`core/cmd/hearthforge.go:1253`) and the tool passes no `--yes`.
**Why it matters**: offboarding a developer through MCP always errors. `test_hearthforge_delete_dev_purge_flag` (`tests/test_tools.py:101`) only checks the purge flag, so it stays green.
**Suggested fix**: pass `--yes`, and add the same argv assertion the other delete tools have.

### Major (merge precondition): SparkForge tools need `forge sparkforge`, `mcp-server/src/forge_mcp/tools/sparkforge.py:12`
**Problem**: all 7 tools call `forge sparkforge ...`. On `main` that command does not exist. It is added only by `feat/forge-sparkforge-subcommand` (`core/cmd/sparkforge.go`). Scope row 12 is still "planned".
**Why it matters**: if row 9 merges first, 7 of 61 tools return an unknown-command error, and the row's "every module has its tools" is not true on `main`.
**Suggested fix**: merge `feat/forge-sparkforge-subcommand` first, or hold row 9.

## Minor
### Minor: no test catches CLI contract drift, `mcp-server/tests/test_tools.py:1`
**Problem**: the tests mock `run_forge` and assert argv, so a wrong or missing flag is invisible. Only some tools have an argv test. Neither delete bug above is caught. The `/check verify` run listed in the scope row covered registration and redaction, not calls against the real CLI.
**Why it matters**: the same class of bug can return on any tool.
**Suggested fix**: add one test that runs the destructive tools against a fake `forge` that mimics `mustConfirm` (error unless `--yes` is present).

### Minor: audit entry written only after the call returns, `mcp-server/src/forge_mcp/tools/utils.py:55`
**Problem**: `_audit` runs in `finally` after `subprocess.run`. If the process is killed mid-call (container restart during a 600s `smeltforge_deploy`), no line is written.
**Why it matters**: the call that was in flight is missing from the log. The spec's "every tool call is logged" holds only for calls that finish.
**Suggested fix**: write a start line before the call, or accept and document the gap.

### Minor: healthcheck ignores `FORGE_MCP_PORT`, `mcp-server/Dockerfile:15`
**Problem**: it hardcodes `http://127.0.0.1:8008/health`, while `docker-compose.yml:23` lets `FORGE_MCP_PORT` change the port.
**Why it matters**: with `FORGE_MCP_PORT=9000` the container reports unhealthy although the server is fine.
**Suggested fix**: read the port from the environment in the healthcheck command.

### Minor: DX deliverables from the spec are absent, `docs/specs/0002-mcp-server/index.md:482`
**Problem**: the spec says the DX review added `CHANGELOG.md`, `scripts/forge-mock` and `scripts/mcp-setup.sh`. None are in the diff. The Dockerfile writes a `VERSION` file (`Dockerfile:10`) that nothing reads.
**Why it matters**: the row's "Done when" does not list these, so this is a spec/row mismatch. Either the row or the spec is out of date.
**Suggested fix**: drop them from the spec or add them to scope.

## Known open question (not a finding)
The endpoint has no auth by design for now: 127.0.0.1 bind plus Host check. The container has `docker.sock`, host network and `userns_mode: host`, so anything that reaches port 8008 has effectively root on the host. Whether to add a token is the owner's decision.

## Cut
5 candidate findings cut for lacking a concrete failure scenario: argument values starting with `-` (LLM-supplied, CLI rejects unknown flags), secrets visible in argv (comes from the CLI's own interface), compose `~` expansion (unverified), unpinned `uv:latest` (no failure shown), `forge_config_set` value logged in clear (cannot show that config holds secrets).

## Strengths
- Every flag name and subcommand checked against the Go CLI matched, except the two missing `--yes`.
- Redaction is tested in both unit and real-subprocess tests, and the audit file is created `0600`.
- The real-process server test proves the 421 DNS-rebinding guard and the `sys.exit(1)` startup path.
- `forge_logs` and `smeltforge_logs` clamp `--lines`, so no live-tail hang.

## Test coverage
38 pass. `run_forge`, the redaction and the Host guard are well covered. Tool coverage is argv-only. No test covers watchforge, hearthforge delete, fluxforge or the other penforge tools against CLI behavior.
