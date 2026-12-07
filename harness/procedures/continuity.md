---
id: "continuity"
summary: "Preserve and recover operational mission state across sessions and agents using existing repository records and Git state plus tools/continuity-check, without creating a second memory system."
when_to_use: "At session start when resuming or checking repository state, before pausing/blocking/escalating mid-mission, and at mission delivery so another agent or human can continue without prior chat memory."
risk: "write-local"
inputs:
  - "Repository continuity sources: AGENTS.md, DECISIONS.md, harness/missions/, harness/reports/, and live Git state (git status, git diff, git log)."
  - "Current mission context, execution evidence, decisions, recovery attempts, and publication/file permissions (execution-rules.md)."
outputs:
  - "On resume: a reconciled operational understanding of where work stands, what is verified, what failed previously, and the exact next action."
  - "On handoff or completion: an updated, concise continuity record (in harness/reports/ when authorized, or in the structured delivery report) covering all operational state needed to resume."
checks:
  - "No parallel state directory or competing memory file (such as .state/, MEMORY.md, or session logs) was created."
  - "Documented state was reconciled against live Git status, diff, and commit history before resuming edits — by running tools/continuity-check --repo . and reading its per-report `resolved` evidence, not by eye only."
  - "All twelve operational continuity elements (active mission through resume instructions) are accounted for concisely without turning records into execution diaries."
---

# Continuity mechanism

## 1. Architectural principle — reuse existing records, never create a second memory system

This Harness already defines persistent sources of truth ([ARCHITECTURE.md](../../ARCHITECTURE.md) §7; [DECISIONS.md](../../DECISIONS.md) D-004; Core `HARNESS_STANDARD.md` §9). Continuity operates **exclusively through those existing structures** plus live Git state:

| Existing structure | Continuity role |
|---|---|
| [AGENTS.md](../../AGENTS.md) (`Current state and resume`) | Entry-point pointer to current repository milestones and resume order |
| [DECISIONS.md](../../DECISIONS.md) | Durable architectural decisions (`D-NNN`) binding across all missions |
| `harness/missions/MISSION-NNN-slug.md` ([mission.md](../templates/mission.md)) | Persisted mission intent, scope, constraints, permissions, and acceptance criteria |
| `harness/reports/MISSION-NNN-slug-report.md` ([delivery-report.md](../templates/delivery-report.md)) | Persisted execution evidence, limitations, and the structured **Continuity State and Next Steps** handoff block |
| Live Git workspace (`git status`, `git diff`, `git log`, branch/remotes) | Ground truth of committed and uncommitted file state |
| `tools/continuity-check` + `harness/tools/continuity-check.yaml` | Read-only mechanical reconciliation of every discovered report against Git reality (exit 0 ok / 1 drift / 2 invalid input); the executable companion of this procedure |

**Prohibition:** do **not** create `harness/state/`, `harness/continuity/`, `STATE.json`, `MEMORY.md`, scratchpad journals, or per-turn transcript logs. Two competing state systems drift apart and confuse future agents.

## 2. Resuming work in a new session (recovery protocol)

Any compatible agent starting cold can reconstruct operational state in five read-only steps:

