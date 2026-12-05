# Development Harness Template

A functional AI-agent harness that specializes [Harness Core](https://github.com/gabielrtxofc-coder/Harness-Core) for software development. It provides compatible agents with the operational capabilities, context, procedures, policies and verification mechanisms required to develop software projects autonomously and reliably. Future projects use it as their development environment, deriving their own project harnesses from it.

It is not an agent, runtime or orchestrator: the agent keeps ownership of reasoning and execution; the host environment keeps providing terminal, files, sandbox and approval.

**Agents:** start at [AGENTS.md](AGENTS.md).

| Document | Content |
|---|---|
| [AGENTS.md](AGENTS.md) | Operational entry point and index for agents |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture: responsibilities, Core relationship, operational model, extension strategy |
| [DECISIONS.md](DECISIONS.md) | Decision register for this harness's specialization layer |
| [harness/harness.yaml](harness/harness.yaml) | Manifest: identity and inheritance from Harness Core (pinned reference) |
| [harness/procedures/](harness/procedures/) | Engineering procedures, including the full-cycle [development](harness/procedures/development.md) workflow and focused environment, investigation, testing, debugging, and code-review procedures |
| [harness/tools/](harness/tools/) | Tool contracts (`env-check`, `verify`; code in [tools/](tools/)) |
| [harness/missions/](harness/missions/) | Persisted missions |
| [harness/reports/](harness/reports/) | Mission reports, evidence and continuity state |

**Status:** foundation (v0.1.0) established by [MISSION-001](harness/reports/MISSION-001-foundation-report.md) and integrated into `main` (PRs #1/#2); environment readiness (`env-check` + environment procedures) established by [MISSION-002](harness/reports/MISSION-002-engineering-tooling-report.md); Phase 2 engineering & quality capabilities (`verify` with `project.json`, plus testing, debugging, code-review, and investigation procedures) established by [MISSION-003](harness/reports/MISSION-003-engineering-capabilities-report.md); Phase 3 opened with the [development](harness/procedures/development.md) full-cycle orchestration workflow, with the remaining Phase 3 components planned for subsequent missions.
