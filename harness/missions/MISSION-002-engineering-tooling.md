---
id: MISSION-002
title: Engineering procedures and tool contract foundation
standard: mission-standard/0.2
status: accepted
harness: [development-harness-template]
depends_on: [MISSION-001]
---

# MISSION-002 — Engineering procedures and tool contract foundation

> **Source:** issued by the owner in chat on 2026-12-04. This record condenses the issued mission faithfully for persistence and continuity; the chat message is the original wording.

## 1. Objective

Evolve the Development Harness Template from its initial architectural foundation into a minimally operational engineering environment: practical procedures for preparing and verifying a software development environment, plus the first automated Harness tool under an explicit Tool Contract, integrated with those procedures and verified end to end. The purpose is a working engineering cycle — prepare, verify, use a documented tool, interpret results, preserve evidence — not infrastructure for its own sake.

## 2. Expected result

- A practical environment preparation procedure and a practical environment verification procedure.
- At least one automated Harness tool with a documented Tool Contract (inputs, outputs, exit codes, failure conditions, dependencies, side effects, security considerations).
- Real integration: a procedure invokes the tool and interprets its result.
- Reproducible verification (including negative/invalid-input scenarios) demonstrating the implementation works.
- Persistent documentation and evidence sufficient for another compatible agent to understand and use the new capabilities.

## 3. Context

- The repository holds the MISSION-001 foundation (entry point, manifest, architecture, decisions, first mission records), already integrated into `main` via PRs #1/#2.
- Inherited standards at the pinned Core ref (`f734ee80dbc5…`): HARNESS_STANDARD §3/§6 (procedures), TOOL_CONTRACTS (contracts, envelope, closed error codes, CLI conventions), MISSION_STANDARD §2 (record locations), Core D-004 (host-first) and D-003 (simplicity criteria).
- MISSION-001's report recommended exactly this next mission: first procedures plus a first tool with contract, exercising the Tool Contract standard end to end (Core D-019 criterion (2)).

## 4. Scope

**Inside:** environment preparation and verification procedures under `harness/procedures/`; first automated tool (contract + implementation + tests) with real procedure integration; documentation/navigation updates; mission record, report, dedicated commit, push (no PR, no merge).
**Out:** additional engineering capabilities (code review, debugging, investigation playbooks); new agents/services/orchestration; modifying Harness Core; weakening security restrictions; merging into `main`.

## 5. Constraints

- Preserve the Core inheritance model; do not duplicate or redefine inherited standards; follow existing directory conventions.
- No unnecessary directories, empty files, placeholders, or speculative infrastructure; no paid services or new credentials; no secrets in logs/reports.
- Prefer portable, broadly available formats and tools; keep the implementation model/agent-independent.
- If a requirement cannot be implemented safely or consistently, explain the limitation rather than introducing an architecture-violating workaround.

## 6. Permissions

- Allowed: `read`, `write-local`, `execute` (host sandbox; local test fixtures incl. `git init` in temp dirs; tool runs).
- Requires approval: any network-reaching action beyond the session's normal remit (none required by this mission — no dependency installs, no external services).
- Prohibited: opening a Pull Request; merging into `main`; modifying Harness Core; destructive operations.

## 7. Deliverables

