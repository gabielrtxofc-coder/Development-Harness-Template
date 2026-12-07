# Development Harness Template — Architecture

> **Status:** Accepted (MISSION-001, refined by MISSION-002, MISSION-003, Phase 3 full-cycle implementation, and Phase 4 autonomy & continuity hardening; decisions in [DECISIONS.md](DECISIONS.md), D-001 to D-010). This document describes the architecture: what is established, what is deliberately absent, and what is still open.
> **Scope:** this document specifies. There is no runtime or code associated with it.
> **Entry point for agents:** [AGENTS.md](AGENTS.md) · **Manifest:** [harness/harness.yaml](harness/harness.yaml)

---

## 1. What this Harness is

The Development Harness Template is a **functional Harness that specializes [Harness Core](https://github.com/gabielrtxofc-coder/Harness-Core) for software development**. Its purpose is to give compatible AI agents the operational capabilities, context, tools, procedures, policies and verification mechanisms required to develop software projects autonomously and reliably — and to serve as the base environment that future project harnesses derive from.

It is made of documents and contracts (inherited from the Core) plus a thin specialization layer (this repository). It is **not** an agent, agent loop, model adapter, runtime, orchestrator or execution environment: the agent owns its reasoning, planning and correction; the host keeps providing terminal, files, sandbox and approval (inherited posture; Core D-001, D-002).

## 2. Relationship with Harness Core

The Core is the **architectural authority** for everything foundational. This harness consumes it **by reference at a pinned commit**, not by copy or fork (Core D-024; DECISIONS.md, D-002):

```mermaid
flowchart LR
    CORE["Harness Core\n(pinned: f734ee8)"]
    DHT["Development Harness Template\n(functional; this repository)"]
    P1["Project Harness A"]
    P2["Project Harness B"]
    CORE -->|"extends, pinned ref"| DHT
    DHT -->|"extends, pinned ref\n(planned, unproven)"| P1
    DHT --> P2
```

| | Provided by Harness Core (inherited, pinned ref) | Specialized here (this repository) |
|---|---|---|
| Mission and report format, evidence standard, agent conduct | [MISSION_STANDARD.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/MISSION_STANDARD.md) | Adapted English engineering templates at [harness/templates/mission.md](harness/templates/mission.md) and [harness/templates/delivery-report.md](harness/templates/delivery-report.md); persisted records under `harness/missions/` and `harness/reports/` |
| How a derived harness is structured, its manifest, procedures, validation | [HARNESS_STANDARD.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/HARNESS_STANDARD.md) | This harness's own manifest and structure |
| How tools are described when they exist | [TOOL_CONTRACTS.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/TOOL_CONTRACTS.md) | `env-check` ([harness/tools/env-check.yaml](harness/tools/env-check.yaml)) and `verify` ([harness/tools/verify.yaml](harness/tools/verify.yaml)) Tool Contracts, code at [tools/](tools/) (MISSION-002, MISSION-003) |
| Risk levels, permission rules, fail-closed, credentials by reference | Core [ARCHITECTURE.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/ARCHITECTURE.md), section 6 | Hardened rules in [AGENTS.md](AGENTS.md) and operational autonomy policy in [harness/policies/execution-rules.md](harness/policies/execution-rules.md) |
| Host capability discovery | Core CAPABILITIES.md, section 2 (Host Capability Check) | Statement of what foundation work needs (entry point, Tools) |
| Decision governance and authority hierarchy | Core DECISIONS.md / D-031 | This harness's own decision register ([DECISIONS.md](DECISIONS.md)) |

Inheritance rules (HARNESS_STANDARD.md, section 2): one single parent; fixed reference; the derivative **may harden, never loosen**; updating the pinned reference is a deliberate, recorded decision. Nothing from the Core's own `harness/` history is inherited (Core D-035). Only the Core's `templates/` are meant to be copied or adapted (Core D-034) — this repository derived its manifest and adapted its English engineering mission/delivery templates in `harness/templates/`.

**Specialization boundary:** the Core contains nothing domain-specific. Software-development knowledge (engineering procedures, verification practices, review and debugging guidance) belongs here, never in the Core. Conversely, anything here that proves universal goes back to the Core through Core D-003's simplicity criteria, not by duplication.

## 3. Operational model

The unit of work is the **mission** (inherited Mission Standard). There is no orchestrator, no state machine, no runtime: a mission is a document (or a chat message) that states objective, scope, constraints, permissions, acceptance and rejection criteria; the agent plans and executes autonomously inside those limits.

Mission lifecycle (condensed from MISSION_STANDARD.md, section 8):

1. Read the mission and the applicable layers (Core → this harness → project harness, when one exists).
2. Inspect the real state of the repository before changing anything.
3. Run the Host Capability Check for the capabilities the mission needs; use what the host offers first.
4. Plan freely; the plan belongs to the agent.
5. Implement within scope, respecting risk levels and permissions.
6. Verify with checks proportional to risk; collect evidence during the work.
7. Investigate failures and re-verify; do not stop after the first failed check while safe progress is possible.
8. Evaluate acceptance **and** rejection criteria; only then declare completion.
9. Deliver the report with evidence, limitations and continuity state.

**Engineering specialization of this cycle** (established by MISSION-001, refined since): every mission that changes software must state how its result is objectively verified (tests, builds, linters, reproducible commands), and a verification that fails is treated as a defect to investigate, not as noise to bypass. Concrete instruments now support each stage:

- **Environment readiness (Phase 1 / MISSION-002):** [verify-environment](harness/procedures/verify-environment.md), [prepare-environment](harness/procedures/prepare-environment.md), and `env-check` ([harness/tools/env-check.yaml](harness/tools/env-check.yaml)) give the "inspect real state" step a reproducible, machine-readable verdict.
- **Engineering & quality capabilities (Phase 2 / MISSION-003):** `verify` ([harness/tools/verify.yaml](harness/tools/verify.yaml), configured via [project.json](project.json)) and the [investigation](harness/procedures/investigation.md), [testing](harness/procedures/testing.md), [debugging](harness/procedures/debugging.md), and [code-review](harness/procedures/code-review.md) procedures cover technical discovery, proportional verification, root-cause diagnosis, and diff auditing as integrated harness capabilities.
- **Full-cycle orchestration (Phase 3):** the Development Workflow at [harness/procedures/development.md](harness/procedures/development.md) orchestrates the complete software-development cycle as one declarative system. It coordinates mission intake ([harness/templates/mission.md](harness/templates/mission.md)), proportional pre-implementation baseline ([project-discovery](harness/procedures/project-discovery.md)), autonomous execution boundaries ([harness/policies/execution-rules.md](harness/policies/execution-rules.md)), the Phase 1–2 quality mechanisms above, higher-level failure triage and loop-breaking ([recovery](harness/procedures/recovery.md)), objective four-state delivery reporting ([harness/templates/delivery-report.md](harness/templates/delivery-report.md)), and cross-session state handoff ([continuity](harness/procedures/continuity.md)) without introducing a runtime or duplicating specialized procedures.

## 4. Extension strategy

Capabilities are incorporated **without restructuring**, following HARNESS_STANDARD.md, section 3:

| Capability | Where it lives | Status |
|---|---|---|
| Engineering procedures | `harness/procedures/<id>.md` | **Active (MISSION-002, MISSION-003, Phase 3):** `development`, `project-discovery`, `prepare-environment`, `verify-environment`, `investigation`, `testing`, `recovery`, `debugging`, `code-review`, `continuity` |
| Engineering tools or validators beyond the host | `harness/tools/<id>.yaml` + code location of the harness's choice | **Active (MISSION-002, MISSION-003):** `env-check` (`tools/env-check.sh`), `verify` (`tools/verify`, configured via `project.json`) |
| Rules too long for the entry point | `harness/policies/`, `harness/instructions/` | **Active (`policies/`, Phase 3):** `execution-rules.md`; `harness/instructions/` not needed yet |
| Adapted mission/report templates | `harness/templates/` | **Active (Phase 3):** `mission.md`, `delivery-report.md` |
| Next missions and reports | `harness/missions/`, `harness/reports/` | Active (MISSION-001, MISSION-002, MISSION-003) |

Rules for every extension: it must harden or specialize, never loosen; it must be recorded (decision in [DECISIONS.md](DECISIONS.md) when architectural, report otherwise); it must not duplicate inherited Core content — reference the pinned Core instead. This harness's own version follows SemVer (`0.x` while the foundation matures; D-002 pins the Core's `0.1.0` foundation).

