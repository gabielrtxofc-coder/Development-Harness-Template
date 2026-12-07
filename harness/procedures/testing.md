---
id: "testing"
summary: "Select, execute, interpret, and re-run tests proportional to change risk, using tools/verify when declared and presenting objective evidence."
when_to_use: "After implementing or modifying code, configuration, or tools; before declaring a task complete; when verifying a bug fix or checking for regressions. Not for diagnosing unknown root causes (use debugging) or auditing diff quality without running code (use code-review)."
risk: "execute"
inputs:
  - "The scope of changes made (e.g. git diff / modified files) and the mission's acceptance criteria."
  - "Project verification config (project.json for tools/verify) or ecosystem test manifests (package.json, pyproject.toml, Cargo.toml, etc.)."
  - "A ready environment (run verify-environment first if readiness is uncertain)."
outputs:
  - "Objective test results (passed, failed, timed_out, error, not_run) with exact commands and exit codes."
  - "Fixes for in-scope defects discovered during testing, followed by a clean re-run."
  - "Explicit statement of any tests that could not be run and why (never assume unexecuted tests passed)."
checks:
  - "Relevant tests for the modified components were identified and executed."
  - "tools/verify was used when project.json is present (or the project's native test runner was used and documented)."
  - "All failures were investigated: either fixed within scope and re-verified, or classified as pre-existing/out-of-scope with evidence."
  - "Reported counts (passed, failed, not_run) match actual command output."
---

# Testing

## Recommended approach

1. **Discover how the project runs tests.**
   - Check for `project.json` in the workspace root. If present, preview declared checks safely first:
     ```sh
     tools/verify --path . --dry-run --json
     ```
   - If `project.json` is absent, inspect project manifests (`package.json`, `pyproject.toml`, `Makefile`, `Cargo.toml`, `go.mod`, `README.md`, `AGENTS.md`) to locate the canonical test commands.

2. **Select tests proportional to scope and risk.**
   - **Targeted / fast feedback:** run unit or component tests covering the modified files first.
   - **Broad / regression:** before concluding, run the full relevant test suite to catch regressions in adjacent modules.
   - **High-risk changes** (security boundaries, public contracts, persistence, CLI exit codes): include negative, boundary, and error-path tests — not just happy paths.

3. **Execute via the operationally available path and capture evidence.**
   - **Simulation / config inspection (`--dry-run`):** `tools/verify --path . --dry-run --json` validates `project.json` and lists the planned commands (`status: not_run`). Never treat `--dry-run` as behavioral test execution.
   - **Host-authorized `verify` execution:** `tools/verify` declares `permissions.requires_approval: [verify]` and fails closed with `APPROVAL_REQUIRED` (`exit 1`) on plain CLI invocations because plain CLI has no verifiable host approval channel. Only rely on `tools/verify` for actual execution when invoked through a trusted host integration that enforces approval; never treat `APPROVAL_REQUIRED` as a passed run.
   - **Direct native test execution (available on plain CLI hosts):** run the declared test commands directly within the mission's authorized scope (for example `tools/env-check.test.sh`, `python3 tools/verify.test.py`, `pytest`, `npm test`, `cargo test`) and record the exact command, exit code, and pass/fail counts.

4. **Interpret results, failures, and limitations.**
   - Distinguish:
     - `passed`: assertion succeeded.
     - `failed`: assertion or command returned non-zero exit code — treat as a defect until proven otherwise.
     - `timed_out`: process exceeded time limit — check for hangs, deadlocks, or missing mocks.
     - `error`: command not found or failed to start — check environment readiness (`verify-environment`).
     - `not_run`: skipped (e.g. `--dry-run`, `--fail-fast`, missing optional dependency) — never count as passed.
   - If a failure is unexpected or its cause is unclear, switch to the [debugging](debugging.md) procedure rather than guessing.

5. **For behavioral (agent-behavior) validation**, use the objective scenarios in [harness/scenarios/behavior-scenarios.md](../scenarios/behavior-scenarios.md) and the executable suite `tools/scenario-check` — they replay cold-start recovery, drift, handoff, loop-breaking, and authorization boundaries against real fixture repositories, with acceptance/rejection criteria and evidence. Never report a scenario as validated if it was only documented.

6. **Fix in-scope problems and re-verify.**
   - Fix defects within the mission's authorized scope.
   - After any fix, re-run the failing check **and** the broader regression suite to confirm the fix did not break anything else.
   - Do not modify or weaken a test solely to make a failing check turn green unless the test itself was demonstrably wrong relative to the specification.

7. **Report evidence clearly.**
   - State the exact commands run, counts (`passed`, `failed`, `timed_out`, `error`, `not_run`), and any coverage gaps or environment limitations.

## Known pitfalls

- Running only `--dry-run` or syntax checks and treating them as behavioral verification.
- Ignoring skipped or `not_run` tests and claiming "all tests passed".
- Declaring a fix verified without re-running tests after the last edit.
- Treating a flaky or environmental failure as "probably fine" without isolating the cause.

## Recovery from errors

- `verify` returns `APPROVAL_REQUIRED` (exit 1) on plain CLI -> expected fail-closed behavior when no trusted host approval integration is present; inspect planned commands with `--dry-run` and run the native test commands directly within mission authorization.
- `verify` returns `NOT_FOUND` (no `project.json`) -> fall back to the project's native test runner documented in manifests/README; note the absence of `project.json`.
- `verify` returns `INVALID_INPUT` or `verify/PATH_ESCAPE` -> inspect `project.json` for schema errors or paths escaping the workspace.
- Test runner missing from PATH -> run `verify-environment` and, if authorized, `prepare-environment`.