1. **Read governing context in priority order:** [AGENTS.md](../../AGENTS.md) → [ARCHITECTURE.md](../../ARCHITECTURE.md) → [DECISIONS.md](../../DECISIONS.md).
2. **Locate active or latest mission records:** check `harness/missions/` and the most recent report(s) in `harness/reports/`, reading Section 9 (`Continuity State and Next Steps`) plus `Known Limitations` and `Problems Encountered`.
3. **Reconcile records against live Git and environment reality:**
   - Run `tools/continuity-check --repo .` (optionally `--expect-head <sha>` when a handoff named a target commit) **first**. It classifies every discovered report (legacy / structured / historical vs. latest), verifies declared branch, base and head commits, chronology, and working-tree consistency, and names newer commits, uncommitted changes, and incomplete work. Exit 1 with findings is the drift you must resolve before resuming; treat `error` findings as blocking, `warning` findings as informational (they annotate legacy records and registration commits).
   - When remote access is available, run `git fetch origin --prune` first so remote branch commits from prior sessions are visible before inspecting history.
   - Run `git status --short --branch`, `git log -n 5 --oneline --decorate`, and `git diff --stat`, plus [verify-environment.md](verify-environment.md) (`tools/env-check.sh --path . --json`).
   - If the workspace has uncommitted changes or local/remote commits newer than the latest report, **live Git/files are ground truth for what exists on disk**, while `DECISIONS.md` and the active mission govern intent and boundaries. Synchronize tracking refs non-destructively (never discarding local edits); if changes look interrupted mid-edit, follow [recovery.md](recovery.md) ("Recovery after interruptions").
4. **Honor prior evidence and ruled-out attempts:** note which verifications already passed, which failed, and which recovery hypotheses were already tried and rejected so the new session never repeats a known dead end.
5. **Resume at the exact workflow stage:** enter [development.md](development.md) at the stage indicated by the reconciled state (e.g., §4.2 discovery for a fresh mission, §4.4/§4.5 for partial implementation, §4.6/[recovery.md](recovery.md) for a failing check, or await human action if still `Blocked`/`Escalated`).

## 3. Operational information that must be preserved

Whether recording an `in-progress` / `blocked` checkpoint or a completed delivery, capture the twelve operational elements below concisely through the sections of [delivery-report.md](../templates/delivery-report.md) (consolidated in its Section 9 handoff block):

| # | Operational element | What to record (concise & factual) | Where it lives in `delivery-report.md` |
|---|---|---|---|
| 1 | **Mission in progress** | Mission ID / title (or chat mission summary) and lifecycle status (`in-progress`, `blocked`, `awaiting-review`, `accepted`) | Front matter + §9 |
| 2 | **Objective and scope** | Expected outcome plus active included/excluded boundaries (link to `harness/missions/` when persisted) | §1 (and linked mission file) |
| 3 | **Current state** | Exact stage in [development.md](development.md) (`Complete`, `Blocked at §4.6`, `Awaiting review`, etc.) and working-tree cleanliness | §1, §8, §9 |
| 4 | **Completed work** | Verified deliverables and acceptance criteria already satisfied | §2, §3, §9 |
| 5 | **Changes made** | Files created/modified/removed, branch, base commit, and commit SHAs (or `uncommitted` status) | §2, §8 |
| 6 | **Important decisions** | Technical choices and trade-offs taken during the mission (plus `D-NNN` reference if architectural) | §2 / §9 (`DECISIONS.md` if architectural) |
| 7 | **Tests executed and results** | Exact commands, exit codes, counts, and `Approved / Failed / Not Executed / Not Applicable` verdicts | §5 |
| 8 | **Problems encountered** | Real defects, conflicts, or environmental issues observed and whether resolved or open | §6 |
| 9 | **Recovery attempts already tried** | Hypotheses tested, fixes attempted, and why failed ones were ruled out | §6, §9 |
| 10 | **Blockers and limitations** | External blockers, missing approvals/resources, unexecuted checks, and host limits | §4, §7, §9 |
| 11 | **Pending work** | Concrete remaining criteria, unintegrated changes (uncommitted/unpushed/unmerged), or follow-up tasks | §8, §9 |
| 12 | **Resume instructions** | Minimal ordered steps (files to read, branch/commit to verify, commands to run first) for the next agent | §9 (`How to resume`) |

## 4. How and when to record continuity (anti-diary and non-overwrite discipline)

