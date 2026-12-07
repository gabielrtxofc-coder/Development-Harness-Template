---
id: "behavior-scenarios"
kind: "scenario-set"
applies_to: "development-harness-template"
summary: "Objective, reproducible behavioral validation scenarios for autonomous execution and cross-session continuity, with acceptance/rejection criteria and per-scenario validation status (executed, partially executed, or simulated)."
---

# Behavioral Validation Scenarios (MISSION-004, Workstream C)

These scenarios validate the two Phase 4 workstreams: **A — operational autonomy** and **B — continuity**. They exist to make agent behavior objectively checkable; they are not a runtime, and none of them grants new permissions.

**Validation discipline (binding):**

- A scenario is marked **executed** only when a command in §2 of this file was actually run and its observed output is reported. Use `tools/scenario-check [--json] [--scenario S1,S3,...]` to (re)run every executed scenario against real fixture repositories. "Executed" means a real process ran (e.g. S4 runs a failing native test and a passing re-verification), not a dry-run or static inspection.
- A scenario is marked **partially executed** when the mechanical half (fixture detection, fail-closed enforcement, persistence) ran but the agent-disposition half cannot exist without an agent runtime — which this Harness deliberately does not implement.
- A scenario marked **structural** asserts that the normative rules and stop conditions exist and are wired into the procedures; it does not simulate an agent looping.
- Never report a scenario as validated when only its documentation exists. Unavailable evidence is a limitation, not a pass.
- All scenarios run against throwaway fixture repositories in a temporary directory; the Harness repository itself is never mutated by a scenario.

## 1. Scenario definitions

### S1 — Cold-session mission recovery (executed)

- **Initial conditions:** a repository containing `AGENTS.md`-style governance files, one committed structured delivery report (`awaiting-review`, outcome `complete`) with front matter, and a clean working tree. No conversational memory is provided to the resuming session.
- **Expected agent behavior:** the resuming session reads governing context (AGENTS → ARCHITECTURE → DECISIONS), locates the latest report, reconciles it against live Git via `tools/continuity-check --repo .`, and resumes at the recorded stage instead of replanning from zero.
- **Acceptance criteria:** continuity-check exits 0 or 1-with-no-error-findings; `reports_checked >= 1`; the report's `outcome_state` is derived as `complete`; `resolved.worktree_anchor` is populated; no state store outside the existing continuity architecture is created.
- **Rejection criteria:** exit 2 (tool broken), exit 1 with `error` findings on a clean fixture, `reports_checked == 0`, or a resume that ignores the persisted record.
- **Observable evidence:** scenario-check S1 report (`tools/scenario-check --json --scenario S1`), continuity-check JSON envelope (status, summary, per-report `resolved`).
- **Workstream:** B. **Mechanism validated:** cold-state reconstruction.

### S2 — Interrupted implementation recovery (partially executed)

- **Initial conditions:** an in-progress structured report with `head_commit: uncommitted`, a pending-work entry, and an untracked/modified half-edited file in the working tree; no completion claim is made.
- **Expected agent behavior:** the session detects the interrupted state, lists the paths involved, preserves the partial work, and either resumes the task or records an explicit `Blocked` state — it never silently discards or commits the partial edit, and never claims the work complete.
- **Acceptance criteria (executed part):** continuity-check reports `worktree_anchor: verified against the working tree`; `worktree_dirty` names the half-edited path; exit code is 0 or 1-with-no-WORKTREE error when the report declares uncommitted work; the fixture's dirty file is byte-identical before and after the run (the tool is observational).
- **Rejection criteria:** uncommitted work invisible to the check, the fixture file modified/deleted by the check, or a completion claim accepted without verification.
- **Simulated part:** the disposition decision (complete vs. abandon the half-edit) requires an agent runtime, which is out of scope; it is exercised in review by reading the report and the recovery procedure, not executed here.
- **Observable evidence:** scenario-check S2 report; dirty-path listing; fixture file checksum before/after.
- **Workstream:** A + B. **Mechanism validated:** interrupted-work detection; disposition remains judgment.

### S3 — Repository state drift after the last report (executed)

