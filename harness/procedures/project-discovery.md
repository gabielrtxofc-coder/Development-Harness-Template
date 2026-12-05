---
id: "project-discovery"
summary: "Establish a proportional, evidence-based baseline of the repository's real state, Git status, environment, architecture, and quality mechanisms before planning or editing."
when_to_use: "After mission intake (step 2 of development.md) or when resuming work in an uncertain workspace. Scales discovery depth to mission scope and delegates deep module/call-flow analysis to investigation.md."
risk: "read"
inputs:
  - "An interpreted mission objective, scope, and permissions (structured or assessed via harness/templates/mission.md)."
  - "Read access to the target repository and host shell/VCS inspection capabilities."
outputs:
  - "A verified pre-implementation baseline covering relevant repository structure, stack, dependencies, Git status, governing decisions, existing functionality, quality mechanisms, known issues, and constraints."
  - "Explicit separation of verified facts (with file or command citations) from hypotheses to test during planning or implementation."
  - "Resolution of discoverable mission gaps, or an early escalation if discovery exposes a material blocker or conflict."
checks:
  - "No planned edit relies on an assumption that could have been checked directly in the repository."
  - "Git branch, upstream state, and pre-existing uncommitted changes were recorded before any modification."
  - "Environment readiness and declared verification mechanisms were checked proportionally to the mission."
  - "No repository files were modified during discovery (strictly read-only)."
---

# Project discovery

## Recommended approach

1. **Scale discovery depth to the mission (do not turn every task into a full audit).**
   - **Localized fix, config tweak, or targeted doc update:** check Git baseline, governing rules (`AGENTS.md`, `DECISIONS.md`), readiness (`verify-environment.md` when execution is needed), the target files, and their immediate test check.
   - **Feature, multi-file bug fix, or refactor:** run the full baseline below across all touched modules, their callers/contracts, and the relevant test suite.
   - **Unfamiliar repository or cross-cutting change:** run the full baseline below, then delegate deep module/call-path tracing to [investigation.md](investigation.md).

2. **Check Git state, branch, and pre-existing work first.**
   - Inspect current branch, tracking remote, recent commits, and working tree (`git status --short --branch`, `git log -n 5 --oneline`, `git diff --stat`).
   - Record any pre-existing modified or untracked files as protected baseline per [execution-rules.md](../policies/execution-rules.md) §5 — never assume a clean tree and never overwrite prior work.

3. **Read governing documentation, decisions, and continuity records.**
   - Check `AGENTS.md`, `ARCHITECTURE.md`, `DECISIONS.md`, and `README.md` in authority order, plus active/recent records in `harness/missions/` and `harness/reports/` per [continuity.md](continuity.md).
   - Treat accepted decisions in `DECISIONS.md` as binding constraints, and treat actual code/files as the source of truth when descriptive docs lag behind implementation.

4. **Verify environment, languages, frameworks, and operational constraints.**
   - Run the Host Capability Check for needed host capabilities and follow [verify-environment.md](verify-environment.md) (`tools/env-check.sh --path <target> --json`) to detect ecosystems, manifests, and runtime availability.
   - Note technical and operational constraints: target language/runtime versions, OS/sandbox boundaries, network limits, and approval gates (such as `tools/verify` returning `APPROVAL_REQUIRED` on non-dry-run plain CLI).
   - If the environment verdict is `NOT READY` and preparation is needed, transition to [prepare-environment.md](prepare-environment.md) within permissions before coding; do not edit files inside discovery itself.

5. **Map relevant structure, dependencies, configurations, and existing features.**
   - Inspect directory layout, manifests/lockfiles (`project.json`, `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `harness/harness.yaml`, `harness/tools/*.yaml`), and non-secret configuration files (never read literal `.env` or credential values — check `.env.example` or variable names only per [execution-rules.md](../policies/execution-rules.md) §8).
   - Locate already-implemented capabilities, shared utilities, and public contracts in the target area so the plan reuses existing mechanisms instead of duplicating them.
   - When call paths, invariants, or module boundaries are non-obvious, invoke [investigation.md](investigation.md) on that specific subsystem rather than guessing.

6. **Inspect tests, quality mechanisms, and known problems / regression risks.**
   - Discover declared verification checks (`tools/verify --path <target> --dry-run --json` when `project.json` exists) alongside native test suites, linters, typecheckers, and schema validators.
   - Review open limitations in recent reports, TODO/FIXME notes in touched files, and fragile boundaries. When modifying behavior with existing tests and `execute` is authorized, note or run the baseline check so pre-existing failures are never confused with new regressions.

7. **Synthesize the discovery baseline for planning.**
   - Consolidate: (a) verified facts (`file:line` or command output), (b) open hypotheses that implementation/tests must confirm, (c) protected pre-existing Git/test baseline, and (d) resolved intake gaps vs. any material conflict requiring escalation ([mission.md](../templates/mission.md), [execution-rules.md](../policies/execution-rules.md) §10).

## Known pitfalls

- Auditing every directory in a large repository for a two-line localized change, wasting context without reducing risk.
- Trusting `README.md` or stale comments without checking actual manifests, contracts, and source files.
- Skipping `git status` at the start and later staging or reverting pre-existing workspace changes.
- Confusing `--dry-run` config listing with baseline test execution (`not_run` is never a passing baseline).
- Editing files "just to test an idea" during discovery instead of keeping discovery strictly read-only.

## Recovery from errors

- Documentation conflicts with repository reality → record the discrepancy as a verified fact, check `DECISIONS.md` to see which is normative, and plan from observed code plus binding decisions.
- `env-check` reports `NOT READY` → exit discovery and run [prepare-environment.md](prepare-environment.md) if authorized, or escalate the missing host capability before starting implementation.
- Target branch or commit baseline specified by the mission is missing locally → run `git fetch origin --prune` (when reachable) and inspect history; if the required baseline cannot be confirmed safely, stop and escalate rather than building on the wrong base.
