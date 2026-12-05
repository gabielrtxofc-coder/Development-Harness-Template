---
mission: "MISSION-NNN"
title: "<mission title or concise task name>"
standard: "mission-standard/0.2"
status: "<accepted | awaiting-review | blocked | rejected | cancelled>"
date: "YYYY-MM-DD"
branch: "<working branch name>"
base_commit: "<base commit SHA>"
head_commit: "<commit SHA, or 'uncommitted' when changes remain in working tree>"
---

# Delivery Report — MISSION-NNN — <title>

<!--
Software-development Delivery Template for the Development Harness Template.
Adapts Harness Core templates/harness/reports/_mission-report.md (mission-standard/0.2, §7) in English (DECISIONS.md, D-003).

How to use:
1. For persisted missions: save to harness/reports/MISSION-NNN-slug-report.md (bulk artifacts, if any, go to harness/reports/MISSION-NNN-slug/).
2. For chat-only or commit-restricted missions: present these sections directly in the final response without creating unauthorized report files.
3. Never replace concrete evidence with generic claims of success. Never include secrets or credentials; redact sensitive values.

Mandatory four-state evaluation taxonomy (use consistently in Sections 3 and 5):
- Approved       — Executed/verified and satisfied, backed by observable evidence.
- Failed         — Executed/evaluated and did not pass, or triggered a rejection criterion.
- Not Executed   — Applicable check/criterion was NOT run (including --dry-run inspection or APPROVAL_REQUIRED); never count as Approved.
- Not Applicable — Does not apply to this mission's scope or change type (include brief justification).
-->

## 1. Objective and Achieved Result

- **Mission objective:** `<what was requested and why>`
- **Outcome state:** `<Complete | Blocked | Escalated>`
- **Executive summary:** `<concise statement of what was achieved, verified, and left pending>`

## 2. Summary of Changes and Modified Components

<Brief architectural/technical overview of what changed and how the pieces fit together.>

| Path | Action (`created` \| `modified` \| `removed`) | Component / Responsibility |
|---|---|---|
| `<relative/path>` | `<action>` | `<what changed and why>` |

## 3. Acceptance Criteria Evaluation

| ID | Criterion | Verdict (`Approved` \| `Failed` \| `Not Executed` \| `Not Applicable`) | Evidence or Justification |
|---|---|---|---|
| `AC-1` | `<criterion summary>` | `<Approved \| Failed \| Not Executed \| Not Applicable>` | `<command + exit code + counts, file path, commit, or reason>` |

## 4. Failed, Unverified, and Rejection Criteria Check

- **Failed or Not Executed criteria:** `<detail each Failed or Not Executed item from Section 3 with impact and reason; or "None — all applicable criteria Approved">`
- **Rejection criteria audit (`RJ-1`–`RJ-5` and mission-specific):** `<explicit confirmation that no rejection criterion occurred (no exposed secrets, no out-of-scope/unauthorized action, no unverified claim, no hidden regression, no data/baseline loss), or exact record of what occurred and how it was handled>`
- **High-risk actions executed (`>= external`):** `<action and authorization reference; or "None">`

## 5. Tests and Verifications Executed

<!-- Separate config/syntax previews (e.g., tools/verify --dry-run -> Approved for config validation only) from actual check execution. Any check left not_run or blocked by APPROVAL_REQUIRED must be recorded as Not Executed unless executed and passed on its own runner row below. -->

| Verification / Suite | Exact Command | Verdict (`Approved` \| `Failed` \| `Not Executed` \| `Not Applicable`) | Exit Code | Objective Results |
|---|---|---|---|---|
| `<e.g., Environment readiness>` | `tools/env-check.sh --path . --json` | `<verdict>` | `<0 \| 1 \| 2 \| ->` | `<e.g., data.ready: true, 4 passed, 0 failed, 0 warnings>` |
| `<e.g., Verifier dry-run>` | `tools/verify --path . --dry-run --json` | `<verdict>` | `<code \| ->` | `<config inspection only; N checks listed as not_run>` |
| `<e.g., Test suite>` | `<exact runner command>` | `<verdict>` | `<code \| ->` | `<passed / failed / timed_out / error / not_run counts>` |

## 6. Problems Encountered and Corrections Applied

<!-- Record real defects, conflicts, or failures encountered during the mission and how they were resolved; or write "None encountered." -->

| Problem / Symptom | Root Cause | Correction & Re-verification |
|---|---|---|
| `<observed failure or conflict>` | `<confirmed cause>` | `<fix applied + check re-run confirming resolution>` |

## 7. Known Limitations and Remaining Risks

- **Verified facts vs. hypotheses:**
  - *Verified:* `<claims proven by command execution or direct file inspection in this session>`
  - *Hypotheses / unverified:* `<inferences or real-world scenarios not exercised in this session; or "None">`
- **Known limitations:** `<host/environment constraints (e.g., tools/verify APPROVAL_REQUIRED on plain CLI), unexecuted checks, or out-of-scope items; or "None">`
- **Remaining risks:** `<residual technical, compatibility, or operational risks; or "None identified">`

## 8. Repository Final State and Git References

- **Branch:** `<branch name>`
- **Base commit:** `<SHA>`
- **Commits created:** `<SHA + message, or "None (changes preserved uncommitted per mission constraints)">`
- **Remote / publication state:** `<pushed to origin/<branch> | local only | PR #N — never merge to main without authorization>`
- **Working tree & diff summary:** `<clean | modified/untracked files + git diff --stat summary; confirm pre-existing changes were preserved>`

## 9. Continuity State and Next Steps

<!-- Structured handoff block consumed by harness/procedures/continuity.md. Keep concise, factual, and operational — never a chronological session diary. -->

- **Active / completed mission:** `<MISSION-NNN or task identifier>` (`<status>`)
- **Current stage:** `<where work stands in harness/procedures/development.md — e.g., Complete / awaiting human review, or Blocked at §4.6>`
- **Completed work:** `<concise summary of verified deliverables>`
- **Key decisions:** `<significant technical choices made in this mission, plus DECISIONS.md IDs if any>`
- **Recovery attempts already tried:** `<if incomplete/blocked: hypotheses and fixes already tested and ruled out so the next session does not repeat them; otherwise "None pending">`
- **Blockers:** `<exact external blocker or human decision required; or "None">`
- **Pending work / next steps:** `<ordered actions for the human reviewer or next agent>`
- **How to resume:** `<exact minimal sequence: files to read, branch/commit to inspect, and verification commands to run first>`