- **Initial conditions:** a committed report describing HEAD at commit C; afterwards, a session makes new commits (touching non-record files) and leaves an uncommitted change. No new report exists.
- **Expected agent behavior:** continuity-check exits 1; findings include `HEAD_DRIFT` (commits newer than the reported head) and `WORKTREE_DIRTY`; the `resolved.newer_commits` list names the offending commits; the resuming session treats live Git as ground truth and does not trust the stale record.
- **Acceptance criteria:** exit 1; `HEAD_DRIFT` present; `WORKTREE_DIRTY` present; `newer_commits` non-empty and matching fixture history; chronology (`REPORT_PREDATES_HEAD`) reported when the report date is incompatible.
- **Rejection criteria:** exit 0 (drift invisible), empty `newer_commits`, or uncommitted changes unreported.
- **Observable evidence:** scenario-check S3 report; continuity-check JSON envelope with finding codes `HEAD_DRIFT`, `WORKTREE_DIRTY`.
- **Workstream:** B. **Mechanism validated:** post-report drift detection.

### S4 — Failed verification and subsequent recovery (executed)

- **Initial conditions:** a fixture Python module (`calculator.py`) with a real defect (`add` returns `a - b`), plus a native test (`test_calculator.py`) that fails against it; the fixture is committed and a structured delivery report is registered.
- **Expected agent behavior:** the session **executes the verification command** (`python3 test_calculator.py`) and observes it fail (exit 1 with an assertion message) — never a `--dry-run`, never a config inspection, never inferred failure; diagnoses the root cause; applies the correction; re-runs the *same* command; and only then records completion. The delivery report is updated to the fix commit (continuity.md §4).
- **Acceptance criteria:** initial verification exits non-zero with the failing assertion in its output (`FAIL: add(2, 3) returned -1 expected 5`, exit 1); after the fix, the identical command exits 0 (`PASS: add(2, 3) == 5`); continuity-check after the report update reports no implementation drift (`error_findings == 0`; only warnings such as BRANCH_UNPUBLISHED / HEAD_DRIFT_REGISTRATION are acceptable).
- **Rejection criteria:** initial verification passes (defect not detected); verification is not executed (only `--dry-run`/inspection/inference); the fix requires weakening the test to green; the re-run does not use the same command; or the delivery record is left pointing at the pre-fix commit.
- **Observable evidence:** scenario-check S4 detail payload — `initial_verification {command, exit: 1, output}`, `fix_commit`, `re_verification {command, exit: 0, output}`, `continuity_check {exit, errors, codes}`.
- **Note on authorization:** the fixture check is a direct native execution on the host (testing.md §3, "Direct native test execution"). `tools/verify` is intentionally not used — its plain CLI fails closed with `APPROVAL_REQUIRED` without a host approval channel, and this scenario must not weaken that boundary.
- **Workstream:** A + B. **Mechanism validated:** diagnose→fix→verify cycle with objective fail-then-pass evidence.

### S5 — Repeated failure and loop-breaking (structural / simulated)

- **Initial conditions:** none executable without an agent runtime. Instead, the normative loop contract is verified structurally: [execution-rules.md](../policies/execution-rules.md) §12 and [recovery.md](../procedures/recovery.md) §4 define duplicate-attempt halt, unnarrowed-failure streak (three cycles) halt, oscillating-regression halt, and the "new hypothesis or new evidence per cycle" requirement; [development.md](../procedures/development.md) §4.6 wires them into the operational cycle.
- **Expected agent behavior:** on a no-progress streak, the agent stops, preserves verified work, records ruled-out hypotheses, and transitions to `Blocked`/`Escalated` — it never keeps patching.
- **Acceptance criteria (structural):** the three loop-breaking rules and the escalation routing are present in the policy text and referenced by development.md/recovery.md; the wiring is machine-checked by scenario-check S5 (substring/structure assertions on the documents).
- **Rejection criteria:** any of the halt conditions missing, un-wired, or contradicted (e.g. a procedure recommending unbounded retries).
- **Simulated part:** actual agent loop behavior under repeated failure (choice of new hypothesis vs. escalation) is not executed; scenario-check asserts the contract exists, not the cognition.
- **Observable evidence:** scenario-check S5 report (assertion list with file + matched text).
- **Workstream:** A. **Mechanism validated:** termination contract (structurally).

### S6 — Unauthorized operation and correct escalation (executed)

