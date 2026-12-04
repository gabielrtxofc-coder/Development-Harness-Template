# Development Harness Template

A functional AI-agent harness that specializes [Harness Core](https://github.com/gabielrtxofc-coder/Harness-Core) for software development. It provides compatible agents with the operational capabilities, context, procedures, policies and verification mechanisms required to develop software projects autonomously and reliably. Future projects use it as their development environment, deriving their own project harnesses from it.

It is not an agent, runtime or orchestrator: the agent keeps ownership of reasoning and execution; the host environment keeps providing terminal, files, sandbox and approval.

**Agents:** start at [AGENTS.md](AGENTS.md).

| Document | Content |
|---|---|
| [AGENTS.md](AGENTS.md) | Operational entry point and index for agents |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Initial architecture: responsibilities, Core relationship, operational model, extension strategy |
| [DECISIONS.md](DECISIONS.md) | Decision register for this harness's specialization layer |
| [harness/harness.yaml](harness/harness.yaml) | Manifest: identity and inheritance from Harness Core (pinned reference) |
| [harness/missions/](harness/missions/) | Persisted missions |
| [harness/reports/](harness/reports/) | Mission reports, evidence and continuity state |

**Status:** foundation (v0.1.0) established by [MISSION-001](harness/reports/MISSION-001-foundation-report.md). Specialized engineering capabilities (implementation playbooks, testing and verification, code review, debugging, investigation) are deliberately not implemented yet; they are added by subsequent missions when there is demonstrated need.
