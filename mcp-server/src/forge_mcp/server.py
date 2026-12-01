"""Forge MCP server entry point: streamable HTTP on port 8008 (stdio with --stdio)."""

import os
import subprocess
import sys

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from forge_mcp.tools import core, fluxforge, hearthforge, meta, penforge, smeltforge, sparkforge, watchforge

SERVER_INSTRUCTIONS = """\
Forge MCP Server: manage your self-hosted infrastructure suite from Claude.

Forge is a suite of composable modules installed via a single CLI. This server
wraps the forge CLI so you can deploy apps, manage secrets, monitor services,
configure notifications, and run security scans without leaving your AI assistant.

IMPORTANT: Call forge_status() at the start of every session. It tells you which
modules are installed and running. Do not call module-specific tools (smeltforge_*,
watchforge_*, etc.) until you know the module is installed -- uninstalled modules
return a clear error but it wastes a round-trip.

Modules and their tools:
- Core (forge_*): module management, secrets, config, logs
- SmeltForge (smeltforge_*): deploy apps, manage CI/CD webhooks, rollback
- WatchForge (watchforge_*): uptime monitors, incident tracking, status page
- SparkForge (sparkforge_*): notification channels (Gotify, email, webhook)
- FluxForge (fluxforge_*): WireGuard mesh networking across multiple VPS nodes
- HearthForge (hearthforge_*): SSH dev workspaces for developers
- PenForge (penforge_*): automated security scanning (Nuclei, Nmap, testssl, Trivy)

Typical workflow:
1. forge_status() -- see what's installed and running
2. forge_install('smeltforge') then forge_start('smeltforge') -- install and start a module if needed
3. smeltforge_add(...) -- register your first app
4. smeltforge_deploy(...) -- deploy it

If FluxForge is installed across multiple VPS nodes: pass sync=True to forge_secrets_set
to replicate secrets to all mesh nodes. Without sync=True, secrets only land on the local node.

PenForge scans are long-running. Use penforge_scan_start() which returns a scan_id
immediately, then penforge_scan_status(scan_id) to poll for results.

Call get_instructions() to re-read these instructions after context compaction.
Call refresh_tools() after the server image is rebuilt with new tools -- this tells
Claude Code to refresh its tool list without needing a manual /mcp reconnect.
"""


def forge_version() -> str:
    """Return `forge --version` output, or exit the process: the server is useless without forge."""
    try:
        out = subprocess.run(["forge", "--version"], capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError) as e:
        print(f"FATAL: forge CLI not found: {e}", file=sys.stderr)
        sys.exit(1)
    return out.stdout.strip()


mcp = FastMCP("forge", instructions=SERVER_INSTRUCTIONS)
for module in (core, smeltforge, watchforge, sparkforge, fluxforge, hearthforge, penforge):
    module.register_tools(mcp)
meta.register_tools(mcp, SERVER_INSTRUCTIONS)

FORGE_VERSION = ""


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "forge": FORGE_VERSION})


def main() -> None:
    global FORGE_VERSION
    FORGE_VERSION = forge_version()
    if "--stdio" in sys.argv:
        mcp.run()
        return
    mcp.run(
        transport="http",
        host=os.environ.get("FORGE_MCP_HOST", "127.0.0.1"),
        port=int(os.environ.get("FORGE_MCP_PORT", "8008")),
        # Reject any Host header other than localhost names (plus FORGE_MCP_ALLOWED_HOSTS): blocks DNS rebinding.
        host_origin_protection=True,
        allowed_hosts=[h for h in os.environ.get("FORGE_MCP_ALLOWED_HOSTS", "").split(",") if h],
    )


if __name__ == "__main__":
    main()
