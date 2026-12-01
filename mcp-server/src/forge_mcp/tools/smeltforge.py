"""SmeltForge tools: app deploys, rollback, env vars, webhooks."""

from fastmcp import FastMCP

from forge_mcp.tools.utils import flags, fmt, run_forge


def register_tools(mcp: FastMCP) -> None:
    """Register SmeltForge tools."""

    def sf(*args: str, **kw) -> str:
        return fmt(run_forge("smeltforge", *args, **kw))

    @mcp.tool
    def smeltforge_list() -> str:
        """List every project registered with SmeltForge."""
        return sf("list")

    @mcp.tool
    def smeltforge_status(project: str = "") -> str:
        """Show deployment status for all projects, or one project.

        project: optional project ID."""
        return sf("status", *flags(project=project))

    @mcp.tool
    def smeltforge_add(
        project: str,
        source: str,
        domain: str,
        port: int,
        repo: str = "",
        branch: str = "main",
        image: str = "",
        path: str = "",
        strategy: str = "stop-start",
        watch: bool = False,
    ) -> str:
        """Register a project for deployment.

        project: project ID (slug).
        source: git, registry or local.
        domain: public domain the app is served on.
        port: container port the app listens on.
        repo: git repo URL (source=git).
        branch: git branch (source=git).
        image: docker image (source=registry).
        path: local path (source=local).
        strategy: stop-start or blue-green.
        watch: also register a WatchForge monitor."""
        return sf(
            "add",
            *flags(
                project=project, source=source, domain=domain, port=port, repo=repo,
                branch=branch, image=image, path=path, strategy=strategy, watch=watch,
            ),
        )

    @mcp.tool
    def smeltforge_deploy(project: str, node: str = "") -> str:
        """Build and deploy a project. Can take several minutes.

        project: project ID.
        node: optional FluxForge mesh IP to deploy on."""
        return sf("deploy", *flags(project=project, node=node), timeout=600)

    @mcp.tool
    def smeltforge_rollback(project: str) -> str:
        """Roll a project back to its previous image.

        project: project ID."""
        return sf("rollback", "--project", project, timeout=300)

    @mcp.tool
    def smeltforge_logs(project: str, lines: int = 100, since: str = "") -> str:
        """Return recent container log lines for a project (up to 500).

        project: project ID.
        lines: number of lines, clamped to 1..500.
        since: optional duration window, e.g. 1h."""
        lines = min(max(lines, 1), 500)
        return sf("logs", "--project", project, "--lines", str(lines), *flags(since=since))

    @mcp.tool
    def smeltforge_env_set(project: str, key: str, value: str) -> str:
        """Set an environment variable for a project (stored encrypted).

        project: project ID.
        key: variable name, e.g. DATABASE_URL.
        value: variable value."""
        return sf("env", "set", project, key, value, secrets=(value,))

    @mcp.tool
    def smeltforge_env_get(project: str, key: str) -> str:
        """Read one environment variable of a project.

        project: project ID.
        key: variable name."""
        return sf("env", "get", project, key)

    @mcp.tool
    def smeltforge_env_list(project: str) -> str:
        """List the environment variable names of a project.

        project: project ID."""
        return sf("env", "list", project)

    @mcp.tool
    def smeltforge_env_unset(project: str, key: str) -> str:
        """Remove an environment variable from a project.

        project: project ID.
        key: variable name."""
        return sf("env", "unset", project, key)

    @mcp.tool
    def smeltforge_webhook_show(project: str) -> str:
        """Show the CI/CD webhook URL and secret for a project.

        project: project ID."""
        return sf("webhook", "show", project)

    @mcp.tool
    def smeltforge_delete(project: str) -> str:
        """Remove a project from SmeltForge. Destructive: only call when the
        user asked.

        project: project ID."""
        return sf("delete", "--project", project, "--yes")
