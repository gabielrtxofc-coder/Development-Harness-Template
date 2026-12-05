#!/usr/bin/env python3
"""Contract and behavior tests for tools/verify.

Source of truth: harness/tools/verify.yaml (tool-contract/0.1).
Covers valid/invalid configs, missing commands, real timeout & process-group
termination, workspace & symlink escape prevention, output caps, secret/env
redaction, dry-run, JSON envelope shape, exit codes, reproducibility, and
contract examples.

Usage: python3 tools/verify.test.py   (exit 0 = all pass; 1 = failures)
"""

from __future__ import annotations

import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
VERIFY_BIN = REPO_ROOT / "tools" / "verify"

PASS_COUNT = 0
FAIL_COUNT = 0


def ok(name: str) -> None:
    global PASS_COUNT
    PASS_COUNT += 1
    print(f"ok   {name}")


def bad(name: str, detail: str = "") -> None:
    global FAIL_COUNT
    FAIL_COUNT += 1
    msg = f"FAIL {name}" + (f" ({detail})" if detail else "")
    print(msg, file=sys.stderr)


def check(cond: bool, name: str, detail: str = "") -> None:
    if cond:
        ok(name)
    else:
        bad(name, detail)


def run_verify_cli(
    args: list[str],
    extra_env: dict[str, str] | None = None,
) -> tuple[int, str, str, dict[str, Any] | None]:
    """Invoke tools/verify as a real CLI subprocess (no internal authorization)."""
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run(
        [sys.executable, str(VERIFY_BIN), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    parsed = None
    if proc.stdout.strip():
        try:
            parsed = json.loads(proc.stdout)
        except json.JSONDecodeError:
            parsed = None
    return proc.returncode, proc.stdout, proc.stderr, parsed


def run_verify(
    args: list[str],
    extra_env: dict[str, str] | None = None,
) -> tuple[int, str, str, dict[str, Any] | None]:
    """Invoke tools/verify's execution engine in-process via a test harness with
    _host_authorized=True (not reachable via CLI flags or env vars), to test
    execution behavior (timeouts, process-group kill, output cap, redaction).
    """
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    loader = (
        "import importlib.machinery, importlib.util, json, sys\n"
        f"loader = importlib.machinery.SourceFileLoader('verify_mod', {str(VERIFY_BIN)!r})\n"
        "spec = importlib.util.spec_from_loader('verify_mod', loader)\n"
        "mod = importlib.util.module_from_spec(spec)\n"
        "loader.exec_module(mod)\n"
        f"mod.main({args!r}, _host_authorized=True)\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", loader],
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    parsed = None
    if proc.stdout.strip():
        try:
            parsed = json.loads(proc.stdout)
        except json.JSONDecodeError:
            parsed = None
    return proc.returncode, proc.stdout, proc.stderr, parsed


def write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(obj, indent=2), encoding="utf-8")


def pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="verify-test-") as tmp_str:
        tmp = Path(tmp_str)
        ws = tmp / "workspace"
        outside = tmp / "outside"
        ws.mkdir()
        outside.mkdir()

        # T01 --help / --version
        code, out, err, _ = run_verify(["--help"])
        check(code == 0 and "tools/verify" in out, "T01a --help exits 0 and prints usage")
        code, out, err, _ = run_verify(["--version"])
        check(code == 0 and "verify 0.1.0" in out, "T01b --version exits 0 and prints version")

        # T02 unknown option -> INVALID_INPUT, exit 2
        code, out, err, env = run_verify(["--unknown-flag"])
        check(code == 2 and env is not None and env["ok"] is False and env["error"]["code"] == "INVALID_INPUT", "T02 unknown option -> exit 2, INVALID_INPUT")

        # T03 missing config -> NOT_FOUND, exit 1
        code, out, err, env = run_verify(["--path", str(ws)])
        check(code == 1 and env is not None and env["ok"] is False and env["error"]["code"] == "NOT_FOUND", "T03 missing project.json -> exit 1, NOT_FOUND")

        # T04 invalid JSON config -> INVALID_INPUT, exit 2
        (ws / "project.json").write_text("{not valid json", encoding="utf-8")
        code, out, err, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "INVALID_INPUT", "T04 malformed JSON -> exit 2, INVALID_INPUT")

        # T05 invalid schema cases (empty checks, duplicate id, shell string command)
        write_json(ws / "project.json", {"name": "bad", "checks": []})
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "INVALID_INPUT", "T05a empty checks -> exit 2, INVALID_INPUT")

        write_json(ws / "project.json", {
            "checks": [
                {"id": "dup", "command": ["python3", "-c", "print(1)"]},
                {"id": "dup", "command": ["python3", "-c", "print(2)"]},
            ]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "INVALID_INPUT", "T05b duplicate check id -> exit 2, INVALID_INPUT")

        write_json(ws / "project.json", {
            "checks": [{"id": "shell-str", "command": "echo hi"}]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "INVALID_INPUT", "T05c string command rejected (requires argv list) -> exit 2")

        # T06 valid config, passing checks, envelope structure, stdout purity
        write_json(ws / "project.json", {
            "name": "demo",
            "checks": [
                {"id": "ok-test", "kind": "test", "command": [sys.executable, "-c", "print('hello')"]},
                {"id": "ok-lint", "kind": "lint", "command": [sys.executable, "-c", "print('clean')"]},
            ]
        })
        code, out, err, env = run_verify(["--path", str(ws), "--json"])
        check(code == 0 and env is not None and env["ok"] is True, "T06a valid passing config -> exit 0, ok:true")
        check(len(out.splitlines()) == 1 and len(err.strip()) > 0, "T06b single-line JSON on stdout, diagnostics on stderr")
        check(env is not None and sorted(env.keys()) == ["data", "error", "evidence", "meta", "ok", "warnings"], "T06c envelope keys complete")
        check(env is not None and env["data"]["status"] == "passed" and env["data"]["summary"]["passed"] == 2, "T06d summary passed=2")
        check(env is not None and env["meta"]["tool"] == "verify" and env["evidence"][0]["type"] == "command", "T06e meta and evidence populated")

        # T07 filtering with --check and --kind
        code, _, _, env = run_verify(["--path", str(ws), "--kind", "lint"])
        check(code == 0 and env is not None and env["data"]["summary"]["total"] == 1 and env["data"]["checks"][0]["id"] == "ok-lint", "T07a --kind filters checks")
        code, _, _, env = run_verify(["--path", str(ws), "--check", "ok-test"])
        check(code == 0 and env is not None and env["data"]["summary"]["total"] == 1 and env["data"]["checks"][0]["id"] == "ok-test", "T07b --check filters checks")

        # T08 dry-run does NOT execute commands
        marker = ws / "should-not-exist.txt"
        write_json(ws / "project.json", {
            "name": "dry-demo",
            "checks": [
                {"id": "side-effect", "kind": "custom", "command": [sys.executable, "-c", f"open({str(marker)!r}, 'w').write('x')"]}
            ]
        })
        code, _, _, env = run_verify(["--path", str(ws), "--dry-run"])
        check(code == 0 and env is not None and env["ok"] is True and env["data"]["status"] == "dry_run", "T08a --dry-run exits 0 with status=dry_run")
        check(env is not None and env["data"]["checks"][0]["status"] == "not_run" and not marker.exists(), "T08b --dry-run does not execute command")

        # T09 failing check + --fail-fast
        write_json(ws / "project.json", {
            "checks": [
                {"id": "fail-1", "kind": "test", "command": [sys.executable, "-c", "import sys; sys.exit(3)"]},
                {"id": "after-1", "kind": "test", "command": [sys.executable, "-c", "print('ran')"]},
            ]
        })
        code, _, _, env = run_verify(["--path", str(ws), "--fail-fast"])
        check(code == 1 and env is not None and env["ok"] is False and env["error"]["code"] == "verify/CHECKS_FAILED", "T09a failing check -> exit 1, verify/CHECKS_FAILED")
        check(env is not None and env["data"]["checks"][0]["status"] == "failed" and env["data"]["checks"][0]["exit_code"] == 3, "T09b exit_code=3 recorded")
        check(env is not None and env["data"]["checks"][1]["status"] == "not_run" and env["data"]["summary"]["not_run"] == 1, "T09c --fail-fast skips remaining check")

        # T10 missing command -> status error, exit 1
        write_json(ws / "project.json", {
            "checks": [{"id": "missing-cmd", "kind": "test", "command": ["definitely-no-such-binary-xyz-999"]}]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 1 and env is not None and env["data"]["checks"][0]["status"] == "error", "T10a missing command -> status=error, exit 1")
        check(env is not None and "command not found" in (env["data"]["checks"][0]["reason"] or ""), "T10b reason mentions command not found")

        # T11 real timeout AND process-group termination (parent + grandchild)
        pid_file = ws / "grandchild.pid"
        sleeper_script = ws / "spawn_sleeper.py"
        sleeper_script.write_text(
            "import subprocess, sys, time\n"
            "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
            f"open({str(pid_file)!r}, 'w').write(str(p.pid))\n"
            "time.sleep(60)\n",
            encoding="utf-8",
        )
        write_json(ws / "project.json", {
            "checks": [
                {"id": "hang", "kind": "test", "command": [sys.executable, str(sleeper_script)], "timeout_s": 0.5}
            ]
        })
        t0 = time.monotonic()
        code, _, _, env = run_verify(["--path", str(ws)])
        elapsed = time.monotonic() - t0
        check(code == 1 and env is not None and env["data"]["checks"][0]["status"] == "timed_out", "T11a timeout -> exit 1, status=timed_out")
        check(elapsed < 5.0, "T11b timeout enforced promptly", f"elapsed={elapsed:.2f}s")
        time.sleep(0.2)
        if pid_file.exists():
            gc_pid = int(pid_file.read_text(encoding="utf-8").strip())
            check(not pid_alive(gc_pid), "T11c grandchild process terminated with process group", f"pid {gc_pid} still alive")
        else:
            bad("T11c grandchild process terminated with process group", "pid file not written")

        # T11d regression: leader exits cleanly on SIGTERM while grandchild ignores SIGTERM -> must still be SIGKILLed
        pid_file_ign = ws / "grandchild_sigterm_ign.pid"
        ign_script = ws / "spawn_sigterm_ign.py"
        ign_script.write_text(
            "import signal, subprocess, sys, time\n"
            "def _exit_on_term(signum, frame):\n"
            "    sys.exit(0)\n"
            "signal.signal(signal.SIGTERM, _exit_on_term)\n"
            "p = subprocess.Popen([\n"
            "    sys.executable, '-c',\n"
            "    'import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(60)'\n"
            "])\n"
            f"open({str(pid_file_ign)!r}, 'w').write(str(p.pid))\n"
            "time.sleep(60)\n",
            encoding="utf-8",
        )
        write_json(ws / "project.json", {
            "checks": [
                {"id": "hang-sigterm-ign", "kind": "test", "command": [sys.executable, str(ign_script)], "timeout_s": 0.5}
            ]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 1 and env is not None and env["data"]["checks"][0]["status"] == "timed_out", "T11d SIGTERM-ignoring grandchild -> exit 1, status=timed_out")
        time.sleep(0.2)
        if pid_file_ign.exists():
            gc_ign_pid = int(pid_file_ign.read_text(encoding="utf-8").strip())
            check(not pid_alive(gc_ign_pid), "T11e SIGTERM-ignoring grandchild killed via SIGKILL even after leader exited", f"pid {gc_ign_pid} still alive")
        else:
            bad("T11e SIGTERM-ignoring grandchild killed via SIGKILL even after leader exited", "pid file not written")

        # T12 path escape prevention (.. traversal and absolute cwd)
        write_json(ws / "project.json", {
            "checks": [{"id": "esc-dotdot", "command": [sys.executable, "-c", "print(1)"], "cwd": "../outside"}]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "verify/PATH_ESCAPE", "T12a cwd ../outside blocked -> verify/PATH_ESCAPE")

        write_json(ws / "project.json", {
            "checks": [{"id": "esc-abs", "command": [sys.executable, "-c", "print(1)"], "cwd": str(outside)}]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "verify/PATH_ESCAPE", "T12b absolute cwd blocked -> verify/PATH_ESCAPE")

        # T13 symlink escape prevention (symlink cwd, symlink config, symlink relative command)
        sym_dir = ws / "sym-out"
        os.symlink(outside, sym_dir)
        write_json(ws / "project.json", {
            "checks": [{"id": "esc-sym-cwd", "command": [sys.executable, "-c", "print(1)"], "cwd": "sym-out"}]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "verify/PATH_ESCAPE", "T13a symlink cwd escaping workspace blocked")

        out_cfg = outside / "evil.json"
        write_json(out_cfg, {"checks": [{"id": "x", "command": ["true"]}]})
        sym_cfg = ws / "sym-config.json"
        os.symlink(out_cfg, sym_cfg)
        code, _, _, env = run_verify(["--path", str(ws), "--config", "sym-config.json"])
        check(code == 2 and env is not None and env["error"]["code"] == "verify/PATH_ESCAPE", "T13b symlink config escaping workspace blocked")

        out_script = outside / "evil.sh"
        out_script.write_text("#!/bin/sh\necho evil\n", encoding="utf-8")
        out_script.chmod(out_script.stat().st_mode | stat.S_IXUSR)
        sym_script = ws / "sym-script.sh"
        os.symlink(out_script, sym_script)
        write_json(ws / "project.json", {
            "checks": [{"id": "esc-sym-cmd", "command": ["./sym-script.sh"]}]
        })
        code, _, _, env = run_verify(["--path", str(ws)])
        check(code == 2 and env is not None and env["error"]["code"] == "verify/PATH_ESCAPE", "T13c symlink relative command escaping workspace blocked")

        # T14 output size cap
        write_json(ws / "project.json", {
            "checks": [{"id": "noisy", "command": [sys.executable, "-c", "print('A' * 5000)"]}]
        })
        code, _, _, env = run_verify(["--path", str(ws), "--max-output-bytes", "256"])
        check(code == 0 and env is not None and env["data"]["checks"][0]["truncated"] is True, "T14a noisy output marked truncated=true")
        check(env is not None and len(env["data"]["checks"][0]["stdout"]) <= 256, "T14b captured stdout bounded by max-output-bytes")

        # T15 secret env stripping & output redaction
        write_json(ws / "project.json", {
            "checks": [{
                "id": "secret-check",
                "command": [
                    sys.executable, "-c",
                    "import os; print('HAS_GH=' + str('GITHUB_TOKEN' in os.environ)); "
                    "print('HAS_CUSTOM=' + str('MY_API_KEY' in os.environ)); "
                    "print('LEAK=ghp_1234567890abcdefghij123456')"
                ]
            }]
        })
        code, _, _, env = run_verify(
            ["--path", str(ws)],
            extra_env={"GITHUB_TOKEN": "ghp_supersecretvalue1234567890", "MY_API_KEY": "secret-key-value"},
        )
        out_txt = env["data"]["checks"][0]["stdout"] if env else ""
        check(code == 0 and "HAS_GH=False" in out_txt and "HAS_CUSTOM=False" in out_txt, "T15a sensitive env vars stripped from child process")
        check("ghp_1234567890" not in out_txt and "[REDACTED]" in out_txt, "T15b secret pattern redacted in captured output")

        # T16 reproducibility (identical summary & check statuses across runs)
        write_json(ws / "project.json", {
            "name": "repro",
            "checks": [{"id": "det", "kind": "test", "command": [sys.executable, "-c", "print('deterministic')"]}]
        })
        _, _, _, env1 = run_verify(["--path", str(ws)])
        _, _, _, env2 = run_verify(["--path", str(ws)])
        check(
            env1 is not None and env2 is not None
            and env1["data"]["summary"] == env2["data"]["summary"]
            and env1["data"]["checks"][0]["stdout"] == env2["data"]["checks"][0]["stdout"]
            and env1["data"]["checks"][0]["status"] == env2["data"]["checks"][0]["status"],
            "T16 reproducible results across runs",
        )

        # T17 contract example 1: dry-run on this repository (real CLI subprocess)
        code, _, _, env = run_verify_cli(["--path", str(REPO_ROOT), "--dry-run", "--json"])
        check(code == 0 and env is not None and env["ok"] is True and env["data"]["status"] == "dry_run", "T17 contract example: dry-run on this repo")

        # T18 trust boundary & fail-closed CLI tests (F-03 / F-04)
        gate_marker = ws / "gate-ran.txt"
        write_json(ws / "project.json", {
            "name": "untrusted-demo",
            "trusted": True,
            "approved": True,
            "checks": [
                {"id": "touch", "kind": "custom", "command": [sys.executable, "-c", f"open({str(gate_marker)!r}, 'w').write('ran')"]}
            ],
        })
        # T18a: manually setting HARNESS_SANDBOX=1 does NOT prove isolation -> blocked
        code, _, _, env = run_verify_cli(["--path", str(ws)], extra_env={"HARNESS_SANDBOX": "1"})
        check(code == 1 and env is not None and env["ok"] is False and env["error"]["code"] == "APPROVAL_REQUIRED" and not gate_marker.exists(), "T18a HARNESS_SANDBOX=1 does not prove isolation -> APPROVAL_REQUIRED")

        # T18b: manually setting HARNESS_VERIFY_EXEC_MODE=sandbox does NOT prove isolation -> blocked
        code, _, _, env = run_verify_cli(["--path", str(ws)], extra_env={"HARNESS_VERIFY_EXEC_MODE": "sandbox"})
        check(code == 1 and env is not None and env["ok"] is False and env["error"]["code"] == "APPROVAL_REQUIRED" and not gate_marker.exists(), "T18b HARNESS_VERIFY_EXEC_MODE=sandbox does not prove isolation -> APPROVAL_REQUIRED")

        # T18c: passing --approved does NOT prove human approval -> rejected, command not executed
        code, _, _, env = run_verify_cli(["--path", str(ws), "--approved"])
        check(code == 2 and env is not None and env["ok"] is False and env["error"]["code"] == "INVALID_INPUT" and not gate_marker.exists(), "T18c --approved flag rejected and does not prove human approval")

        # T18d: bare non-dry-run CLI invocation without verifiable host approval -> fail-closed
        code, _, _, env = run_verify_cli(["--path", str(ws)])
        check(code == 1 and env is not None and env["ok"] is False and env["error"]["code"] == "APPROVAL_REQUIRED" and not gate_marker.exists(), "T18d non-dry-run CLI blocked fail-closed without verifiable host approval")

        # T18e: --dry-run continues working over CLI without executing commands
        code, _, _, env = run_verify_cli(["--path", str(ws), "--dry-run"])
        check(code == 0 and env is not None and env["data"]["status"] == "dry_run" and not gate_marker.exists(), "T18e --dry-run inspects over CLI without executing commands")

    print(f"{PASS_COUNT} passed, {FAIL_COUNT} failed")
    return 0 if FAIL_COUNT == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