**Consumption by future projects** (planned): a project harness declares `extends: {id: development-harness-template, source: <this repository>, ref: <tag or commit>}` in its own `harness/harness.yaml`, inheriting the chain Core → Development → Project. Whether the canonical consumption model is extend-by-reference or instantiation from this template is an open question (section 11, Q-2) to be settled by the first real use.

## 5. Repository layout

Current structure — every file has a purpose; optional directories are created only on demonstrated need (DECISIONS.md, D-005):

```text
├── AGENTS.md                                 # entry point: short operational index for any compatible agent
├── ARCHITECTURE.md                           # this document: architecture and decisions of the specialization layer
├── DECISIONS.md                              # decision register (official source for local decisions)
├── README.md                                 # human-facing overview; points agents to AGENTS.md
├── project.json                              # declared verification checks consumed by tools/verify
├── tools/                                    # code of this harness's own tools (contracts live in harness/tools/)
│   ├── env-check.sh                          # env-check tool: read-only environment readiness assessment (POSIX sh)
│   ├── env-check.test.sh                     # contract/behavior test suite for env-check
│   ├── verify                                # verify tool: declared project check runner (Python 3 stdlib)
│   └── verify.test.py                        # contract/behavior test suite for verify
└── harness/
    ├── harness.yaml                          # manifest: identity + pinned inheritance from the Core
    ├── policies/
    │   └── execution-rules.md                # policy: routine autonomy, scope, pre-existing work, files, deps, secrets, approvals
    ├── procedures/
    │   ├── code-review.md                    # procedure: objective diff review for bugs, regressions, and contract breaks
    │   ├── continuity.md                     # procedure: cross-session state recovery and handoff over existing records + Git
    │   ├── debugging.md                      # procedure: root-cause investigation, fix, regression test, re-verification
    │   ├── development.md                    # procedure: central workflow orchestrating the full development cycle
    │   ├── investigation.md                  # procedure: read-only subsystem/flow discovery separating facts from hypotheses
    │   ├── prepare-environment.md            # procedure: prepare a project environment until it verifies READY
    │   ├── project-discovery.md              # procedure: proportional pre-implementation baseline before planning
    │   ├── recovery.md                       # procedure: higher-level failure triage, recovery playbooks, and loop breaker
    │   ├── testing.md                        # procedure: proportional test selection, execution, and evidence reporting
    │   └── verify-environment.md             # procedure: verify readiness by running and interpreting env-check
    ├── templates/
    │   ├── delivery-report.md                # adapted template: objective four-state delivery report + continuity block
    │   └── mission.md                        # adapted template: engineering mission intake + partial-mission triage
    ├── tools/
    │   ├── env-check.yaml                    # Tool Contract of env-check (tool-contract/0.1, schema-validated)
    │   └── verify.yaml                       # Tool Contract of verify (tool-contract/0.1, schema-validated)
    ├── missions/
    │   ├── MISSION-001-foundation.md         # persistent record of the founding mission
    │   ├── MISSION-002-engineering-tooling.md# persistent record of the first operational capability
    │   └── MISSION-003-engineering-capabilities.md
    └── reports/
        ├── MISSION-001-foundation-report.md  # report, evidence and continuity state
        ├── MISSION-001-integration-report.md # integration into main (PRs #1/#2)
        ├── MISSION-002-engineering-tooling-report.md
        └── MISSION-003-engineering-capabilities-report.md
```

