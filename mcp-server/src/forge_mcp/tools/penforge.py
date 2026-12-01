"""PenForge tools: scan targets, async scans, findings, reports."""

from fastmcp import FastMCP

from forge_mcp.tools.utils import flags, fmt, run_forge


def register_tools(mcp: FastMCP) -> None:
    """Register PenForge tools."""

    def pf(*args: str) -> str:
        return fmt(run_forge("penforge", *args))

    @mcp.tool
    def penforge_targets() -> str:
        """List scan targets."""
        return pf("list")

    @mcp.tool
    def penforge_add_target(target: str, name: str, scope: str = "", engines: str = "", cron: str = "") -> str:
        """Register a scan target. Only add targets the user owns or is
        authorised to test.

        target: target URL.
        name: target name/ID.
        scope: comma-separated domains and IPs in scope.
        engines: comma-separated engines (default: all).
        cron: optional schedule, e.g. '0 2 * * *'."""
        return pf("add", *flags(target=target, name=name, scope=scope, engines=engines, cron=cron))

    @mcp.tool
    def penforge_scan_start(target: str, engine: str = "") -> str:
        """Start a scan in the background and return its scan_id immediately.
        Poll with penforge_scan_status(scan_id).

        target: target ID.
        engine: optional single engine to run."""
        return pf("scan", "--async", *flags(target=target, engine=engine))

    @mcp.tool
    def penforge_scan_status(scan_id: str) -> str:
        """Show a scan's state and results.

        scan_id: the ID returned by penforge_scan_start."""
        return pf("scans", "show", scan_id)

    @mcp.tool
    def penforge_scans(target: str = "") -> str:
        """List scans.

        target: optional target ID filter."""
        return pf("scans", "list", *flags(target=target))

    @mcp.tool
    def penforge_findings(target: str = "", severity: str = "", state: str = "") -> str:
        """List findings.

        target: optional target ID filter.
        severity: critical, high, medium, low or info.
        state: new, acknowledged, accepted, fixed or verified."""
        return pf("findings", *flags(target=target, severity=severity, state=state))

    @mcp.tool
    def penforge_report(target: str, scan: str = "") -> str:
        """Build a report for a target.

        target: target ID.
        scan: optional scan ID (default: latest)."""
        return pf("report", *flags(target=target, scan=scan))
