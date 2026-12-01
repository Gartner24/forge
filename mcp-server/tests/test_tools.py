import asyncio
from unittest.mock import patch

import pytest

from forge_mcp.server import mcp


def call(_mod: str, _tool: str, **kwargs):
    """Call a registered tool with run_forge mocked; return (args, kwargs) run_forge got."""
    with patch(f"forge_mcp.tools.{_mod}.run_forge", return_value={"ok": True}) as rf:
        asyncio.run(mcp.call_tool(_tool, kwargs))
    rf.assert_called_once()
    return rf.call_args.args, rf.call_args.kwargs


def test_install_passes_node_and_long_timeout():
    args, kw = call("core", "forge_install", module="watchforge", node="10.0.0.2")
    assert args == ("install", "watchforge", "--node", "10.0.0.2")
    assert kw["timeout"] == 300


def test_update_long_timeout():
    assert call("core", "forge_update", module="x")[1]["timeout"] == 300


def test_uninstall_passes_yes():
    assert call("core", "forge_uninstall", module="x")[0] == ("uninstall", "x", "--yes")


def test_start_stop():
    assert call("core", "forge_start", module="x")[0] == ("start", "x")
    assert call("core", "forge_stop", module="x")[0] == ("stop", "x")


def test_init_domain_flag():
    assert call("core", "forge_init", domain="ex.com")[0] == ("init", "--domain", "ex.com")


def test_secrets_set_sync_and_redaction():
    args, kw = call("core", "forge_secrets_set", key="k", value="v", sync=True)
    assert args == ("secrets", "set", "k", "v", "--sync")
    assert kw["secrets"] == ("v",)


def test_secrets_list_prefix():
    assert call("core", "forge_secrets_list", prefix="a.b")[0] == ("secrets", "list", "--prefix", "a.b")
    assert call("core", "forge_secrets_list")[0] == ("secrets", "list")


def test_secrets_delete_passes_yes():
    assert call("core", "forge_secrets_delete", key="k")[0] == ("secrets", "delete", "k", "--yes")


@pytest.mark.parametrize("given,sent", [(0, "1"), (-5, "1"), (100, "100"), (9999, "500")])
def test_logs_lines_clamped(given, sent):
    assert call("core", "forge_logs", module="x", lines=given)[0] == ("logs", "x", "--lines", sent)


def test_config_tools():
    assert call("core", "forge_config_show")[0] == ("config", "show")
    assert call("core", "forge_config_get", key="forge.domain")[0] == ("config", "get", "forge.domain")
    assert call("core", "forge_config_set", key="forge.domain", value="d")[0] == ("config", "set", "forge.domain", "d")


def test_smeltforge_add_and_env_redaction():
    args, _ = call("smeltforge", "smeltforge_add", project="p", source="git", domain="d.com", port=3000, repo="r")
    assert args[:2] == ("smeltforge", "add")
    assert "--port" in args and "3000" in args and "--watch" not in args
    _, kw = call("smeltforge", "smeltforge_env_set", project="p", key="K", value="secretval")
    assert kw["secrets"] == ("secretval",)


def test_smeltforge_deploy_timeout():
    args, kw = call("smeltforge", "smeltforge_deploy", project="p")
    assert args == ("smeltforge", "deploy", "--project", "p")
    assert kw["timeout"] == 600


def test_smeltforge_delete_passes_yes():
    assert call("smeltforge", "smeltforge_delete", project="p")[0][-1] == "--yes"


def test_watchforge_add_uses_dashed_flags():
    args, _ = call("watchforge", "watchforge_add", type="http", name="n", target="https://x", expected_status=201)
    assert args[:4] == ("watchforge", "add", "--type", "http")
    assert "--expected-status" in args and "--timeout" not in args


def test_sparkforge_goes_through_forge_and_redacts():
    args, kw = call("sparkforge", "sparkforge_channel_add", type="gotify", name="g", url="u", token="tok")
    assert args[:3] == ("sparkforge", "channel", "add")
    assert "tok" in kw["secrets"] and "u" in kw["secrets"]
    assert call("sparkforge", "sparkforge_channel_delete", id="c1")[0] == ("sparkforge", "channel", "delete", "c1", "--yes")


def test_fluxforge_token_revoke_redacts():
    assert call("fluxforge", "fluxforge_token_revoke", token="t")[1]["secrets"] == ("t",)


def test_hearthforge_delete_dev_purge_flag():
    assert "--purge-all" in call("hearthforge", "hearthforge_delete_dev", dev="d", all_projects=True, purge=True)[0]
    assert "--purge" in call("hearthforge", "hearthforge_delete_dev", dev="d", project="p", purge=True)[0]


def test_destructive_tools_pass_yes():
    # forge's mustConfirm errors under --output json without --yes.
    assert "--yes" in call("hearthforge", "hearthforge_delete_dev", dev="d", project="p")[0]
    assert "--yes" in call("watchforge", "watchforge_delete", monitor="m")[0]


def test_penforge_scan_start_is_async():
    assert call("penforge", "penforge_scan_start", target="t")[0] == ("penforge", "scan", "--async", "--target", "t")
