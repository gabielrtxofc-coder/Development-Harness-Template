#!/usr/bin/env python3
"""Contract and behavior tests for tools/continuity-check.

Source of truth: harness/tools/continuity-check.yaml (tool-contract/0.1).

Every test builds a throwaway Git repository in a temporary directory and writes
report fixtures shaped exactly like harness/templates/delivery-report.md, so the
suite exercises the reconciliation rules against real Git behavior rather than
mocks. Covers envelope semantics, exit codes, clean state, head drift, branch
drift, uncommitted work, pending-work accuracy, recovery hypothesis records,
competing state stores, handoff expectations, determinism and the contract
examples.

Usage: python3 tools/continuity-check.test.py   (exit 0 = all pass; 1 = failures)
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOL = REPO_ROOT / "tools" / "continuity-check"

PASS_COUNT = 0
FAIL_COUNT = 0
GIT_ENV = {
    "GIT_AUTHOR_NAME": "continuity-check tests",
    "GIT_AUTHOR_EMAIL": "tests@example.invalid",
    "GIT_COMMITTER_NAME": "continuity-check tests",
    "GIT_COMMITTER_EMAIL": "tests@example.invalid",
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_SYSTEM": "/dev/null",
}


def ok(name: str) -> None:
    global PASS_COUNT
    PASS_COUNT += 1
    print(f"ok   {name}")


def bad(name: str, detail: str = "") -> None:
    global FAIL_COUNT
    FAIL_COUNT += 1
    print(f"FAIL {name}" + (f" ({detail})" if detail else ""), file=sys.stderr)


def check(condition: bool, name: str, detail: str = "") -> None:
    if condition:
        ok(name)
    else:
        bad(name, detail)


# ------------------------------------------------------------------ fixtures ---


def git(repo: Path, *args: str) -> str:
    env = os.environ.copy()
    env.update(GIT_ENV)
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr}")
    return proc.stdout.strip()


def make_repo(root: Path) -> Path:
    repo = root / "repo"
    repo.mkdir()
    git(repo, "init", "--quiet", "--initial-branch=main")
    (repo / "README.md").write_text("# fixture\n", encoding="utf-8")
    git(repo, "add", "README.md")
    git(repo, "commit", "--quiet", "-m", "initial commit")
    (repo / "harness" / "reports").mkdir(parents=True)
    (repo / "harness" / "missions").mkdir(parents=True)
    return repo


def commit(repo: Path, name: str | None, content: str, message: str) -> str:
    if name is not None:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        git(repo, "add", name)
    env = os.environ.copy()
    env.update(GIT_ENV)
    proc = subprocess.run(
        ["git", "-C", str(repo), "commit", "--quiet", "--allow-empty", "-m", message],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git commit failed: {proc.stderr}")
    return git(repo, "rev-parse", "HEAD")


REPORT_TEMPLATE = """---
mission: "MISSION-{n:03d}"
title: "Fixture mission {n}"
standard: "mission-standard/0.2"
status: "{status}"
date: "{date}"
branch: "{branch}"
base_commit: "{base}"
head_commit: "{head}"
---

# Delivery Report — MISSION-{n:03d} — Fixture mission {n}

## 1. Objective and Achieved Result

- **Outcome state:** {outcome}

## 7. Known Limitations and Remaining Risks

- **Verified facts vs. hypotheses:** fixture.

## 9. Continuity State and Next Steps