- **Write state snapshots, not chronological diaries:** replace outdated status fields of the **active** mission when it progresses (`in-progress` → `blocked` → `accepted`) instead of appending tool-by-tool narratives. Keep only information another agent actually needs to act safely.
- **Never overwrite newer work, prior completed reports, or accepted decisions:**
  - Completed reports of earlier missions (`accepted`) are historical evidence — never rewrite or overwrite them (append an explicit addendum only when a mission authorizes correcting historical documentation).
  - Accepted entries in [DECISIONS.md](../../DECISIONS.md) are never silently edited or downgraded; changing a decision requires recording a new authorized `D-NNN` that marks the prior one superseded.
  - Before updating an active report or workspace file, reconcile against `git status`, `git diff`, and `git log` (including `origin/<branch>` when reachable) so commits, edits, or human decisions made more recently than the last snapshot are preserved and incorporated, never clobbered.
- **Respect mission file and Git permissions ([execution-rules.md](../policies/execution-rules.md) §§5–6):**
  - *When persisted records are in scope / authorized:* create or update `harness/missions/MISSION-NNN-slug.md` ([mission.md](../templates/mission.md)) and `harness/reports/MISSION-NNN-slug-report.md` ([delivery-report.md](../templates/delivery-report.md)); update `AGENTS.md` (`Current state and resume`) only when repository-wide capabilities or milestones change.
  - *When the mission is lightweight, chat-only, or restricts creating/committing report files:* do **not** create unauthorized files under `harness/missions/` or `harness/reports/` — include the complete structured handoff (`delivery-report.md`, including all 12 items above) directly in the final mission report so the user or next session has the full state.
- **Never store secrets in continuity records (`RJ-1`):** reference credentials by variable name only and redact sensitive output.

## 5. Handoff protocol (session N → session N+1)

A correct handoff makes a session independently resumable by a different agent. The outgoing session delivers it; the incoming session verifies it.

**Outgoing session (before pausing, blocking, or delivering):**

1. Commit (if authorized) or explicitly record all verified work, then write/update the delivery report (or, for restricted missions, the structured handoff in the final message).
2. Fill every Section 9 continuity element — especially **Pending work** (exact remaining steps) and **How to resume** (ordered steps, branch, expected `HEAD`, first command to run).
3. Record ruled-out recovery hypotheses verbatim so the next agent does not repeat them.
4. Confirm the continuity record is **committed or clearly marked uncommitted** in the record itself (`head_commit:`), so the next session can distinguish "work exists" from "work merely described".

**Incoming session (cold start):**

1. Read governing context (step 1 of §2), then locate the latest report.
2. Run `tools/continuity-check --repo . --expect-head <sha-from-handoff>` when the handoff named a commit. Match = clean start; mismatch = the workspace drifted (see scenario 3 in [harness/scenarios/behavior-scenarios.md](../scenarios/behavior-scenarios.md)); resolve before trusting the record.
3. Resume at the reported stage; if the check reports drift, follow the findings — they name the exact files, commits, and chronology problems.
4. Re-run the verification suites before building on top of prior results.

A handoff is **complete** when the next session can, without conversational memory, name the objective, verify the baseline, know what was tried and failed, and perform the exact next action — and **actionable** when each of those has objective evidence in the persisted record or Git.

## Known pitfalls

- Trusting the last report blindly without checking `git status` and `git log` for uncommitted or post-report changes.
- Omitting failed recovery hypotheses when stopping on a blocker, causing the next agent to repeat the exact same broken approach.
- Creating ad-hoc `TODO.md`, `NOTES.md`, or `STATE.md` files in the root that compete with `harness/reports/` and `AGENTS.md`.
- Turning `harness/reports/` into hundred-line chronological transcripts instead of crisp, verifiable operational state.

## Recovery from errors

- Report and Git history disagree → treat `git log` + working tree as factual file state, note the drift in the updated continuity block, and verify environment/tests fresh before making further edits.
- Interrupted workspace has half-applied edits with no report entry → run `git diff` and [project-discovery.md](project-discovery.md) / [recovery.md](recovery.md) to assess whether the partial change is valid and testable before deciding to complete it or escalate.
