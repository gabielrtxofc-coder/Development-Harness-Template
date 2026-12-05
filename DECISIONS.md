# Development Harness Template — Decision Register

> **Official source** of the decisions of this Harness's specialization layer. In case of conflict, the newest `Accepted` decision prevails over the other documents of this repository.
> **Boundary:** decisions recorded here may **harden**, never loosen, the standards inherited from [Harness Core](https://github.com/gabielrtxofc-coder/Harness-Core) at the reference pinned in [harness/harness.yaml](harness/harness.yaml) (HARNESS_STANDARD.md, section 2, rule 3). Gaps that look universal are proposed to the Core instead (Core D-003, HARNESS_STANDARD.md, section 11).
> **Format:** stable ID (`D-NNN`), status, context, decision, justification, alternatives, consequences. Superseded decisions are marked, never deleted; IDs are never renumbered.
> **Status cycle:** `Proposal` → `Accepted` | `Rejected` → (`Superseded`).

## Register history

| Date | Mission | Change |
|---|---|---|
| 2026-12-04 | MISSION-001 | D-001 to D-005 created and accepted |
| 2026-12-04 | MISSION-002 | D-006 created and accepted |
| 2026-12-04 | MISSION-003 | D-007 created and accepted |

## Index

| ID | Decision | Status |
|---|---|---|
| D-001 | This harness is the software-development specialization of the Core, `kind: functional`, versioned 0.1.0 | Accepted |
| D-002 | Parent pinned to Harness Core commit `f734ee80dbc5b07210ff17324132cc060c67124f` with standards `harness-standard/0.1`, `mission-standard/0.2`, `tool-contract/0.1` | Accepted |
| D-003 | Documentation language of this repository: English | Accepted |
| D-004 | Mission records and reports follow the inherited Core convention (`harness/missions/`, `harness/reports/`) | Accepted |
| D-005 | The foundation creates no `harness/procedures/`, `harness/tools/` or `harness/policies/` directories | Accepted |
| D-006 | First automated tool: `env-check` (read-only readiness checker), POSIX sh, code in `tools/`, contract in `harness/tools/`; first procedures: `verify-environment`, `prepare-environment` | Accepted |
| D-007 | Phase 2 initial capabilities: `verify` executable tool (Python 3 stdlib, `project.json` config, CLI/JSON) + operational procedures (`testing`, `debugging`, `code-review`, `investigation`) | Accepted |

---

## Foundation decisions (D-001 to D-005)

### D-001 — Software-development specialization, kind `functional`
- **Status:** Accepted (MISSION-001).
- **Context:** Harness Core is a universal foundation that contains nothing domain-specific (Core D-029). The Core anticipated an Engineering Harness as a recommended first derivative (Core D-019, replaced in part by D-029; its validation criteria (1)–(5) still apply to any derivative). This repository's mission defines a harness for software development whose environment future projects will use.
- **Decision:** this Harness is `kind: functional`, specializing the Core for software development (implementation, testing and verification, code review, debugging, technical investigation, documentation, mission management, continuity records). Future project harnesses may derive from it, as the Core's inheritance chain `core → functional → project` allows (HARNESS_STANDARD.md, section 2).
- **Justification:** the specialization belongs entirely to the derived layer; a functional harness is the Core's designated vehicle for a domain, and the mission's context ("future projects will use this as their development environment") matches the functional → project chain.
- **Alternatives:** `kind: project` (rejected: this repository is not a single project's harness, it is the reusable development specialization); staying generic (rejected: it would not justify this repository's existence).
- **Consequences:** everything inherited from the Core is inherited wholesale; this repository only adds engineering-specific content. The first real project harness that consumes this one will test the model (open question Q-2 in ARCHITECTURE.md, section 11).

### D-002 — Parent pinned to the published Core foundation commit
- **Status:** Accepted (MISSION-001).
- **Context:** the Core distributes its foundation by fixed reference — tag or commit hash, never a branch (Core D-024; schema rejects branches). No tag exists on the Core repository yet; its MISSION-006 report ("Registro de publicação") states that until a tag exists, derivatives pin `extends.ref` to the published foundation commit `f734ee80dbc5b07210ff17324132cc060c67124f` (tree `1dce63931300cd843f36f6a9d52ecbadad63baf1`), later merged into `main` by a true merge, which preserves the commit.
- **Decision:** `extends.ref` is the full 40-character hash `f734ee80dbc5b07210ff17324132cc060c67124f`, with `standards: [harness-standard/0.1, mission-standard/0.2, tool-contract/0.1]` — the standard versions this harness effectively uses.
- **Justification:** exact reproducibility: validation and interpretation of the inherited standards are done against that exact tree, not against a moving `main`.
- **Alternatives:** pinning to `main` (rejected: branches are not valid references and move without warning); a short hash (rejected: the full hash is unambiguous); waiting for a tag (rejected: blocks this mission; the pin is trivially updated once the Core tags `v0.1.0`).
- **Consequences:** moving the ref — including to the first Core tag — is a deliberate change recorded as a new decision in this register. Schema validation always uses the schema from the pinned ref (ARCHITECTURE.md, section 9).

### D-003 — Documentation language: English
- **Status:** Accepted (MISSION-001).
- **Context:** the inherited Mission Standard says the language of mission and harness documents is the team's ("Idioma: o da equipe", MISSION_STANDARD.md, section 2). The Core's own documents are in pt-BR (Core D-016); this repository's founding mission was issued in English, and the team's other derived harness (Video-Harness) is documented in English.
- **Decision:** documents in this repository are written in English. Identifiers (IDs, file names, front-matter fields, manifest keys) are English, as everywhere in the harness chain.
- **Justification:** the founding mission and the existing derived-harness precedent are in English; consistency inside this repository matters more than uniformity with the Core's internal language choice.
- **Alternatives:** pt-BR (rejected: inconsistent with the mission and existing team practice for derived harnesses; can be revisited by the owner).
- **Consequences:** English is the working language for future missions, reports and procedures here unless the owner decides otherwise (that change would be recorded in this register).

### D-004 — Mission records and reports in the inherited Core convention
- **Status:** Accepted (MISSION-001).
- **Context:** the founding mission's reporting protocol (section 9.2) names `reports/missions/M001-foundation.md` as the report location. The inherited Mission Standard mandates, for any harness or project repository, `harness/missions/MISSION-NNN-slug.md` for persisted missions and `harness/reports/MISSION-NNN-slug-report.md` for reports and evidence (MISSION_STANDARD.md, section 2; Core D-020, D-035). The mission's own constraints make the authoritative Core architecture prevail over speculative implementation preferences.
- **Decision:** mission records and reports live in `harness/missions/` and `harness/reports/` with Core naming (`MISSION-NNN-...`). The mission protocol's `reports/missions/M001-foundation.md` is mapped to `harness/reports/MISSION-001-foundation-report.md`; the `M001` identifier maps to `MISSION-001`.
- **Justification:** one reporting convention across the whole harness chain, so any agent trained on the Core's standards finds this repository's records in the expected place; two conventions would guarantee future confusion.
- **Alternatives:** creating the literal `reports/missions/` path (rejected: duplicates the report or splits conventions); creating only a pointer file (rejected: noise without need).
- **Consequences:** all future missions here use the Core layout and naming; this mapping is recorded in the MISSION-001 report (Decisions and deviations).

### D-005 — No procedures, tools or policies directories in the foundation
- **Status:** Accepted (MISSION-001).
- **Context:** HARNESS_STANDARD.md, section 3, lists optional components (`harness/procedures/`, `harness/tools/`, `harness/policies/`, `harness/instructions/`, `harness/templates/`) to be created only when a concrete need exists; the reference document's section 9 and checklist C-13 forbid speculative structure; the founding mission repeats the constraint (section 4.5).
- **Decision:** the foundation creates only the mandatory structure (`AGENTS.md`, `harness/harness.yaml`) plus the mission record and report of MISSION-001 and the documentation required by the mission (`ARCHITECTURE.md`, `DECISIONS.md`, `README.md`). Optional directories appear only when a recurring workflow, a tool needing a contract, or a rule set too long for the entry point justifies them.
- **Justification:** the foundation must be minimal and coherent; each future component must earn its place with demonstrated need.
- **Alternatives:** pre-creating empty directories with placeholder files (rejected: speculative infrastructure; empty directories are not even trackable by git without placeholder files).
- **Consequences:** the entry point and ARCHITECTURE.md document where these components will live and under which rules they will be added, so future missions add them without restructuring.

### D-006 — First automated tool `env-check` and the environment procedures
- **Status:** Accepted (MISSION-002).
- **Context:** MISSION-001 established that `harness/procedures/`, `harness/tools/` and tool code locations would be created only on demonstrated need (D-005). MISSION-002 demonstrated that need: environment readiness is the first recurring, evidence-dependent engineering operation of the harness, and procedures alone cannot produce reproducible, machine-readable evidence. The host-first check (Core D-004) showed the host offers shell/file/git but nothing project-aware for readiness assessment.
- **Decision:** (a) the first own tool is **`env-check`** — a read-only, deterministic, dependency-light assessment of whether a repository/host environment is ready for engineering work — implemented in **POSIX sh** at `tools/env-check.sh`, with its Tool Contract at `harness/tools/env-check.yaml` and its test suite at `tools/env-check.test.sh`; (b) the first procedures are `harness/procedures/verify-environment.md` (invokes and interprets the tool) and `harness/procedures/prepare-environment.md` (resolves failed checks within permissions, re-verifies, escalates); (c) the code/contract split is the standing convention of this repository: contracts in `harness/tools/`, the code they point to in `tools/`.
- **Justification:** `read` risk only (no writes, no network, no credentials), any POSIX shell host, no install step; a tool contract turns a one-off script into an auditable capability (declared permissions, closed error codes, evidence types); the verify procedure consumes the contract's envelope semantics, so tool, contract and procedure cannot drift apart silently — the test suite (examples are tests) pins them together.
- **Alternatives:** Python implementation (rejected: adds a runtime dependency where a POSIX shell exists everywhere the harness operates); `kind: integration` contract describing ad-hoc shell commands (rejected: not deterministic, not testable as a unit, no envelope semantics); procedures without any tool (rejected: verification would rest on the agent's assertion, against the inherited "verify the world" rule).
- **Consequences:** future tools follow the same shape (contract + code + tests, `tools/` for code); `tested_on` records only real verifications; the tool complements the Host Capability Check (Core CAPABILITIES.md §2) and must never replace it; any future operation of a tool above `read` risk requires hardening of the tool itself plus a contract update (SemVer per TOOL_CONTRACTS §8).

### D-007 — Phase 2 initial engineering & quality capabilities (`verify` + 4 operational procedures)
- **Status:** Accepted (MISSION-003).
- **Context:** Phase 2 requires objective project verification plus operational capabilities for testing, debugging, code review, and investigation, without building a custom runtime, orchestrator, or redundant standalone executables.
- **Decision:** (a) implement **`verify`** at `tools/verify` (Python 3 stdlib only, zero third-party dependencies) with its Tool Contract at `harness/tools/verify.yaml` and automated test suite at `tools/verify.test.py`, configured via minimal `project.json` (`name`, `checks[{id, kind, command, cwd, timeout_s}]`); (b) implement **Testing**, **Debugging**, **Code Review**, and **Investigation** as operational procedures in `harness/procedures/` (`testing.md`, `debugging.md`, `code-review.md`, `investigation.md`) leveraging the host environment, `tools/env-check.sh`, and `tools/verify`.
- **Justification:** Python 3 stdlib provides reliable JSON parsing, direct `argv` execution (`shell=False`), dedicated process-group timeout termination (`start_new_session=True`, `SIGTERM` -> `SIGKILL`), `realpath`-based workspace/symlink boundary checks, bounded non-blocking stream reading, and env/output secret redaction — all without external dependencies. Keeping the four engineering workflows as operational procedures avoids redundant wrapper binaries while giving agents concrete, verifiable playbooks.
- **Alternatives:** POSIX sh for `verify` (rejected: fragile JSON parsing and process-group timeout/kill handling); 5 separate executables (rejected: unnecessary wrappers around host shell/git/file tools).
- **Consequences:** `tools/verify` is `risk: execute` with `permissions.requires_approval: [verify]` and explicitly documents that it does not provide OS-level sandboxing. Because plain CLI invocation has no verifiable host approval channel, non-dry-run CLI runs fail closed with `APPROVAL_REQUIRED`. This repository includes `project.json` declaring `tools/env-check.test.sh` and `python3 tools/verify.test.py` (inspectable via `tools/verify --path . --dry-run --json`, and executable directly as native suites on plain CLI hosts).
