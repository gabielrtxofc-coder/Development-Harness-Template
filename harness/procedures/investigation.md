---
id: "investigation"
summary: "Understand a repository's architecture, components, dependencies, execution flows, and constraints before making changes, strictly separating verified facts from hypotheses."
when_to_use: "When entering an unfamiliar repository or subsystem, before planning non-trivial changes, or when tracing how a feature or contract works end-to-end."
risk: "read"
inputs:
  - "Target repository or subsystem path."
  - "A concrete question, feature area, or upcoming change to investigate."
outputs:
  - "A concise technical map: structure, key components, entry points, execution flows, dependencies, and relevant decisions/constraints."
  - "Explicit separation of verified facts (with file/line references) from open hypotheses."
  - "Identified risks and limitations to account for before modifying code."
checks:
  - "Repository entry points and governing documents (e.g. AGENTS.md, ARCHITECTURE.md, DECISIONS.md, manifests) were consulted."
  - "Every claimed fact is backed by a verified file path, symbol, or command output."
  - "Unverified assumptions are explicitly labeled as hypotheses."
  - "No files were modified during investigation (strictly read-only)."
---

# Investigation

## Recommended approach

1. **Map the repository structure.**
   - List top-level directories and files (excluding `.git` and build/dependency caches) to see the overall layout and conventions.
   - Read entry-point documentation first: `AGENTS.md`, `README.md`, `ARCHITECTURE.md`, `DECISIONS.md`, and the latest reports in `harness/reports/` (when present).

2. **Identify manifests, contracts, and dependencies.**
   - Locate project manifests (`project.json`, `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `harness/harness.yaml`, `harness/tools/*.yaml`).
   - Note runtime requirements, external dependencies, and declared verification commands.

3. **Locate key components and entry points.**
   - Find where execution starts (CLI scripts, `main` functions, HTTP handlers, exported APIs, test suites).
   - Trace the flow for the specific area of interest: input -> validation -> core logic -> side effects -> output/error handling.

4. **Trace module relationships and boundaries.**
   - Identify which modules depend on which, what contracts/schemas bind them together, and where trust or security boundaries sit (filesystem, subprocesses, network, credentials).

5. **Separate verified facts from hypotheses.**
   - **Verified facts:** directly observed in files, schemas, git history, or command output (always cite `file:line` or command).
   - **Hypotheses / open questions:** inferences not yet confirmed by execution or inspection — label them clearly so later steps verify them instead of treating them as truth.

6. **Identify risks and constraints before editing.**
   - Note architectural constraints (e.g. pinned references, language/runtime policies, forbidden actions), fragile areas, missing test coverage, and blast radius of the planned change.

## Known pitfalls

- Guessing how a module works from its filename without reading the implementation.
- Missing governing decisions in `DECISIONS.md` or contracts in `harness/tools/*.yaml` and accidentally violating them.
- Mixing verified observations with unverified assumptions in notes or reports.
- Modifying files during investigation before understanding the system.

## Recovery from errors

- Documentation contradicts code -> treat the code as the source of truth for current behavior, record the discrepancy as a verified fact, and check `DECISIONS.md`/contracts to determine which one is authoritative.
- Repository is very large -> start from entry points and manifests, then narrow down with targeted file/symbol searches rather than reading everything linearly.
