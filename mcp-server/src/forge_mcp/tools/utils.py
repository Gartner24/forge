"""Subprocess wrapper for the forge CLI."""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def audit_log_path() -> Path:
    return Path(os.environ.get("FORGE_MCP_AUDIT_LOG", Path.home() / ".forge" / "mcp-audit.log"))


def _audit(args: tuple[str, ...], secrets: tuple[str, ...], exit_code: int, duration_ms: int) -> None:
    """Append one JSONL line per forge call. Secret values are replaced, never written."""
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "tool": args[0] if args else "",
        "args": ["<redacted>" if a in secrets else a for a in args],
        "exit": exit_code,
        "duration_ms": duration_ms,
    }
    path = audit_log_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a") as f:
            f.write(json.dumps(entry) + "\n")
    except OSError as e:
        print(f"WARN: could not write MCP audit log {path}: {e}", file=sys.stderr)


def run_forge(*args: str, timeout: int = 60, secrets: tuple[str, ...] = ()) -> dict[str, Any]:
    """Run a forge CLI command with --output json and return parsed output.

    secrets: argument values to redact in the audit log (secret values, tokens, passwords).
    Returns a dict with the parsed JSON on success, or {"error": "..."} on failure.
    """
    cmd = ["forge", *args, "--output", "json"]
    secrets = tuple(s for s in secrets if s)
    start = time.monotonic()
    exit_code = -1
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        exit_code = result.returncode
    except FileNotFoundError:
        return {"error": "forge CLI not found. Ensure forge is installed and on PATH."}
    except subprocess.TimeoutExpired:
        return {"error": f"Command timed out after {timeout}s: forge {args[0] if args else ''}"}
    except (PermissionError, OSError) as e:
        return {"error": f"Failed to run forge: {e}"}
    finally:
        _audit(args, secrets, exit_code, int((time.monotonic() - start) * 1000))

    if result.returncode != 0:
        stderr = result.stderr.strip()
        stdout = result.stdout.strip()
        msg = stderr or stdout or f"forge exited with code {result.returncode}"
        return {"error": msg}

    if not result.stdout.strip():
        return {"ok": True}

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"error": f"Non-JSON output: {result.stdout.strip()[:500]}"}


def fmt(data: dict[str, Any]) -> str:
    """Format a forge response as a readable string for the agent."""
    if isinstance(data, dict) and "error" in data:
        return f"Error: {data['error']}"
    return json.dumps(data, indent=2)


def flags(**kw: Any) -> list[str]:
    """Turn keyword args into CLI flags: skip empty/None/False, True -> bare flag, underscores -> dashes."""
    out: list[str] = []
    for k, v in kw.items():
        if v is None or v == "" or v is False:
            continue
        name = "--" + k.rstrip("_").replace("_", "-")
        out += [name] if v is True else [name, str(v)]
    return out
