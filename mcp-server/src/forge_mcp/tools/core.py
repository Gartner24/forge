"""Core module tools: module management, secrets, config and logs."""

from fastmcp import FastMCP

from forge_mcp.tools.utils import flags, fmt, run_forge


def register_tools(mcp: FastMCP) -> None:
    """Register Forge Core tools."""

    @mcp.tool
    def forge_status() -> str:
        """Return the name, version, and status (running/stopped/error) of every
        installed Forge module. Call this first to see what modules are available
        before issuing module-specific commands."""
        return fmt(run_forge("status"))

    @mcp.tool
    def forge_init(domain: str) -> str:
        """Initialise Forge on this server. Safe to run again: reports current
        state if already initialised.

        domain: base domain for dev environments, e.g. example.com."""
        return fmt(run_forge("init", "--domain", domain))

    @mcp.tool
    def forge_install(module: str, node: str = "") -> str:
        """Install a Forge module on this server.

        module: one of smeltforge, fluxforge, watchforge, sparkforge,
                hearthforge, penforge.
        node: optional FluxForge mesh IP to install on a remote node.

        Registers the module with Forge Core. It does not start the module:
        call forge_start(module) after installing."""
        return fmt(run_forge("install", module, *flags(node=node), timeout=300))

    @mcp.tool
    def forge_uninstall(module: str) -> str:
        """Uninstall a Forge module. Destructive: only call when the user asked
        to remove this module. Module data is kept.

        module: the module name to remove (e.g. watchforge)."""
        return fmt(run_forge("uninstall", module, "--yes"))

    @mcp.tool
    def forge_update(module: str) -> str:
        """Update a Forge module to the latest version.

        module: the module name to update."""
        return fmt(run_forge("update", module, timeout=300))

    @mcp.tool
    def forge_start(module: str) -> str:
        """Start an installed Forge module.

        module: the module name to start."""
        return fmt(run_forge("start", module))

    @mcp.tool
    def forge_stop(module: str) -> str:
        """Stop a running Forge module.

        module: the module name to stop."""
        return fmt(run_forge("stop", module))

    @mcp.tool
    def forge_logs(module: str, lines: int = 100, since: str = "") -> str:
        """Return recent log lines for a module. Returns up to 500 lines. Use
        `since` (e.g. '1h', '30m') to narrow output.

        module: the module name.
        lines: number of lines, clamped to 1..500.
        since: optional duration window."""
        lines = min(max(lines, 1), 500)
        return fmt(run_forge("logs", module, "--lines", str(lines), *flags(since=since)))

    @mcp.tool
    def forge_config_show() -> str:
        """Show the full Forge configuration."""
        return fmt(run_forge("config", "show"))

    @mcp.tool
    def forge_config_get(key: str) -> str:
        """Read one Forge configuration value.

        key: config key, e.g. forge.domain."""
        return fmt(run_forge("config", "get", key))

    @mcp.tool
    def forge_config_set(key: str, value: str) -> str:
        """Set one Forge configuration value.

        key: config key, e.g. forge.domain.
        value: the new value."""
        return fmt(run_forge("config", "set", key, value))

    @mcp.tool
    def forge_secrets_set(key: str, value: str, sync: bool = False) -> str:
        """Store an encrypted secret. The value is age-encrypted before writing
        to disk, never stored as plaintext.

        key: dot-namespaced key, e.g. smeltforge.myapp.DATABASE_URL
        value: the secret value to encrypt and store.
        sync: True replicates the secret to all FluxForge mesh nodes."""
        return fmt(run_forge("secrets", "set", key, value, *flags(sync=sync), secrets=(value,)))

    @mcp.tool
    def forge_secrets_get(key: str) -> str:
        """Retrieve and decrypt a secret by key.

        key: the secret key to retrieve, e.g. smeltforge.myapp.DATABASE_URL."""
        return fmt(run_forge("secrets", "get", key))

    @mcp.tool
    def forge_secrets_list(prefix: str = "") -> str:
        """List stored secret key names. Values are never displayed, only key
        names. Use forge_secrets_get to retrieve a value.

        prefix: optional key prefix filter, e.g. smeltforge.myapp."""
        return fmt(run_forge("secrets", "list", *flags(prefix=prefix)))

    @mcp.tool
    def forge_secrets_delete(key: str) -> str:
        """Delete a secret by key. Destructive: only call when the user asked.

        key: the secret key to delete."""
        return fmt(run_forge("secrets", "delete", key, "--yes"))