Convention for tool code (DECISIONS.md, D-006): `harness/tools/` holds contracts; `tools/` holds the code they point to. Deliberately absent until justified: `harness/instructions/` (see section 4), separate continuity state directories (section 7), and any `harness-library` or separate QA Harnesses. No CI, no database, no external services (inherited posture: Core D-002, D-010, D-011; validators are installed outside the repository, Core D-033).

## 6. Agent independence

- **Entry point:** `AGENTS.md` at the repository root — the convention the Core adopted (Core D-018). Hosts that read a different instruction file (for example `CLAUDE.md`) receive a **one-line pointer** to `AGENTS.md`, never a copy; no adapters are created speculatively (none exist today).
- **Formats:** Markdown and YAML only — readable without installing anything (Core D-005).
- **No model or provider dependencies:** nothing here calls a model, assumes a specific agent framework, or depends on host-specific memory. Continuity lives in versioned files (section 7).
- **Adapters,** when someday needed, may add host-specific convenience but must never silently alter objectives, quality criteria or policies (inherited; HARNESS_STANDARD.md, section 8).

## 7. Continuity model

The repository is the persistent source of truth; no session memory is required to resume work:

| Need | Source |
|---|---|
| Where to start | [AGENTS.md](AGENTS.md) |
| What was done last and where it stopped | Latest report in `harness/reports/` (continuity state section) |
| Which decisions are in force | [DECISIONS.md](DECISIONS.md) (accepted) |
| Why the architecture is as it is | [ARCHITECTURE.md](ARCHITECTURE.md) + git history |
| Missions issued and their outcomes | `harness/missions/` and `harness/reports/` |

