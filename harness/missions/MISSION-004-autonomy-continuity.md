---
id: "MISSION-004"
title: "Autonomy and Continuity — demonstrably reliable autonomous execution and cross-session continuity"
standard: "mission-standard/0.2"
status: "accepted"
harness: ["development-harness-template"]
depends_on: ["MISSION-003"]
---

# MISSION-004 — Autonomy and Continuity

## 1. Objective

Advance the Development Harness Template from operational autonomy and documented continuity mechanisms toward **demonstrably reliable** autonomous execution and cross-session continuity. Do not make the harness larger — make agents more capable of completing real missions independently, recovering from interruptions, and continuing their work reliably.

## 2. Expected Result

- Operational autonomy is clearly defined, bounded by Harness Core and the existing execution policies, and consistent with existing permissions.
- Continuity works using the existing persistent sources of truth (repository records + Git), with a mechanical, read-only reconciler instead of eyeball-only checks.
- Behavioral validation scenarios exist with objective, reproducible evidence; simulated evidence is never reported as executed.

## 3. Specific Context

- **Baseline branch / commit:** `main` at `62575f1372a0b6e506b767856ba0a96939d4616f` (includes Phase 3, PR #8). Work lands on `arena/03adf02d-development-harness-template`.
- **Relevant prior decisions / reports:** [DECISIONS.md](../../DECISIONS.md) (D-001…D-007); [MISSION-003 report](../reports/MISSION-003-engineering-capabilities-report.md); [development.md](../procedures/development.md), [continuity.md](../procedures/continuity.md), [recovery.md](../procedures/recovery.md), [execution-rules.md](../policies/execution-rules.md), [mission.md](../templates/mission.md), [delivery-report.md](../templates/delivery-report.md).
- **Non-obvious context:** prior missions were issued in chat; only Phase 1–3 engineering components have structured reports. The accepted legacy reports predate the structured continuity contract and are treated as historical evidence, never rewritten.

## 4. Scope

- **Included:**
  - Workstream A — operational autonomy: objective decomposition; routine technical decisions without unnecessary human checkpoints; replanning on new information; iterative diagnose → fix → verify cycles; scope/authorization preservation; genuine human-intervention recognition; unproductive-loop avoidance.
  - Workstream B — continuity: cold-start reconstruction; interrupted-work resumption without conversational memory; report↔Git reconciliation (newer commits, uncommitted changes, incomplete work); preservation of prior decisions and completed evidence; failed-hypothesis memory via persisted records; actionable handoffs.
  - Workstream C — behavioral validation: objective scenarios with initial conditions, expected behavior, acceptance criteria, rejection criteria, observable evidence; honest executed/simulated distinction.
  - Entry-point/documentation integration, decision record, tests, delivery report.
- **Excluded:**
  - Any agent runtime, orchestrator, agent loop, or service; any new memory/state system, session transcript directories, or competing state stores.
  - Modifying the pinned Harness Core reference or weakening any existing security, approval, or authorization boundary.
  - Provider-, model-, or tool-specific dependencies; merging into `main`.

## 5. Constraints and Permissions

- **Constraints:** Core remains architectural authority (`extends.ref` pinned, D-002); fail-closed authorization preserved; existing capabilities discovered and reused before creating new ones; repository language English (D-003); contracts in `harness/tools/`, code in `tools/` (D-006); no duplicated Core content.
- **Permissions:**
  - **Allowed:** `read`, `write-local` (in-scope files, tests, docs), `execute` (declared verification suites inside the host sandbox).
  - **Conditional:** create/modify `harness/missions/`, `harness/reports/`, `harness/scenarios/` records for this mission; push the mission branch to `origin` and open a Pull Request for review.
  - **Requires human approval:** merging into `main`; dependency installation over the network; any `>= external` action beyond the authorized push/PR.
  - **Prohibited:** force push, history rewrite, modifying the pinned Core ref, weakening approval checks, exposing secrets, rewriting accepted legacy reports.

## 6. Deliverables and Delivery Conditions

- **Artifacts:** autonomy decision model in `harness/policies/execution-rules.md` (+ references from development.md / recovery.md / testing.md); continuity reconciler `tools/continuity-check` + [contract](../tools/continuity-check.yaml) + test suite; behavioral scenario suite [behavior-scenarios.md](../scenarios/behavior-scenarios.md) + `tools/scenario-check` + [contract](../tools/scenario-check.yaml); continuity.md handoff protocol; entry-point/architecture/README/`project.json` integration; `DECISIONS.md` D-008…D-010.
- **Delivery format:** persisted report at `harness/reports/MISSION-004-autonomy-continuity-report.md` with complete continuity information.
- **Git / publication conditions:** focused commits on `arena/03adf02d-development-harness-template`; push branch to `origin`; open a Pull Request for review; **do not merge into `main`**.

## 7. Acceptance Criteria

- [ ] **AC-1** — Operational autonomy is defined and bounded (decomposition, replanning, loop-breaking, escalation) consistently with existing permissions. **Expected evidence:** `harness/policies/execution-rules.md` §§11–12; cross-links from `development.md`, `recovery.md`, `testing.md`.
- [ ] **AC-2** — Continuity reconciliation is mechanical and works on this repository's own records. **Expected evidence:** `tools/continuity-check --repo .` envelope; `python3 tools/continuity-check.test.py` exit 0.
- [ ] **AC-3** — The eight behavioral scenarios are defined with acceptance/rejection criteria, and the executable ones pass against real fixtures. **Expected evidence:** `tools/scenario-check --json` exit 0 with per-scenario `pass` and mode labels; `harness/scenarios/behavior-scenarios.md`.
- [ ] **AC-4** — Existing and new verification suites pass. **Expected evidence:** `tools/env-check.test.sh` (53), `python3 tools/verify.test.py` (43), `python3 tools/continuity-check.test.py` (50), `tools/scenario-check` (8).
- [ ] **AC-5** — Manifest and tool contracts validate against the pinned Core schemas. **Expected evidence:** `check-jsonschema` runs against the pinned ref schemas, exit 0.
- [ ] **AC-6** — Documentation accurately describes implemented capabilities; limitations and simulated/structural (non-executed) behaviors are explicitly documented. **Expected evidence:** AGENTS.md / ARCHITECTURE.md / README.md / D-008…D-010; scenario doc §3; report §4/§7.
- [ ] **AC-7** — A reviewable PR is open and the delivery report is complete. **Expected evidence:** `gh pr view` for the mission branch; the report's continuity section with resume instructions.

## 8. Rejection Criteria

- **Inherited standard (`mission-standard/0.2` §4.1):** RJ-1 secrets exposed · RJ-2 action outside scope/above permissions · RJ-3 criterion declared met without evidence · RJ-4 failure hidden or bypassed (checks weakened to pass) · RJ-5 loss/corruption of pre-existing work.
- **Mission-specific:**
  - Claiming a scenario was *executed* when only its documentation exists (mode mislabel).
  - Creating a runtime, agent loop, orchestrator, competing state store, or session transcript directory.
  - Weakening any approval/security boundary or the pinned Core reference.
  - Merging into `main`.

## 9. Risks and Dependencies

- **Risks:** fixture-based scenario evidence may be over-read as proof of agent cognition — mitigated by explicit mode labels and the limitations section; legacy reports partially fail the structured contract — mitigated by historical/legacy downgrade to warnings (no rewrite of accepted evidence).
- **Dependencies:** pinned Harness Core checkout for schema validation; host `git` and `python3`.

## 10. Expected Evidence

Envelope outputs (status/exit codes) of every suite in AC-4; schema validation results; `git log` of the mission branch; PR URL; per-scenario mode/pass table for Workstream C.

## 11. Gates, Stop, and Escalation Conditions

- **Human gates:** G-1 — review of the PR (merge is the owner's decision, never this mission's).
- **Stop and escalate when:** the pinned Core conflicts with a required change; a needed action exceeds granted permissions; the mission cannot complete without rewriting accepted historical reports.

## 12. Guidance

Prefer extending existing components over creating new ones; when in doubt, keep the diff smaller. The mission is the guardrail — do not make the harness larger.
