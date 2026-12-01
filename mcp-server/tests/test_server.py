import json
import os
import socket
import subprocess
import sys
import time
import urllib.request


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_server(port: int) -> subprocess.Popen:
    env = {**os.environ, "FORGE_MCP_PORT": str(port), "FASTMCP_SHOW_SERVER_BANNER": "false"}
    return subprocess.Popen(
        [sys.executable, "-m", "forge_mcp.server"], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )


def mcp_initialize_status(port: int, host_header: str) -> int:
    body = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}},
    }).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/mcp", method="POST", data=body,
        headers={"Host": host_header, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def test_startup_with_forge_serves_health_with_version(fake_forge):
    fake_forge('[ "$1" = "--version" ] && echo "forge version 9.9.9"; exit 0')
    port = free_port()
    proc = start_server(port)
    try:
        body = None
        for _ in range(100):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1) as r:
                    assert r.status == 200
                    body = json.loads(r.read())
                    break
            except OSError:
                time.sleep(0.1)
        assert body == {"status": "ok", "forge": "forge version 9.9.9"}

        # DNS rebinding: the same valid initialize request is accepted for localhost, refused for another host.
        assert mcp_initialize_status(port, f"127.0.0.1:{port}") == 200
        assert mcp_initialize_status(port, "evil.example") == 421
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def test_startup_without_forge_exits_1(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))
    proc = start_server(free_port())
    _, err = proc.communicate(timeout=30)
    assert proc.returncode == 1
    assert "FATAL: forge CLI not found" in err


def test_run_forge_against_real_subprocess(fake_forge):
    from forge_mcp.tools.utils import run_forge

    fake_forge('echo "{\\"status\\": \\"ok\\", \\"args\\": \\"$*\\"}"')
    assert run_forge("status") == {"status": "ok", "args": "status --output json"}
    fake_forge("echo 'error msg' >&2; exit 1")
    assert run_forge("status") == {"error": "error msg"}