Reports must contain a continuity state (where work stopped, what is pending, what is unintegrated, how to resume) — an inherited requirement (MISSION_STANDARD.md, section 7; Core D-036). The operational handoff and resume protocol lives in [harness/procedures/continuity.md](harness/procedures/continuity.md) and uses the structured continuity section of [harness/templates/delivery-report.md](harness/templates/delivery-report.md) reconciled against live Git state, so no parallel state store or execution diary is ever created. The reconciliation is now also **mechanical**: `tools/continuity-check` (contract [harness/tools/continuity-check.yaml](harness/tools/continuity-check.yaml)) cross-checks every discovered report against live Git state — newer commits (distinguishing registration commits from implementation drift), branch/reference divergence, uncommitted work, chronology, and pending-work accuracy — without storing any state of its own, and `harness/scenarios/behavior-scenarios.md` + `tools/scenario-check` define and execute the behavioral validation scenarios for autonomous execution and handoff.

## 8. Verification and quality assurance

- **Manifest validation:** `harness/harness.yaml` is validated against the JSON Schema of the **pinned Core ref** (HARNESS_STANDARD.md, section 12). Setup and commands are in section 9 below. A failure is a defect to fix in the manifest — never bypassed.
- **Mission-level verification:** every mission defines verifiable acceptance criteria with evidence (`command`, `file`, `reference`, `observation`, `decision` — inherited Mission Standard, sections 4–5). Work is complete when the criteria are met with evidence, not when editing stops.
- **Rejection criteria** (standard list inherited: MISSION_STANDARD.md, section 4.1) plus domain-specific ones recorded in the entry point (declare success without evidence; unpinned inheritance; duplicated or contradicted Core content; documenting capabilities as implemented when they are not).
- **Tool contract validation:** every `harness/tools/*.yaml` is validated against the pinned Core tool-contract schema (commands in section 9). A failure is a defect in the contract — never bypassed.
- **Tool behavior tests:** `tools/env-check.test.sh`, `python3 tools/verify.test.py` and `python3 tools/continuity-check.test.py` validate the `env-check`, `verify` and `continuity-check` implementations against their contracts (envelope semantics, exit codes, negative and invalid-input scenarios). All suites must exit 0; failures are defects to fix. The contracts' `examples` are executed by the suites — "examples are tests" (inherited; TOOL_CONTRACTS.md, section 10).
- **Behavioral validation:** `tools/scenario-check` executes the eight scenarios in `harness/scenarios/behavior-scenarios.md` against throwaway fixture repositories, with per-scenario acceptance/rejection criteria and an explicit `executed` / `partially executed` / `structural` mode. Simulated or structural scenarios are labelled as such — never reported as execution evidence.
- **Consistency checks** for documentation changes: links to local files resolve; local documents do not duplicate or contradict the pinned Core standards (checked by review during missions; recorded in reports).

## 9. Validation commands

Reference validator: `check-jsonschema` (any draft 2020-12 compatible validator works; Core D-033). Installed **outside this repository**:

```bash
python3 -m venv ~/.venvs/harness-validate && ~/.venvs/harness-validate/bin/pip install check-jsonschema
```

Validate the harness manifest and tool contracts against the schemas of the pinned ref (local checkout of the pinned commit, or its URL):

```bash
# from this repository's root
check-jsonschema --schemafile <path-or-URL-to-pinned-ref>/schemas/harness.schema.json harness/harness.yaml
check-jsonschema --schemafile <path-or-URL-to-pinned-ref>/schemas/tool-contract.schema.json harness/tools/*.yaml
# tool behavior (contract examples are tests; TOOL_CONTRACTS.md, section 10):
tools/env-check.test.sh
python3 tools/verify.test.py
tools/verify --path . --dry-run --json
python3 tools/continuity-check.test.py
tools/scenario-check
```

`<path-or-URL-to-pinned-ref>` points to the Harness Core checkout/commit declared in `extends.ref` (`f734ee80dbc5b07210ff17324132cc060c67124f`), for example a local clone with that commit checked out, or `https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/schemas/harness.schema.json` rendered to a local file. MISSION-001 validated this manifest exactly this way (see the mission report for evidence).

## 10. Known limitations of the foundation

