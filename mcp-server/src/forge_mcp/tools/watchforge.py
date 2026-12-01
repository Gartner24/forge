"""WatchForge tools: uptime monitors and incidents."""

from fastmcp import FastMCP

from forge_mcp.tools.utils import flags, fmt, run_forge


def register_tools(mcp: FastMCP) -> None:
    """Register WatchForge tools."""

    def wf(*args: str) -> str:
        return fmt(run_forge("watchforge", *args))

    @mcp.tool
    def watchforge_list() -> str:
        """List every monitor."""
        return wf("list")

    @mcp.tool
    def watchforge_status(monitor: str = "") -> str:
        """Show current up/down status of all monitors, or one.

        monitor: optional monitor ID."""
        return wf("status", *flags(monitor=monitor))

    @mcp.tool
    def watchforge_add(
        type: str,
        name: str,
        target: str = "",
        interval: int = 60,
        public: bool = False,
        expected_status: int | None = None,
        contains: str = "",
        timeout: int | None = None,
        threshold: int | None = None,
        grace: int | None = None,
    ) -> str:
        """Add a monitor.

        type: http, tcp, docker, ssl or heartbeat.
        name: monitor name.
        target: URL, host:port or container name (not needed for heartbeat).
        interval: check interval in seconds.
        public: show on the public status page.
        expected_status: expected HTTP status (http only, default 200).
        contains: response body must contain this string (http only).
        timeout: request timeout in seconds.
        threshold: consecutive failures before a DOWN alert.
        grace: heartbeat grace period in seconds."""
        return wf(
            "add",
            *flags(
                type=type, name=name, target=target, interval=interval, public=public,
                expected_status=expected_status, contains=contains, timeout=timeout,
                threshold=threshold, grace=grace,
            ),
        )

    @mcp.tool
    def watchforge_pause(monitor: str) -> str:
        """Pause checks for a monitor.

        monitor: monitor ID."""
        return wf("pause", "--monitor", monitor)

    @mcp.tool
    def watchforge_resume(monitor: str) -> str:
        """Resume checks for a paused monitor.

        monitor: monitor ID."""
        return wf("resume", "--monitor", monitor)

    @mcp.tool
    def watchforge_delete(monitor: str) -> str:
        """Delete a monitor. Destructive: only call when the user asked.

        monitor: monitor ID."""
        return wf("delete", "--monitor", monitor, "--yes")

    @mcp.tool
    def watchforge_incidents(monitor: str = "", since: str = "") -> str:
        """List incidents (downtime periods).

        monitor: optional monitor ID filter.
        since: optional window, e.g. 24h or 7d."""
        return wf("incidents", *flags(monitor=monitor, since=since))

    @mcp.tool
    def watchforge_heartbeat_url(monitor: str) -> str:
        """Show the URL a cron job should ping for a heartbeat monitor.

        monitor: monitor ID."""
        return wf("heartbeat-url", "--monitor", monitor)
