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
| [harness/policies/](harness/policies/) | Operational policies ([execution-rules](harness/policies/execution-rules.md): autonomy boundaries, scope, safety, and approvals) |
| [harness/procedures/](harness/procedures/) | Engineering procedures: full-cycle [development](harness/procedures/development.md) orchestrator plus discovery, environment, investigation, testing, recovery, debugging, code-review, and continuity |
| [harness/templates/](harness/templates/) | Adapted engineering [mission](harness/templates/mission.md) and [delivery-report](harness/templates/delivery-report.md) templates (`mission-standard/0.2`) |
| [harness/tools/](harness/tools/) | Tool contracts (`env-check`, `verify`, `continuity-check`, `scenario-check`; code in [tools/](tools/)) |
| [harness/scenarios/](harness/scenarios/) | Behavioral validation scenarios ([behavior-scenarios](harness/scenarios/behavior-scenarios.md)): objective pass/fail evidence for autonomy and continuity behavior |
| [harness/missions/](harness/missions/) | Persisted missions |
| [harness/reports/](harness/reports/) | Mission reports, evidence and continuity state |

**Status:** foundation (v0.1.0) established by [MISSION-001](harness/reports/MISSION-001-foundation-report.md) and integrated into `main` (PRs #1/#2); environment readiness (`env-check` + environment procedures) established by [MISSION-002](harness/reports/MISSION-002-engineering-tooling-report.md); Phase 2 engineering & quality capabilities (`verify` with `project.json`, plus testing, debugging, code-review, and investigation procedures) established by [MISSION-003](harness/reports/MISSION-003-engineering-capabilities-report.md); Phase 3 full-cycle development components implemented ([development](harness/procedures/development.md), [project-discovery](harness/procedures/project-discovery.md), [recovery](harness/procedures/recovery.md), [continuity](harness/procedures/continuity.md), [execution-rules](harness/policies/execution-rules.md), and adapted [mission](harness/templates/mission.md) / [delivery-report](harness/templates/delivery-report.md) templates); Phase 4 autonomy & continuity hardening implemented by [MISSION-004](harness/missions/MISSION-004-autonomy-continuity.md) (autonomy decision model with decomposition/replan/loop-breaking rules in `execution-rules.md`; `continuity-check` reconciliation tool; behavioral scenario suite with executed and structural evidence).
