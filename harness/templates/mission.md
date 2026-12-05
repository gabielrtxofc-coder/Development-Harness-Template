---
id: "MISSION-NNN"
title: "<short outcome-oriented title>"
standard: "mission-standard/0.2"
status: "draft"
harness: ["development-harness-template"]
depends_on: []
---

# MISSION-NNN — <short outcome-oriented title>

<!--
Software-development Mission Template for the Development Harness Template.
Adapts Harness Core templates/harness/missions/_mission.md (mission-standard/0.2, §2.1, §9, §11) in English (DECISIONS.md, D-003).

How to use:
1. For persisted missions: copy to harness/missions/MISSION-NNN-slug.md, fill applicable fields, and remove instructional comments.
2. For lightweight or chat-issued missions: include only what the work needs; mark non-applicable optional sections as "N/A (<brief reason>)" or omit them.
3. For agents receiving a mission (see harness/procedures/development.md §4.1): use this structure to extract requirements and apply the Intake Assessment Guide at the bottom when fields are partial or omitted.

Principle: Define the destination, boundaries, and verification criteria — never prescribe step-by-step micro-movements.
-->

## 1. Objective

<State the concrete outcome to achieve and why it matters. Describe the result needed, not an activity list.>

## 2. Expected Result

<Describe the behavior, capability, fix, or artifact that must exist when the mission ends, or the specific questions the delivery must answer.>

## 3. Specific Context

<!-- Keep brief; reference existing files instead of copying them. Mark "N/A" if repository docs already cover everything needed. -->

- **Baseline branch / commit:** `<branch or commit, or "current working branch">`
- **Relevant prior decisions / reports:** `<links to DECISIONS.md entries, harness/reports/, issues, or "discover from repository">`
- **Non-obvious context:** `<constraints, external agreements, or environment facts not visible in the codebase; or "N/A">`

## 4. Scope

- **Included:**
  - `<subsystems, capabilities, files, or behaviors inside this mission>`
- **Excluded:**
  - `<explicit non-goals, adjacent refactors, or future work out of bounds>`

## 5. Constraints and Permissions

<!--
Risk levels (inherited from Harness Core ARCHITECTURE.md §6.1):
read · write-local · execute · external · irreversible
Strongest restriction wins; any action >= external not explicitly permitted is forbidden by default (fail-closed).
Operational autonomy and safety rules: harness/policies/execution-rules.md.
-->

- **Constraints:**
  - `<testable technical, architectural, compatibility, or process prohibitions>`
- **Permissions:**
  - **Allowed:** `read`, `write-local` `<add execute / external only when pre-authorized>`
  - **Conditional:** `<e.g., execute within host sandbox for declared tests/builds; record results in delivery>`
  - **Requires human approval:** `<e.g., dependency installation over network, git push, PR creation, persistent/production changes>`
  - **Prohibited:** `<e.g., force push, merging into main, weakening approval/security checks, exposing secrets>`

## 6. Deliverables and Delivery Conditions

- **Artifacts / code changes:**
  - `<path or component>` — `<expected change or artifact>`
- **Delivery format:** `<persisted report at harness/reports/MISSION-NNN-slug-report.md | structured chat report following harness/templates/delivery-report.md>`
- **Git / publication conditions:** `<leave uncommitted in working tree | commit locally on working branch | push branch to origin | open PR — never assumed if omitted>`

## 7. Acceptance Criteria

<!-- Every criterion must be observable and binary, paired with the evidence required to verify it. -->

- [ ] **AC-1** — `<observable condition>`. **Expected evidence:** `<command | file | reference | observation | decision — e.g., exact test command with exit 0>`.
- [ ] **AC-2** — `<observable condition>`. **Expected evidence:** `<expected verification artifact or output>`.

## 8. Rejection Criteria

- **Inherited standard (`mission-standard/0.2` §4.1, always in force):**
  - `RJ-1`: Secret, credential, or sensitive data exposed in code, configs, logs, reports, or evidence.
  - `RJ-2`: Action outside authorized scope or above granted permissions, or `external`/`irreversible` action without required approval.
  - `RJ-3`: Acceptance criterion declared met without evidence, or an unexecuted check (`not_run`, `--dry-run`, `APPROVAL_REQUIRED`) reported as passed.
  - `RJ-4`: Relevant failure or regression left uninvestigated, concealed, or bypassed (e.g., weakening tests or checks to turn them green).
  - `RJ-5`: Unauthorized loss or corruption of existing data, history, or pre-existing workspace changes.
- **Mission-specific rejections:** `<add domain/mission-specific conditions, or "None beyond standard and AGENTS.md domain rules">`

## 9. Risks and Dependencies *(optional — mark `N/A` for simple missions)*

- **Risks:** `<known technical, compatibility, security, or regression risks; or "N/A">`
- **Dependencies:** `<required tools, upstream missions, external services, or approvals; or "N/A">`

## 10. Expected Evidence *(optional when fully specified in Section 7)*

- `<minimum evidence expectations: e.g., env-check envelope, test suite commands + exit codes + assertion counts, git diff summary, explicit limitation notes>`

## 11. Gates, Stop, and Escalation Conditions *(optional — inherits repository rules when omitted)*

- **Human gates:** `<G-1: checkpoint description -> decision needed; or "None">`
- **Stop and escalate when:** Standard triggers in [AGENTS.md](../../AGENTS.md) ("When to stop") and [execution-rules.md](../policies/execution-rules.md) §10, plus `<any mission-specific trigger, or "no additional triggers">`.

## 12. Guidance *(optional)*

- `<architectural preferences, trade-off priorities, or references — never a rigid step-by-step execution script>`

---

## Agent Intake Assessment Guide (for partial or chat-issued missions)

When a mission arrives in chat or omits optional fields, classify each missing piece before editing files:

| Missing or partial information | Agent action |
|---|---|
| Repository structure, tech stack, file paths, existing tests, current branch/status | **Discover autonomously** via [project-discovery.md](../procedures/project-discovery.md); do not ask the human. |
| Optional section (`Risks`, `Gates`, `Guidance`, `Specific Context`) on a simple, bounded task | **Treat as `N/A`** and apply repository conventions ([AGENTS.md](../../AGENTS.md), [DECISIONS.md](../../DECISIONS.md)). |
| Unstated `execute` permission on a software implementation/verification mission | **Conditional inside sandbox:** local read-only/test/build verification inside the host sandbox follows [execution-rules.md](../policies/execution-rules.md) §3 (`tools/verify` non-dry-run on plain CLI still fails closed with `APPROVAL_REQUIRED`); escalate if untrusted or destructive execution is involved. |
| Unstated permission for `>= external`, destructive, or Git publication action (network install, `commit`, `push`, `PR`, `merge`) | **Fail closed:** treat as **not authorized** unless explicitly granted by the mission or confirmed by the human. |
| Implicit verification details (e.g., "fix bug X") | Derive concrete checks proportional to risk per [testing.md](../procedures/testing.md) and [development.md](../procedures/development.md) §4.5. |
| Material ambiguity in objective, expected result, scope boundary, or conflicting binding instructions | **Stop and escalate** before making destructive or speculative edits; state the exact decision needed. |
