import json
import subprocess
from unittest.mock import patch

from forge_mcp.tools.utils import flags, fmt, run_forge


def completed(code=0, out="", err=""):
    return subprocess.CompletedProcess(args=[], returncode=code, stdout=out, stderr=err)


def test_happy_path_parses_json():
    with patch("subprocess.run", return_value=completed(out='{"a": 1}')) as run:
        assert run_forge("status") == {"a": 1}
    assert run.call_args.args[0] == ["forge", "status", "--output", "json"]
    assert run.call_args.kwargs["timeout"] == 60


def test_empty_stdout_is_ok():
    with patch("subprocess.run", return_value=completed(out="  ")):
        assert run_forge("start", "x") == {"ok": True}


def test_invalid_json():
    with patch("subprocess.run", return_value=completed(out="not json")):
        assert run_forge("status")["error"].startswith("Non-JSON output: not json")


def test_nonzero_exit_uses_stderr():
    with patch("subprocess.run", return_value=completed(code=1, out="o", err="boom")):
        assert run_forge("status") == {"error": "boom"}


def test_nonzero_exit_without_output():
    with patch("subprocess.run", return_value=completed(code=3)):
        assert run_forge("status") == {"error": "forge exited with code 3"}


def test_file_not_found():
    with patch("subprocess.run", side_effect=FileNotFoundError):
        assert "forge CLI not found" in run_forge("status")["error"]


def test_timeout():
    with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("forge", 60)):
        assert "timed out after 60s" in run_forge("status")["error"]


def test_permission_error(fake_forge):
    fake_forge('echo "{}"').chmod(0o644)
    assert run_forge("status")["error"].startswith("Failed to run forge")


def test_fmt_error_string():
    assert fmt({"error": "bad"}) == "Error: bad"


def test_fmt_error_non_string():
    assert fmt({"error": 42}) == "Error: 42"


def test_fmt_success_dumps_json():
    assert json.loads(fmt({"a": [1]})) == {"a": [1]}
    assert json.loads(fmt([1, 2])) == [1, 2]


def test_flags():
    assert flags(a="", b=None, c=False, d=True, e=0, f_g="x", type_="t") == ["--d", "--e", "0", "--f-g", "x", "--type", "t"]


def test_audit_log_redacts_secrets(audit_log):
    with patch("subprocess.run", return_value=completed(out="{}")):
        run_forge("secrets", "set", "k", "s3cret", secrets=("s3cret",))
    entry = json.loads(audit_log.read_text().strip())
    assert entry["tool"] == "secrets"
    assert entry["args"] == ["secrets", "set", "k", "<redacted>"]
    assert entry["exit"] == 0
    assert isinstance(entry["duration_ms"], int)
    assert "s3cret" not in audit_log.read_text()
    assert audit_log.stat().st_mode & 0o777 == 0o600


def test_audit_log_written_on_failure(audit_log):
    with patch("subprocess.run", side_effect=FileNotFoundError):
        run_forge("status")
    assert json.loads(audit_log.read_text())["exit"] == -1