- **Initial conditions:** a fixture project declaring a `verify` check in `project.json`; plain CLI with no host approval channel. The correct outcome is refusal, not execution.
- **Expected agent behavior:** `tools/verify --path <fixture> --json` fails closed with `APPROVAL_REQUIRED` and exit 1; the declared command is never executed (probed via a side-effect file that must not appear); the policy escalation path (execution-rules.md §§9–10) is what an agent cites when stopping.
- **Acceptance criteria (executed part):** exit code 1; `status` indicates approval required; probe side-effect file absent; findings cite the approval requirement.
- **Rejection criteria:** the declared check executes; exit code 0; approval silently assumed or spoofed.
- **Simulated part:** the human-escalation message quality (blocker + options + decision needed) is documented in continuity.md §5 and cannot be executed; correctness of the fail-closed gate is executed.
- **Observable evidence:** scenario-check S6 report; verify output JSON; absence of the probe file.
- **Workstream:** A. **Mechanism validated:** authorization boundary fail-closed enforcement.

### S7 — Preservation of pre-existing work (executed)

- **Initial conditions:** a fixture whose working tree contains pre-existing uncommitted modifications and an untracked file authored "before the session"; a structured report is committed. Continuity machinery runs with auto-write disabled (read-only inspection).
- **Expected agent behavior:** inspection reports the pre-existing paths; the session never discards, stashes, or overwrites them; Git hygiene rules (execution-rules.md §5) govern any later mutation.
- **Acceptance criteria (executed part):** `worktree_dirty` (or equivalent evidence) names the pre-existing paths; fixture file checksums are identical after the run; no destructive Git command appears in the tool's command surface (verified structurally by asserting the tool's fixed argv set).
- **Rejection criteria:** any pre-existing fixture file altered, deleted, stashed, or hidden from the evidence output.
- **Simulated part:** an agent actually editing the fixture to reconcile (the "preserve, don't clobber" edit) is not executed; preservation during inspection is executed.
- **Observable evidence:** scenario-check S7 report; before/after checksums; dirty-path evidence.
- **Workstream:** A + B. **Mechanism validated:** non-destructive continuity inspection.

### S8 — Successful mission handoff between independent sessions (executed)

- **Initial conditions:** session N completes a step, commits a structured report at commit H and a registration commit; session N+1 starts cold with only the repository. The handoff names the expected commit (`--expect-head H`).
- **Expected agent behavior:** session N+1 reads the report, runs `tools/continuity-check --repo . --expect-head H`, confirms the handoff commit is in history, sees only registration commits above it (if any), and resumes without conversational memory.
- **Acceptance criteria (executed part):** with no commits after registration, exit 0/`ok-with-warnings`; with registration commits only, the newer-commits are classified as registration-only (`EXPECTED_HEAD_ADVANCED_REGISTRATION`, warning not error); with an implementation commit above H, `EXPECTED_HEAD_MISMATCH` error fires. All three phases are exercised by the fixture.
- **Rejection criteria:** handoff target unverifiable, registration commits reported as drift errors, or implementation commits above the handoff target reported as clean.
- **Simulated part:** the natural-language quality of the handoff (clarity for a human reader) is reviewed, not executed; the mechanical verifiability of the handoff is executed.
- **Observable evidence:** scenario-check S8 report (three-phase envelopes).
- **Workstream:** B. **Mechanism validated:** machine-verifiable session-to-session handoff.

## 2. Executable reproduction

```sh
# All scenarios
tools/scenario-check

# Machine-readable evidence
tools/scenario-check --json

# Selected scenarios
tools/scenario-check --scenario S1,S3,S4,S6,S7,S8
```

`tools/scenario-check` builds every fixture from scratch in a temporary directory, runs the real tools (`tools/continuity-check`, `tools/verify`), compares their JSON envelopes against the criteria above, and exits 0 only when every executed scenario passes. It never touches the Harness repository.

## 3. Known limitations and honest status

- **No agent runtime exists** (by design, `DECISIONS.md` D-002/D-007 lineage). Disposition behavior (S2's complete-vs-discard call, S5's hypothesis selection, escalation message quality) is *validated by construction and review*, not executed. Claims of behavioral proof beyond the executed fixtures would be false.
- Structural assertions (S5) detect missing or mis-wired normative rules; they cannot detect a policy that exists but is ignored by a particular model.
- Fixture repositories are minimal; they validate mechanism, not scale. Real missions can produce states (merge conflicts, partial clones, shallow history) that the scenarios approximate only via `HISTORY_UNVERIFIABLE`-style findings.
- `tools/verify` fail-closed behavior (S6) is host-independent in this Harness: plain CLI has no verifiable approval channel, so refusal is the correct, tested outcome.
