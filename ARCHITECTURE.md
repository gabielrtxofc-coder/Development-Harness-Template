# Development Harness Template — Architecture

> **Status:** Accepted (MISSION-001; decisions in [DECISIONS.md](DECISIONS.md), D-001 to D-005). This document describes the initial architecture: what is established, what is deliberately absent, and what is still open.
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
| Mission and report format, evidence standard, agent conduct | [MISSION_STANDARD.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/MISSION_STANDARD.md) | Application to engineering missions; persisted records under `harness/missions/` and `harness/reports/` |
| How a derived harness is structured, its manifest, procedures, validation | [HARNESS_STANDARD.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/HARNESS_STANDARD.md) | This harness's own manifest and structure |
| How tools are described when they exist | [TOOL_CONTRACTS.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/TOOL_CONTRACTS.md) | (none yet; see section 5) |
| Risk levels, permission rules, fail-closed, credentials by reference | Core [ARCHITECTURE.md](https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/ARCHITECTURE.md), section 6 | Hardened rules of this repository, if any (entry point, Rules and priority) |
| Host capability discovery | Core CAPABILITIES.md, section 2 (Host Capability Check) | Statement of what foundation work needs (entry point, Tools) |
| Decision governance and authority hierarchy | Core DECISIONS.md / D-031 | This harness's own decision register ([DECISIONS.md](DECISIONS.md)) |

Inheritance rules (HARNESS_STANDARD.md, section 2): one single parent; fixed reference; the derivative **may harden, never loosen**; updating the pinned reference is a deliberate, recorded decision. Nothing from the Core's own `harness/` history is inherited (Core D-035). Only the Core's `templates/` are meant to be copied (Core D-034) — this repository copied the manifest template only.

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

**Engineering specialization of this cycle** (established by this mission, to be refined by future missions): every mission that changes software must state how its result is objectively verified (tests, builds, linters, reproducible commands), and a verification that fails is treated as a defect to investigate, not as noise to bypass.

## 4. Extension strategy

Future capabilities are incorporated **without restructuring**, following HARNESS_STANDARD.md, section 3:

| Future capability (planned, not implemented) | Where it will live | When it may be created |
|---|---|---|
| Engineering procedures (environment setup, testing, review, debugging, investigation) | `harness/procedures/<id>.md` | When a recurring or delicate workflow justifies a practical reference |
| Engineering tools or validators beyond the host | `harness/tools/<id>.yaml` + code location of the harness's choice | When the host does not offer the capability and a contract is needed |
| Rules too long for the entry point | `harness/policies/`, `harness/instructions/` | When `AGENTS.md` stops being readable in one pass |
| Adapted mission/report templates | `harness/templates/` | When the Core templates need engineering-specific adaptation |
| Next missions and reports | `harness/missions/`, `harness/reports/` | Whenever work justifies persistence, audit or continuity |

Rules for every extension: it must harden or specialize, never loosen; it must be recorded (decision in [DECISIONS.md](DECISIONS.md) when architectural, report otherwise); it must not duplicate inherited Core content — reference the pinned Core instead. This harness's own version follows SemVer (`0.x` while the foundation matures; D-002 pins the Core's `0.1.0` foundation).

**Consumption by future projects** (planned): a project harness declares `extends: {id: development-harness-template, source: <this repository>, ref: <tag or commit>}` in its own `harness/harness.yaml`, inheriting the chain Core → Development → Project. Whether the canonical consumption model is extend-by-reference or instantiation from this template is an open question (section 11, Q-2) to be settled by the first real use.

## 5. Repository layout

Current structure — every file has a purpose; optional directories are created only on demonstrated need (DECISIONS.md, D-005):

```text
├── AGENTS.md                                 # entry point: short operational index for any compatible agent
├── ARCHITECTURE.md                           # this document: architecture and decisions of the specialization layer
├── DECISIONS.md                              # decision register (official source for local decisions)
├── README.md                                 # human-facing overview; points agents to AGENTS.md
└── harness/
    ├── harness.yaml                          # manifest: identity + pinned inheritance from the Core
    ├── missions/
    │   └── MISSION-001-foundation.md         # persistent record of the founding mission
    └── reports/
        └── MISSION-001-foundation-report.md  # report, evidence and continuity state
```

Deliberately absent until justified: `harness/procedures/`, `harness/tools/`, `harness/policies/`, `harness/instructions/`, `harness/templates/` (see section 4). No runtime code, no CI, no database, no external services (inherited posture: Core D-002, D-010, D-011; validators are installed outside the repository, Core D-033).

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

