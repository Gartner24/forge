"""SparkForge tools: notification channels, sending, alerts."""

from fastmcp import FastMCP

from forge_mcp.tools.utils import flags, fmt, run_forge


def register_tools(mcp: FastMCP) -> None:
    """Register SparkForge tools."""

    def sp(*args: str, **kw) -> str:
        return fmt(run_forge("sparkforge", *args, **kw))

    @mcp.tool
    def sparkforge_channel_list() -> str:
        """List notification channels."""
        return sp("channel", "list")

    @mcp.tool
    def sparkforge_channel_add(
        type: str,
        name: str,
        priority_min: str = "low",
        url: str = "",
        token: str = "",
        smtp_host: str = "",
        smtp_port: int | None = None,
        smtp_user: str = "",
        smtp_password: str = "",
        to: str = "",
    ) -> str:
        """Add a notification channel.

        type: gotify, email or webhook.
        name: channel name.
        priority_min: lowest priority delivered: low, medium, high, critical.
        url: gotify server or webhook endpoint.
        token: gotify app token.
        smtp_host, smtp_port, smtp_user, smtp_password, to: email settings."""
        return sp(
            "channel", "add",
            *flags(
                type=type, name=name, priority_min=priority_min, url=url, token=token,
                smtp_host=smtp_host, smtp_port=smtp_port, smtp_user=smtp_user,
                smtp_password=smtp_password, to=to,
            ),
            secrets=(url, token, smtp_password),  # webhook URLs often embed a token
        )

    @mcp.tool
    def sparkforge_channel_delete(id: str) -> str:
        """Delete a notification channel. Destructive: only call when the user asked.

        id: channel ID."""
        return sp("channel", "delete", id, "--yes")

    @mcp.tool
    def sparkforge_send(title: str, message: str = "", priority: str = "medium", channel: str = "") -> str:
        """Send a notification through the configured channels.

        title: notification title.
        message: notification body.
        priority: low, medium, high or critical.
        channel: optional channel ID to send to only that channel."""
        return sp("send", *flags(title=title, message=message, priority=priority, channel=channel, source="forge-mcp"))

    @mcp.tool
    def sparkforge_alerts_list(priority: str = "") -> str:
        """List active alerts.

        priority: optional minimum priority filter."""
        return sp("alerts", "list", *flags(priority=priority))

    @mcp.tool
    def sparkforge_alerts_acknowledge(id: str = "", all: bool = False) -> str:
        """Acknowledge one alert, or all active alerts.

        id: alert ID (omit when all=True).
        all: acknowledge every active alert."""
        return sp("alerts", "acknowledge", *([id] if id else []), *flags(all=all))

    @mcp.tool
    def sparkforge_logs(since: str = "") -> str:
        """Show the notification delivery log.

        since: optional window, e.g. 1h, 24h, 7d."""
        return sp("logs", *flags(since=since))
