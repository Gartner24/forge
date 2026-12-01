"""Meta tools: server instructions and tool list refresh."""

from fastmcp import Context, FastMCP
from mcp.types import ToolListChangedNotification


def register_tools(mcp: FastMCP, instructions: str) -> None:
    """Register meta tools (no forge CLI calls)."""

    @mcp.tool
    def get_instructions() -> str:
        """Return the Forge MCP server instructions. Call after context
        compaction to re-read how to use these tools."""
        return instructions

    @mcp.tool
    async def refresh_tools(ctx: Context) -> str:
        """Call after the MCP server image is rebuilt with new tools. Not needed
        after a normal server restart: Claude Code reconnects automatically.
        Sends ToolListChangedNotification so Claude Code picks up new or changed
        tools without a manual /mcp reconnect."""
        await ctx.send_notification(ToolListChangedNotification())
        return "Tool list change notification sent."