- **Active / completed mission:** `MISSION-{n:03d}` (`{status}`)
- **Current stage:** {stage}
- **Completed work:** fixture changes
- **Key decisions:** none
- **Recovery attempts already tried:** {recovery}
- **Blockers:** {blockers}
- **Pending work / next steps:** {pending}
- **How to resume:** read this report, run tools/continuity-check, continue.
"""


def write_report(
    repo: Path,
    *,
    n: int = 4,
    status: str = "awaiting-review",
    date: str | None = None,
    branch: str | None = None,
    base: str | None = None,
    head: str | None = "HEAD",
    stage: str = "Complete — awaiting human review",
    recovery: str = "None pending",
    blockers: str = "None",
    pending: str = "Owner review of the PR",
    outcome: str = "Complete",
    name: str | None = None,
    commit_report: bool = True,
) -> Path:
    """Write a delivery-report fixture, then commit it like a real delivery.

    Committing by default reproduces the repository's two-commit pattern: the
    implementation is committed first and the report in a registration commit.
    """
    branch = branch if branch is not None else git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    base = base if base is not None else git(repo, "rev-list", "--max-parents=0", "HEAD")
    if head == "HEAD":
        head = git(repo, "rev-parse", "HEAD")
    # The report cannot postdate the commit it describes; derive the date from
    # the fixture's own history so the chronology check stays meaningful.
    if date is None:
        date = subprocess.run(
            ["git", "-C", str(repo), "log", "-1", "--format=%cd", "--date=short", head],
            capture_output=True,
            text=True,
            timeout=60,
        ).stdout.strip() or "2026-01-01"
    text = REPORT_TEMPLATE.format(
        n=n,
        status=status,
        date=date,
        branch=branch,
        base=base,
        head=head,
        outcome=outcome,
        stage=stage,
        recovery=recovery,
        blockers=blockers,
        pending=pending,
    )
    path = repo / "harness" / "reports" / (name or f"MISSION-{n:03d}-fixture-report.md")
    path.write_text(text, encoding="utf-8")
    if commit_report:
        commit(repo, path.relative_to(repo).as_posix(), text, f"docs: register MISSION-{n:03d} delivery report")
    return path


def commit_all(repo: Path, message: str = "fixture: commit fixture reports") -> str:
    git(repo, "add", "--all")
    env = os.environ.copy()
    env.update(GIT_ENV)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "--quiet", "--allow-empty", "-m", message],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
        check=True,
    )
    return git(repo, "rev-parse", "HEAD")


def run_tool(args: list[str]) -> tuple[int, str, str, dict[str, Any] | None]:
    proc = subprocess.run(
        [sys.executable, str(TOOL), *args],
        capture_output=True,
        text=True,
        timeout=120,
    )
    parsed = None
    if proc.stdout.strip():
        try:
            parsed = json.loads(proc.stdout)
        except json.JSONDecodeError:
            parsed = None
    return proc.returncode, proc.stdout, proc.stderr, parsed


def codes(envelope: dict[str, Any] | None) -> set[str]:
    if not envelope or not isinstance(envelope.get("data"), dict):
        return set()
    return {
        finding["code"]
        for report in envelope["data"].get("reports", [])
        for finding in report.get("findings", [])
    }


def severities(envelope: dict[str, Any] | None) -> set[str]:
    if not envelope or not isinstance(envelope.get("data"), dict):
        return set()
    return {
        finding["severity"]
        for report in envelope["data"].get("reports", [])
        for finding in report.get("findings", [])
    }


def scenario(name: str):
    """Create a disposable repository for one test group."""

    def decorator(fn):
        def wrapper() -> None:
            root = Path(tempfile.mkdtemp(prefix="continuity-check-"))
            try:
                repo = make_repo(root)
                fn(repo)
            finally:
                shutil.rmtree(root, ignore_errors=True)

        wrapper.__name__ = fn.__name__
        return wrapper

    return decorator


# --------------------------------------------------------------------- tests ---


@scenario("clean")
def test_clean_state(repo: Path) -> None:
    write_report(repo)
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 0, "T01 clean reconciled record exits 0", f"exit {code}")
    check(
        envelope is not None and envelope["ok"] is True and envelope["data"]["status"] in {"ok", "ok-with-warnings"},
        "T01 envelope ok:true with ok/ok-with-warnings status",
        json.dumps(envelope)[:300] if envelope else "no envelope",
    )
    check(
        envelope is not None and envelope["data"]["summary"]["reports_checked"] == 1,
        "T01 exactly one report reconciled",
    )
    check(
        envelope is not None
        and envelope["data"]["reports"][0]["outcome_state"] == "complete"
        and envelope["data"]["reports"][0]["historical"] is True,
        "T01 closed record is classified as historical even when it is the latest report",
    )
    check(
        "WORKTREE_DIRTY" not in codes(envelope) and "PENDING_WORK_MISREPORTED" not in codes(envelope),
        "T01 no workspace or pending-work finding in a consistent state",
    )
    check(
        envelope is not None and envelope["meta"]["tool"] == "continuity-check",
        "T01 meta identifies the tool",
    )


@scenario("drift")
def test_head_drift(repo: Path) -> None:
    write_report(repo)
    head_before = git(repo, "rev-parse", "HEAD~1")
    commit(repo, "later.txt", "later work\n", "later commit after the report")
    write_report(
        repo,
        head=head_before,
        pending="None",
        blockers="None",
        commit_report=False,
        status="in-progress",
        stage="In-progress at §4.6 — verification failed, recovery pending",
        outcome="In progress",
    )
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 1, "T02 post-report commits exit 1", f"exit {code}")
    check(
        envelope is not None and envelope["ok"] is False and envelope["error"]["code"] == "PRECONDITION_FAILED",
        "T02 drift maps to PRECONDITION_FAILED",
    )
    check("HEAD_DRIFT" in codes(envelope), "T02 HEAD_DRIFT reported")
    check("PENDING_WORK_MISREPORTED" in codes(envelope), "T02 pending work misreported is detected")
    check(
        envelope is not None and envelope["data"]["status"] == "drift" and envelope["data"]["summary"]["error_findings"] >= 1,
        "T02 status drift with error findings",
    )
    entries = envelope["data"]["reports"][0]["resolved"].get("newer_commits", [])
    check(
        any("later commit after the report" in entry for entry in entries) and len(entries) >= 1,
        "T02 newer commit is named in evidence",
        str(entries),
    )


@scenario("uncommitted")
def test_interrupted_session(repo: Path) -> None:
    write_report(repo, head="uncommitted", status="in-progress", stage="In-progress at §4.4 implementation",
                 outcome="In progress", pending="Finish the parser and its tests", commit_report=False)
    (repo / "half-edit.txt").write_text("partial work\n", encoding="utf-8")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 0, "T03 declared uncommitted work with a dirty tree exits 0", f"exit {code}")
    check(
        "WORKTREE_CLEAN_VS_UNCOMMITTED" not in codes(envelope),
        "T03 dirty tree matches the declared uncommitted state",
    )
    dirty_paths = envelope["data"]["reports"][0]["resolved"].get("worktree_dirty", [])
    check(
        any(entry.endswith("half-edit.txt") for entry in dirty_paths),
        "T03 dirty path reported as evidence for the resuming agent",
        str(dirty_paths),
    )

    (repo / "half-edit.txt").unlink()
    commit_all(repo, "fixture: commit the half-edited work")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 1, "T03 report claiming uncommitted work for a clean tree exits 1", f"exit {code}")
    check(
        {"WORKTREE_CLEAN_VS_UNCOMMITTED", "WORKTREE_CLEAN_UNREPORTED_COMMITS"} & codes(envelope) != set(),
        "T03 clean-tree contradiction reported",
    )


@scenario("unreported")
def test_unreported_changes(repo: Path) -> None:
    older = write_report(repo, name="MISSION-003-older-report.md", n=3, head=git(repo, "rev-parse", "HEAD"))
    write_report(
        repo,
        status="in-progress",
        stage="In-progress at §4.4 implementation",
        outcome="In progress",
    )
    os.utime(older, (0, 0))
    (repo / "scratch.txt").write_text("stray session artifact\n", encoding="utf-8")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 1, "T04 unreported uncommitted work exits 1", f"exit {code}")
    check("WORKTREE_DIRTY" in codes(envelope), "T04 WORKTREE_DIRTY reported for the latest report")
    latest = [r for r in envelope["data"]["reports"] if r["report"].endswith("MISSION-004-fixture-report.md")][0]
    check(latest["resolved"]["worktree_dirty"] == ["?? scratch.txt"], "T04 porcelain entry captured exactly")
    older_entry = [r for r in envelope["data"]["reports"] if r["report"].endswith("MISSION-003-older-report.md")][0]
    check(
        "WORKTREE_DIRTY" not in {f["code"] for f in older_entry["findings"]},
        "T04 workspace cleanliness is scoped to the latest report only",
    )


@scenario("branch")
def test_branch_divergence(repo: Path) -> None:
    write_report(repo, branch="arena/other-session", status="in-progress", outcome="In progress",
                 stage="In-progress at §4.4 implementation")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 1, "T05 declared branch that does not exist exits 1", f"exit {code}")
    check("BRANCH_MISSING" in codes(envelope), "T05 BRANCH_MISSING reported")

    git(repo, "branch", "arena/other-session")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check("BRANCH_DIVERGED" in codes(envelope), "T05 existing but unchecked-out branch reported as divergence")
    check(
        envelope is not None and envelope["data"]["reports"][0]["resolved"]["branch_current"] == "main",
        "T05 current branch resolved as evidence",
    )


@scenario("record")
def test_historical_and_recovery_records(repo: Path) -> None:
    write_report(repo, name="MISSION-003-old-report.md", n=3, status="accepted", head="HEAD")
    report = write_report(
        repo,
        n=4,
        status="blocked",
        stage="Blocked at §4.6 — environment cannot install the pinned runtime",
        recovery="H-1: re-ran env-check; H-2: cleared cache; both ruled out",
        blockers="Missing host toolchain; human decision required",
        pending="Await human decision on toolchain",
        outcome="Blocked",
    )
    write_report(repo, name="MISSION-005-new-report.md", n=5, head="HEAD", status="in-progress")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    dead_end = "RECOVERY_HYPOTHESES_MISSING" in codes(envelope)
    check(not dead_end, "T06 blocked record with recorded H-NN hypotheses does not raise the dead-end finding")
    check(
        envelope is not None and any(r["historical"] for r in envelope["data"]["reports"]),
        "T06 historical record classified as historical",
    )
    text = report.read_text(encoding="utf-8")
    report.write_text(
        text.replace("H-1: re-ran env-check; H-2: cleared cache; both ruled out", "None recorded"),
        encoding="utf-8",
    )
    os.utime(report, None)
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 1, "T06 blocked record without hypotheses exits 1", f"exit {code}")
    check("RECOVERY_HYPOTHESES_MISSING" in codes(envelope), "T06 missing failed-recovery record detected")

    report.write_text(
        report.read_text(encoding="utf-8").replace(
            "None recorded",
            "H-1 unresolved again after retry; H-1 unresolved twice",
        ),
        encoding="utf-8",
    )
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check("UNRESOLVED_DUPLICATED" in codes(envelope), "T06 duplicated unresolved attempts detected")


@scenario("legacy")
def test_legacy_record(repo: Path) -> None:
    legacy = repo / "harness" / "reports" / "MISSION-001-legacy-report.md"
    legacy.write_text("# Report — MISSION-001\n\nProse-only historical record.\n", encoding="utf-8")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(code == 0, "T07 prose-only legacy record never blocks a session", f"exit {code}")
    check(
        {"REPORT_FRONT_MATTER_MISSING", "CONTINUITY_SECTION_MISSING"} <= codes(envelope),
        "T07 legacy structure gaps still reported (as warnings)",
    )
    check(severities(envelope) == {"warning"}, "T07 legacy findings are warnings only")


@scenario("duplicates")
def test_competing_state(repo: Path) -> None:
    write_report(repo, commit_report=False)
    (repo / "STATE.json").write_text("{}\n", encoding="utf-8")
    (repo / "harness" / "state").mkdir()
    (repo / "harness" / "state" / "progress.json").write_text("{}\n", encoding="utf-8")
    commit_all(repo)
    code, _, _, envelope = run_tool(["--repo", str(repo), "--check-duplicates"])
    check(code == 1, "T08 competing state stores exit 1 with --check-duplicates", f"exit {code}")
    check("COMPETING_STATE_FOUND" in codes(envelope), "T08 competing state store detected")
    check(
        envelope is not None and any(r["report"] == "(workspace)" for r in envelope["data"]["reports"]),
        "T08 workspace findings are reported under a workspace entry",
    )
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    check(
        "COMPETING_STATE_FOUND" not in codes(envelope),
        "T08 competing stores are ignored without the explicit flag",
        str(codes(envelope)),
    )


@scenario("handoff")
def test_handoff(repo: Path) -> None:
    head = git(repo, "rev-parse", "HEAD")
    write_report(repo, head=head, commit_report=False)
    commit_all(repo)
    code, _, _, envelope = run_tool(["--repo", str(repo), "--expect-head", head])
    check(code == 0, "T09 handoff at the expected commit exits 0", f"exit {code}")
    code, _, _, envelope = run_tool(["--repo", str(repo), "--expect-head", "0" * 40])
    check(code == 1, "T09 unknown expected commit exits 1", f"exit {code}")
    check("EXPECTED_HEAD_MISSING" in codes(envelope), "T09 unknown handoff commit reported")
    newer = commit(repo, "next.txt", "next\n", "commit after handoff")
    write_report(repo, head=head, commit_report=False)
    code, _, _, envelope = run_tool(["--repo", str(repo), "--expect-head", head])
    check("EXPECTED_HEAD_MISMATCH" in codes(envelope), "T09 workspace not at the handoff commit reported")


@scenario("accepted")
def test_accepted_delivery_branch_merged(repo: Path) -> None:
    """Regression: a mission whose delivery branch was merged must not block main.

    Setup (mirrors post-merge closure): create a delivery branch, register an
    `accepted` report at the branch tip, merge the branch back into `main` with
    --no-ff, then make a documentation-only commit after the merge. Run from
    `main`: the closed record must be historical, its Git-anchor findings must
    remain visible as warnings, and the workspace must not be attributed to it.
    """
    git(repo, "checkout", "--quiet", "-b", "delivery/mission-004")
    commit(repo, "implementation.txt", "delivered work\n", "feat: deliver the mission")
    head = git(repo, "rev-parse", "HEAD")
    write_report(repo, head=head, status="accepted", outcome="Accepted",
                 stage="Complete — accepted and integrated", commit_report=True)
    git(repo, "checkout", "--quiet", "main")
    git(repo, "merge", "--no-ff", "--quiet", "-m", "merge delivery branch", "delivery/mission-004")
    commit(repo, "docs/closure.md", "closure notes\n", "docs: post-merge closure note")
    code, _, _, envelope = run_tool(["--repo", str(repo)])
    report = envelope["data"]["reports"][0] if envelope else {}
    check(code == 0, "T13 post-merge closure on main exits 0", f"exit {code}")
    check(
        envelope is not None
        and envelope["ok"] is True
        and envelope["data"]["summary"]["error_findings"] == 0,
        "T13 no error findings remain after integration",
    )
    check(
        report.get("historical") is True,
        "T13 accepted record is classified as historical",
    )
    reported = set(codes(envelope)) if envelope else set()
    check(
        "BRANCH_DIVERGED" in reported and "HEAD_DRIFT" in reported,
        "T13 divergences remain visible as warnings",
        str(sorted(reported)),
    )
    severities_by_code: dict[str, set[str]] = {}
    for f in report.get("findings", []):
        severities_by_code.setdefault(f["code"], set()).add(f["severity"])
    check(
        severities_by_code.get("BRANCH_DIVERGED") == {"warning"}
        and severities_by_code.get("HEAD_DRIFT") == {"warning"},
        "T13 BRANCH_DIVERGED and HEAD_DRIFT are warnings, not errors",
        str(severities_by_code),
    )
    resolved = report.get("resolved", {})
    check(
        str(resolved.get("worktree_anchor", "")).startswith("skipped (historical record"),
        "T13 workspace is not attributed to the accepted mission",
        str(resolved.get("worktree_anchor")),
    )
    check(
        "worktree_dirty" not in resolved,
        "T13 no workspace evidence is recorded for the closed record",
    )


def test_input_validation() -> None:
    root = Path(tempfile.mkdtemp(prefix="continuity-check-input-"))
    try:
        code, _, _, envelope = run_tool(["--repo", str(root)])
        check(
            code == 2 and envelope is not None and envelope["error"]["code"] == "INVALID_INPUT",
            "T10 non-repository --repo exits 2 with INVALID_INPUT",
            f"exit {code}",
        )
        code, _, _, envelope = run_tool(["--repo", str(root / "missing")])
        check(
            code == 2 and envelope is not None and envelope["error"]["code"] == "INVALID_INPUT",
            "T10 missing --repo directory exits 2 with INVALID_INPUT",
        )
        code, _, _, envelope = run_tool(["--max-hypotheses", "not-a-number"])
        check(
            code == 2 and envelope is not None and envelope["error"]["code"] == "INVALID_INPUT",
            "T10 invalid argument value exits 2 with a JSON envelope",
        )
        code, out, _, _ = run_tool(["--version"])
        check(code == 0 and out.strip() == "continuity-check 0.1.0", "T10 --version prints the contract version")
        code, out, _, _ = run_tool(["--help"])
        check(code == 0 and "--expect-head" in out, "T10 --help documents the interface")
    finally:
        shutil.rmtree(root, ignore_errors=True)


@scenario("determinism")
def test_determinism(repo: Path) -> None:
    write_report(repo)
    commit(repo, "drift.txt", "drift\n", "commit after report")
    first = run_tool(["--repo", str(repo)])[1]
    second = run_tool(["--repo", str(repo)])[1]
    strip = lambda raw: json.loads(raw)["data"]["reports"]
    check(strip(first) == strip(second), "T11 repeated runs produce identical report data (deterministic)")


@scenario("contract")
def test_contract_examples(repo: Path) -> None:
    write_report(repo)
    code, _, _, envelope = run_tool(["--json", "--repo", str(repo)])
    check(
        code == 0 and envelope is not None and envelope["ok"] is True and "findings" in envelope["data"]["reports"][0],
        "T12 contract example clean-repo: exit 0, ok:true, findings present",
    )
    code, _, _, envelope = run_tool(["--repo", str(repo), "--expect-head", "0" * 40])
    check(
        code == 1
        and envelope is not None
        and envelope["error"]["code"] == "PRECONDITION_FAILED"
        and "EXPECTED_HEAD_MISSING" in codes(envelope),
        "T12 contract example handoff-mismatch: exit 1, PRECONDITION_FAILED, EXPECTED_HEAD_MISSING",
    )
    with tempfile.TemporaryDirectory(prefix="continuity-check-plain-") as plain:
        code, _, _, envelope = run_tool(["--repo", plain])
        check(
            code == 2 and envelope is not None and envelope["error"]["code"] == "INVALID_INPUT",
            "T12 contract example not-a-repo: exit 2, INVALID_INPUT",
        )


def main() -> int:
    if not TOOL.is_file():
        print(f"FAIL tools/continuity-check not found at {TOOL}", file=sys.stderr)
        return 1
    tests = [
        test_clean_state,
        test_head_drift,
        test_interrupted_session,
        test_unreported_changes,
        test_branch_divergence,
        test_historical_and_recovery_records,
        test_legacy_record,
        test_competing_state,
        test_handoff,
        test_accepted_delivery_branch_merged,
        test_input_validation,
        test_determinism,
        test_contract_examples,
    ]
    for test in tests:
        try:
            test()
        except Exception as exc:  # noqa: BLE001 - a crashing test is a failure, not an abort
            bad(f"{test.__name__} raised {exc.__class__.__name__}: {exc}")
    print(f"{PASS_COUNT} passed, {FAIL_COUNT} failed")
    return 0 if FAIL_COUNT == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
