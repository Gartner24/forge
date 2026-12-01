import pytest


@pytest.fixture(autouse=True)
def audit_log(tmp_path, monkeypatch):
    path = tmp_path / "mcp-audit.log"
    monkeypatch.setenv("FORGE_MCP_AUDIT_LOG", str(path))
    return path


@pytest.fixture
def fake_forge(tmp_path, monkeypatch):
    """Write an executable `forge` script with the given bash body and put it first on PATH."""

    def make(body: str):
        bindir = tmp_path / "bin"
        bindir.mkdir(exist_ok=True)
        script = bindir / "forge"
        script.write_text("#!/bin/bash\n" + body + "\n")
        script.chmod(0o755)
        monkeypatch.setenv("PATH", f"{bindir}:/usr/bin:/bin")
        return script

    return make
