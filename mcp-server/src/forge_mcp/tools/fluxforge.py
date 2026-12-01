"""FluxForge tools: WireGuard mesh status, nodes and join tokens."""

from fastmcp import FastMCP

from forge_mcp.tools.utils import fmt, run_forge


def register_tools(mcp: FastMCP) -> None:
    """Register FluxForge tools."""

    def ff(*args: str, **kw) -> str:
        return fmt(run_forge("fluxforge", *args, **kw))

    @mcp.tool
    def fluxforge_status() -> str:
        """Show this node's mesh status: role, mesh IP, peers."""
        return ff("status")

    @mcp.tool
    def fluxforge_nodes() -> str:
        """List every node in the mesh."""
        return ff("nodes")

    @mcp.tool
    def fluxforge_token_create() -> str:
        """Create a one-time join token for adding a new node to the mesh."""
        return ff("token", "create")

    @mcp.tool
    def fluxforge_token_list() -> str:
        """List join tokens."""
        return ff("token", "list")

    @mcp.tool
    def fluxforge_token_revoke(token: str) -> str:
        """Revoke an unused join token.

        token: the token to revoke."""
        return ff("token", "revoke", token, secrets=(token,))

    @mcp.tool
    def fluxforge_ping(node: str) -> str:
        """Ping a mesh node over WireGuard.

        node: node ID or mesh IP."""
        return ff("ping", node)
