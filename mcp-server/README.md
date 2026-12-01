# Forge MCP server

A FastMCP server that wraps the `forge` CLI so an AI agent (Claude Code, etc.) can run Forge.
Every tool calls `forge <args> --output json` as a subprocess. Linux VPS only.

## Run it

Install the `forge` CLI on the host first (`install.sh` in the repo root), then:

```bash
cd mcp-server
docker compose up -d
curl http://127.0.0.1:8008/health   # {"status": "ok", "forge": "<forge --version>"}
```

The server exits at startup with `FATAL: forge CLI not found` when the CLI is missing; Docker
restarts it. Paths can be changed with `FORGE_BIN` (default `/usr/local/bin/forge`) and
`FORGE_HOME` (default `~/.forge`).

Without Docker: `uv run forge-mcp` (HTTP on `127.0.0.1:8008`) or `uv run forge-mcp --stdio`.

## Connect Claude Code

```bash
claude mcp add --transport http forge http://127.0.0.1:8008/mcp
```

or copy `.mcp.json` from this folder into your project.

## Security

- There is no auth on the MCP endpoint. It binds `127.0.0.1`; keep port 8008 firewalled to
  localhost (iptables and ufw examples are in `docker-compose.yml`).
- Requests whose `Host` header is not `127.0.0.1`, `localhost` or `::1` get HTTP 421, so a web
  page cannot reach the server through DNS rebinding. Add other names with
  `FORGE_MCP_ALLOWED_HOSTS` (comma separated).
- The audit log is created with mode 0600. Webhook URLs, tokens and SMTP passwords are redacted.
- Every tool call is appended to `~/.forge/mcp-audit.log` as one JSON line
  (`ts`, `tool`, `args`, `exit`, `duration_ms`). Secret values, env values, tokens and
  passwords are written as `<redacted>`.

## Warning: Docker userns-remap

`network_mode: host` does not work when the Docker daemon has `userns-remap` enabled: the
container fails with "cannot share the host's network namespace when user namespaces are
enabled". `docker-compose.yml` sets `userns_mode: host` so this one container opts out of the
remap. If your policy forbids that, run the server without Docker (`uv run forge-mcp`).

## Tools

`forge_*` (core), `smeltforge_*`, `watchforge_*`, `sparkforge_*`, `fluxforge_*`,
`hearthforge_*`, `penforge_*`, plus `get_instructions` and `refresh_tools`. Call
`forge_status()` first. SparkForge tools call `forge sparkforge ...`.

## Tests

```bash
uv run --group dev pytest
```
