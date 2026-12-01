"""HearthForge tools: dev workspaces, projects and developers."""

from fastmcp import FastMCP

from forge_mcp.tools.utils import flags, fmt, run_forge


def register_tools(mcp: FastMCP) -> None:
    """Register HearthForge tools."""

    def hf(*args: str, **kw) -> str:
        return fmt(run_forge("hearthforge", *args, **kw))

    @mcp.tool
    def hearthforge_add_project(
        id: str,
        repo: str,
        branch: str = "main",
        stack: str = "node",
        port: int | None = None,
        domain: str = "",
        cpus: str = "1.0",
        memory: str = "512m",
    ) -> str:
        """Register a project that developers get workspaces for.

        id: project slug.
        repo: git repository URL.
        branch: default branch.
        stack: node, python or mixed.
        port: frontend dev server port.
        domain: preview domain override.
        cpus: CPU limit per workspace.
        memory: memory limit per workspace, e.g. 512m, 2g."""
        return hf(
            "add-project",
            *flags(id=id, repo=repo, branch=branch, stack=stack, port=port, domain=domain, cpus=cpus, memory=memory),
        )

    @mcp.tool
    def hearthforge_add_dev(dev: str, pubkey: str, project: str, ide: str = "vscode", recreate: bool = False) -> str:
        """Give a developer an SSH dev workspace on a project. Can take minutes
        (container build).

        dev: developer ID.
        pubkey: the developer's SSH public key string.
        project: project ID.
        ide: vscode, jetbrains or both.
        recreate: tear down and recreate an existing workspace."""
        return hf("add-dev", *flags(dev=dev, pubkey=pubkey, project=project, ide=ide, recreate=recreate), timeout=600)

    @mcp.tool
    def hearthforge_list_devs() -> str:
        """List developers and their workspaces."""
        return hf("list-devs")

    @mcp.tool
    def hearthforge_delete_dev(dev: str, project: str = "", all_projects: bool = False, purge: bool = False) -> str:
        """Remove a developer's access. Destructive: only call when the user asked.

        dev: developer ID.
        project: remove from this project only.
        all_projects: remove from every project (use instead of project).
        purge: also delete workspace data."""
        purge_flags = flags(purge_all=purge) if all_projects else flags(purge=purge)
        return hf("delete-dev", *flags(dev=dev, project=project, all_projects=all_projects), *purge_flags, "--yes")