- `harness/procedures/prepare-environment.md` — environment preparation procedure.
- `harness/procedures/verify-environment.md` — environment verification procedure (invokes the tool).
- `harness/tools/env-check.yaml` — Tool Contract of the first automated tool.
- `tools/env-check.sh` — the tool (POSIX sh, read-only, deterministic).
- `tools/env-check.test.sh` — contract/behavior test suite (examples are tests).
- `harness/missions/MISSION-002-engineering-tooling.md` — this record.
- `harness/reports/MISSION-002-engineering-tooling-report.md` — persistent report with evidence.
- Updated: `AGENTS.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `README.md`.

## 8. Acceptance criteria

- [x] AC-1 — Repository architecture and inherited Core standards inspected before changing. **Evidence:** inspection outputs in the report.
- [x] AC-2 — New components follow established conventions. **Evidence:** procedure format per Core HARNESS_STANDARD §6 template; tool contract per TOOL_CONTRACTS; record locations per MISSION_STANDARD §2.
- [x] AC-3 — No unnecessary duplication of Core capabilities. **Evidence:** the tool complements (does not replace) the Host Capability Check; no inherited standard restated in full; DECISIONS.md D-006.
- [x] AC-4 — Implementation proportionate. **Evidence:** 3 operational files (tool, tests, contract) + 2 procedures; no frameworks/registries/abstractions.
- [x] AC-5 — Practical preparation procedure exists. **Evidence:** harness/procedures/prepare-environment.md (actionable table of resolutions by failure category with risk levels).
- [x] AC-6 — Practical verification procedure exists. **Evidence:** harness/procedures/verify-environment.md (envelope interpretation table, scripted mode, host check complement).
- [x] AC-7 — Procedures distinguish success, failure, and human-intervention conditions. **Evidence:** interpretation tables and escalation classifications in both procedures.
- [x] AC-8 — Procedures discoverable from the entry point. **Evidence:** AGENTS.md Procedures section updated.
- [x] AC-9 — Automated tool implemented. **Evidence:** tools/env-check.sh (test suite: 17 test groups, 50 assertions pass).
- [x] AC-10 — Tool Contract documents inputs, outputs, behavior, failure conditions, requirements. **Evidence:** harness/tools/env-check.yaml, schema-validated against the pinned Core schema.
- [x] AC-11 — Implementation behaves consistently with the contract. **Evidence:** contract examples executed as tests (T14 group); envelope/exit-code semantics asserted.
- [x] AC-12 — Tool executable in the actual environment. **Evidence:** runs on this repository (READY verdict) and fixtures; POSIX sh only.
- [x] AC-13 — No secrets exposure or unauthorized side effects. **Evidence:** read-only operations (`risk: read`, no writes, no network); permissions declared and enforced by design; no credentials touched.
- [x] AC-14 — Procedure invokes the tool; integration exercised. **Evidence:** verify-environment step 1/2 invoke and interpret it; executed in practice on this repository and fixtures.
- [x] AC-15 — Success verified; negative/invalid-input behavior tested. **Evidence:** T03–T07 (invalid input), T04 (NOT_FOUND), T10–T11 (not-ready + PRECONDITION_FAILED), T13 (missing required tool).
- [x] AC-16 — Automated tests validate the implementation. **Evidence:** `tools/env-check.test.sh` — 17 test groups, 50 assertions.
- [x] AC-17 — Verification results and limitations documented. **Evidence:** the mission report.
- [x] AC-18 — Documentation and navigation updated. **Evidence:** AGENTS.md, ARCHITECTURE.md (§3–§5, §8–§9, §11), DECISIONS.md (D-006), README.md.
- [x] AC-19 — Persistent mission report with evidence and references. **Evidence:** harness/reports/MISSION-002-engineering-tooling-report.md.
- [x] AC-20 — Dedicated mission commit; remote reflects the work; clean tree. **Evidence:** Publication record of the report.

## 9. Evidence required

Embedded in AC-1 to AC-20: `command` outputs (test suite, schema validation, tool runs), `file` references, `decision` (D-006), `reference` (pinned Core standards).

## 10. Gates

None.

## 11. Stop conditions and escalation

Standard conditions (MISSION_STANDARD §3.7), plus: an architectural conflict with the pinned Core specification; a requirement impossible to implement safely (document the limitation instead of a workaround).

## 12. Rejection criteria

- Standard (MISSION_STANDARD §4.1).
- Specific: descriptive-only procedures; placeholder/untested tool; contract mismatching implementation; tool not integrated into a procedure; verification resting on the agent's assertion alone; unnecessary duplication of Core capabilities; speculative complexity; weakened security; missing evidence/documentation; failures hidden or misreported as success.

## 13. Guidance

- Smallest operational capability that genuinely improves the Harness: prioritize operational usefulness, verifiability, portability, simplicity. Optimize for the working engineering cycle, not for the number of files.