Reports must contain a continuity state (where work stopped, what is pending, what is unintegrated, how to resume) — an inherited requirement (MISSION_STANDARD.md, section 7; Core D-036). Records are updated when state changes; they must not grow into operationally useless diaries (inherited guidance).

## 8. Verification and quality assurance

- **Manifest validation:** `harness/harness.yaml` is validated against the JSON Schema of the **pinned Core ref** (HARNESS_STANDARD.md, section 12). Setup and commands are in section 9 below. A failure is a defect to fix in the manifest — never bypassed.
- **Mission-level verification:** every mission defines verifiable acceptance criteria with evidence (`command`, `file`, `reference`, `observation`, `decision` — inherited Mission Standard, sections 4–5). Work is complete when the criteria are met with evidence, not when editing stops.
- **Rejection criteria** (standard list inherited: MISSION_STANDARD.md, section 4.1) plus domain-specific ones recorded in the entry point (declare success without evidence; unpinned inheritance; duplicated or contradicted Core content; documenting capabilities as implemented when they are not).
- **Consistency checks** for documentation changes: links to local files resolve; local documents do not duplicate or contradict the pinned Core standards (checked by review during missions; recorded in reports).

## 9. Validation commands

Reference validator: `check-jsonschema` (any draft 2020-12 compatible validator works; Core D-033). Installed **outside this repository**:

```bash
python3 -m venv ~/.venvs/harness-validate && ~/.venvs/harness-validate/bin/pip install check-jsonschema
```

Validate this manifest against the schema of the pinned ref (local checkout of the pinned commit, or its URL):

```bash
# from this repository's root
check-jsonschema --schemafile <path-or-URL-to-pinned-ref>/schemas/harness.schema.json harness/harness.yaml
# tool manifests, once any exist:
check-jsonschema --schemafile <path-or-URL-to-pinned-ref>/schemas/tool-contract.schema.json harness/tools/*.yaml
```

`<path-or-URL-to-pinned-ref>` points to the Harness Core checkout/commit declared in `extends.ref` (`f734ee80dbc5b07210ff17324132cc060c67124f`), for example a local clone with that commit checked out, or `https://github.com/gabielrtxofc-coder/Harness-Core/blob/f734ee80dbc5b07210ff17324132cc060c67124f/schemas/harness.schema.json` rendered to a local file. MISSION-001 validated this manifest exactly this way (see the mission report for evidence).

## 10. Known limitations of the foundation

- The specialization layer is intentionally thin: engineering procedures, tool manifests, policies and adapted templates do not exist yet (section 4). The harness currently enables disciplined engineering work through the inherited standards alone.
- The inheritance reference has no Core tag yet; the pin is a commit hash with an explicit migration path (first Core tag → recorded decision; Core limitation L-4).
- Structural conformance is proven; real-world effectiveness (achieving outcomes with less human intervention) can only be demonstrated by using the harness on real missions (inherited; Core D-030, L-7).

## 11. Status of knowledge

**Verified facts (MISSION-001):**
- Harness Core is accessible at `https://github.com/gabielrtxofc-coder/Harness-Core`; its Phase 3 foundation is published at commit `f734ee80dbc5b07210ff17324132cc060c67124f` (tree `1dce63931300cd843f36f6a9d52ecbadad63baf1`), recorded in the Core's MISSION-006 report, and merged into `main` by a true merge that preserves the commit.
- No tags exist on the Core repository as of 2026-12-04; the diff between the pinned commit and `main` touches only the Core's own historical `harness/` records (never inherited), so the schemas and templates are identical at both.
- The founding mission was issued by the owner in chat on 2026-12-04 (record: [harness/missions/MISSION-001-foundation.md](harness/missions/MISSION-001-foundation.md)).
- The manifest of this harness validates against the pinned Core schema (evidence in the MISSION-001 report).

**Decisions established by this mission:** D-001 to D-005 in [DECISIONS.md](DECISIONS.md).

**Assumptions (not yet verified by use):**
- The owner (`gabielrtxofc-coder`) maintains this harness and will issue subsequent missions.
- Future project harnesses will consume this one through the Core's inheritance mechanism (mission context; first real consumer still pending).

**Open questions:**
- **Q-1 — Core tag.** When the owner authorizes the first Core tag (Core limitation L-4), should this harness's pin move to it? (Recorded decision required; D-002.)
- **Q-2 — Canonical consumption model.** Extend-by-reference from a project harness, or instantiation of this template inside a project repository? Settle with the first real project and record the decision.
- **Q-3 — License.** This repository has no license file (the Core is MIT, Core D-021). Owner decision.
- **Q-4 — Next capability.** Which specialized engineering capability (procedures, validation tooling, policies) should MISSION-002 implement? Recommendation in the MISSION-001 report.
