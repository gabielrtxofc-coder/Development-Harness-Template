---
id: MISSION-001
title: Development Harness Template foundation
standard: mission-standard/0.2
status: accepted
harness: [development-harness-template]
depends_on: []
---

# MISSION-001 — Development Harness Template foundation

> **Source:** issued by the owner in chat on 2026-12-04. This record condenses the issued mission faithfully for persistence and continuity; the chat message is the original wording. Path mapping per [DECISIONS.md](../../DECISIONS.md), D-004.

## 1. Objective

Establish the architectural and operational foundation of the Development Harness Template: a coherent, minimal, extensible base that subsequent missions can progressively implement and improve. The harness must specialize Harness Core — the authoritative foundational harness — for software development, without recreating, copying or forking foundational capabilities the Core already provides.

## 2. Expected result

A repository that provides agents with the operational entry point, identity, architecture documentation and continuity mechanisms of the harness, such that a future agent can understand what was implemented, how the harness relates to the Core, and how to continue. The foundation is not the implementation of every planned capability.

## 3. Context

- Harness Core (`gabielrtxofc-coder/Harness-Core`) is the mandatory architectural reference: inspect its structure, documentation and inheritance mechanism before deciding anything; preserve its inheritance model; never recreate foundational capabilities.
- Future projects will use this repository as their development environment.
- The repository contained only a title-only `README.md` at mission start.

## 4. Scope

**Inside:** repository inspection; Core investigation; relationship and inheritance mechanism; initial architecture; operational entry point; identity/configuration mechanism; minimal initial structure; architectural documentation; validation; persistent report; dedicated commit.
**Outside:** implementing the Testing/Verification, Code Review and Debugging capabilities; creating a Harness Library; runtime code, external services, databases, agents or orchestration; opening a Pull Request; modifying Harness Core.

## 5. Constraints

- Do not modify Harness Core; do not fork or independently reimplement its capabilities.
- No unnecessary external services; no paid APIs; no model-specific dependencies without justification.
- Do not create empty directories or speculative infrastructure.
- No destructive repository operations; no secrets in files or reports.
- The existing repository conventions and the authoritative Core architecture take precedence over speculative implementation preferences.

## 6. Permissions

- Allowed: `read`, `write-local`, `execute` (host sandbox), plus git commit/push on the mission branch — explicitly authorized by the mission's Git protocol (section 9).
- Requires approval: actions beyond the mission branch; destructive operations.
- Prohibited: opening a Pull Request; modifying Harness Core.

## 7. Deliverables

- `AGENTS.md` — operational entry point for agents.
- `harness/harness.yaml` — identity/inheritance manifest (or an equivalent, justified configuration).
- Initial architecture documentation and a decision record.
- Minimal directory structure accommodating future engineering capabilities.
- `harness/reports/MISSION-001-foundation-report.md` — persistent mission report (mapped from the protocol's `reports/missions/M001-foundation.md`; DECISIONS.md, D-004).
- A dedicated Git commit for the mission.

## 8. Acceptance criteria

- [x] AC-1 — The existing repository has been inspected. **Evidence:** report (Environment/inspection).
- [x] AC-2 — Harness Core investigated as architectural authority, or limitations documented. **Evidence:** report (Core investigation).
- [x] AC-3 — Relationship between Core and this harness clearly established. **Evidence:** ARCHITECTURE.md §2.
- [x] AC-4 — Inheritance mechanism consistent with the Core architecture. **Evidence:** manifest validated against the Core schema at the pinned ref (`command`).
- [x] AC-5 — Initial architecture documented. **Evidence:** ARCHITECTURE.md.
- [x] AC-6 — Primary agent entry point exists and is useful. **Evidence:** AGENTS.md.
- [x] AC-7 — Identity/configuration mechanism established where justified. **Evidence:** harness/harness.yaml (validated).
- [x] AC-8 — Repository structure minimal and coherent. **Evidence:** tree in the report.
- [x] AC-9 — No unnecessary foundational capabilities duplicated. **Evidence:** report (Decisions); inheritance by reference.
- [x] AC-10 — Structure can support subsequent engineering capabilities. **Evidence:** ARCHITECTURE.md §4.
- [x] AC-11 — Documentation consistent and free of contradictions. **Evidence:** link/consistency checks in the report (`command`).
- [x] AC-12 — All relevant validation checks pass, or failures documented. **Evidence:** validation outputs in the report (`command`).
- [x] AC-13 — Repository left in a clean, understandable state. **Evidence:** git status/diff review in the report.

## 9. Evidence required

Embedded in AC-1 to AC-13: `command` outputs (validation, checks, git), `file` references (paths + commit), `decision` entries (DECISIONS.md D-001 to D-005), `reference` (Core documents at the pinned ref).

## 10. Gates

None. (The mission does not define human gates; no Pull Request is opened.)

## 11. Stop conditions and escalation

- A required resource or repository cannot be accessed.
- An architectural decision conflicts with an authoritative Core specification.
- A necessary operation exceeds available permissions; a material scope change becomes necessary; a critical decision cannot be resolved safely.
- Routine technical decisions within the mission do **not** require approval.

## 12. Rejection criteria

- Standard (MISSION_STANDARD.md, section 4.1).
- Specific: a partially completed acceptance checklist represented as a successful mission; foundational capabilities recreated or forked instead of inherited; an invented inheritance mechanism.

## 13. Guidance

- Ten engineering principles govern implementation decisions (outcome-orientation, autonomy, verification, continuity, agent independence, separation of responsibilities, minimal complexity, extensibility, transparency, practicality).
- Optimize for actual engineering capability, not for number of files or apparent sophistication. Build the foundation correctly; keep it minimal; verify everything; preserve continuity.