- The specialization layer covers Phases 1–4 (`env-check`, `verify`, `continuity-check`, `scenario-check`, ten focused/orchestration procedures, `execution-rules.md` §§11–12 autonomy decision model, and adapted mission/delivery templates; section 4), while `harness/instructions/` remains absent until demonstrated need arises.
- Behavioral validation proves **mechanism, not cognition**: no agent runtime exists (by design), so S2 disposition, S5 loop behavior, and S6 escalation-message quality are verified structurally or simulated, never executed; the scenarios run against minimal fixtures, not real project scale.
- `tools/continuity-check` observes only Git state and report text; it cannot detect drift recorded nowhere (an undocumented decision, a stale remote-tracking ref it must not fetch).
- Plain CLI invocations of `tools/verify` without a trusted host approval channel fail closed with `APPROVAL_REQUIRED` (exit 1), and `tools/verify` provides no built-in OS sandboxing for subprocesses (isolation remains the host sandbox's responsibility; see `MISSION-003` report).
- The inheritance reference has no Core tag yet; the pin is a commit hash with an explicit migration path (first Core tag → recorded decision; Core limitation L-4).
- Structural conformance is proven; real-world effectiveness (achieving outcomes with less human intervention across diverse software projects) can only be demonstrated by using the harness on real missions (inherited; Core D-030, L-7).

## 11. Status of knowledge

**Verified facts (MISSION-001):**
- Harness Core is accessible at `https://github.com/gabielrtxofc-coder/Harness-Core`; its Phase 3 foundation is published at commit `f734ee80dbc5b07210ff17324132cc060c67124f` (tree `1dce63931300cd843f36f6a9d52ecbadad63baf1`), recorded in the Core's MISSION-006 report, and merged into `main` by a true merge that preserves the commit.
- No tags exist on the Core repository as of 2026-12-04; the diff between the pinned commit and `main` touches only the Core's own historical `harness/` records (never inherited), so the schemas and templates are identical at both.
- The founding mission was issued by the owner in chat on 2026-12-04 (record: [harness/missions/MISSION-001-foundation.md](harness/missions/MISSION-001-foundation.md)); the MISSION-001 delivery is integrated into `main` (merge commits `8a19da5`, `ce98350`; PRs #1 and #2).
- The manifest of this harness validates against the pinned Core schema (evidence in the MISSION-001 report).
- MISSION-002 (issued in chat on 2026-12-04) added the first operational capability; the `env-check` tool contract validates against the pinned tool-contract schema and its test suite passes (17 test groups, 50 assertions; evidence in the MISSION-002 report).

**Decisions established by this mission:** D-001 to D-005 in [DECISIONS.md](DECISIONS.md). **By MISSION-002:** D-006. **By MISSION-003:** D-007. **By MISSION-004:** D-008 to D-010.

**Assumptions (not yet verified by use):**
- The owner (`gabielrtxofc-coder`) maintains this harness and will issue subsequent missions.
- Future project harnesses will consume this one through the Core's inheritance mechanism (mission context; first real consumer still pending).

**Open questions:**
- **Q-1 — Core tag.** When the owner authorizes the first Core tag (Core limitation L-4), should this harness's pin move to it? (Recorded decision required; D-002.)
- **Q-2 — Canonical consumption model.** Extend-by-reference from a project harness, or instantiation of this template inside a project repository? Settle with the first real project and record the decision.
- **Q-3 — License.** This repository has no license file (the Core is MIT, Core D-021). Owner decision.
- **Q-4 — Next capability.** ~~Which specialized engineering capability should MISSION-002 implement?~~ **Resolved (2026-12-04 / 2026-12-05):** MISSION-002 delivered environment procedures and `env-check`; MISSION-003 delivered `verify` and the Phase 2 procedures (`testing`, `debugging`, `code-review`, `investigation`); Phase 3 delivered the complete full-cycle system ([development](harness/procedures/development.md), [project-discovery](harness/procedures/project-discovery.md), [recovery](harness/procedures/recovery.md), [continuity](harness/procedures/continuity.md), [execution-rules](harness/policies/execution-rules.md), [mission](harness/templates/mission.md), [delivery-report](harness/templates/delivery-report.md)). Practical validation on real project missions is the next milestone.
- **Q-5 — Phase 4 scope.** ~~Can continuity and autonomy be validated without an agent runtime?~~ **Resolved (2026-12-07, MISSION-004):** yes for mechanism (`continuity-check`, fixture-based scenario-check); no for cognition — S2 disposition, S5 agent behavior and S6 escalation quality remain simulated/structural and are labelled as such in the scenario definitions.
