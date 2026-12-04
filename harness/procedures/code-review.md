---
id: "code-review"
summary: "Review code changes objectively for bugs, regressions, security issues, contract breaks, and maintenance risks, reporting evidence-backed findings by severity."
when_to_use: "Before finalizing a change, merging a PR, or after implementing a feature or fix. Focuses on real defects and risks rather than stylistic preferences."
risk: "read"
inputs:
  - "The diff or set of changed files (e.g. git diff, git status, or specific file paths)."
  - "Relevant contracts, specifications, or existing interfaces affected by the change."
outputs:
  - "A structured list of findings classified by severity (critical, high, medium, low), each with file/line location, evidence, impact, and concrete recommendation — OR an explicit statement that no relevant issues were found."
checks:
  - "Every changed file in scope was inspected against its surrounding context, not just isolated diff hunks."
  - "Each finding cites a concrete file/line and explains the actual failure mode or risk."
  - "Style/cosmetic preferences were not elevated into blocking findings."
  - "If no relevant issues were found, the review states so honestly without inventing nitpicks."
---

# Code review

## Recommended approach

1. **Understand the intent and blast radius.**
   - Read the mission/PR goal and inspect `git status` and `git diff` to see all modified, added, and deleted files.
   - Identify which public contracts, CLI flags, schemas, or shared modules are touched.

2. **Inspect changes systematically against high-value defect classes.**
   - **Correctness & logic:** edge cases (empty inputs, null/None, off-by-one, wrong operator, unhandled states), regressions in existing behavior.
   - **Contracts & compatibility:** CLI flags, exit codes, JSON envelope fields, schema conformance, backwards compatibility with callers.
   - **Security & safety:** command injection (`shell=True`), path traversal / symlink escapes, secret leakage in logs/env/output, missing timeouts or unbounded memory/output growth, permission overreach.
   - **Error handling & data integrity:** swallowed exceptions, misleading error codes, partial writes, non-atomic or inconsistent state on failure.
   - **Maintainability & testability:** dead code, duplicated logic that can drift, missing tests for critical/error paths, misleading documentation or comments that contradict code.

3. **Classify findings by severity.**

   | Severity | Criteria |
   |---|---|
   | `critical` | Security vulnerability, data loss/corruption, or guaranteed crash/breakage in core flow |
   | `high` | Functional bug, regression, contract violation, or missing safety limit (e.g. unbounded timeout/output) |
   | `medium` | Edge-case bug, poor error handling, brittle assumption, or meaningful test gap |
   | `low` | Minor clarity or maintainability issue with low operational impact (non-blocking) |

4. **Report findings with evidence.**
   - For each finding, include:
     - **Severity** (`critical` / `high` / `medium` / `low`)
     - **Location** (`path/to/file:line`)
     - **Issue & evidence** (what the code does and why it fails or poses a risk)
     - **Recommendation** (concrete fix)
   - If no relevant issues are found, explicitly state: *"No relevant issues found"* and summarize what was checked and any limitations (e.g. runtime behavior not executed).

## Known pitfalls

- Nitpicking formatting, naming taste, or stylistic preferences and treating them as blocking defects.
- Reviewing only diff lines without reading the surrounding function or contract, missing broken invariants.
- Inventing low-value findings just to appear thorough when the change is clean.
- Reporting speculative bugs as confirmed facts without checking the actual code path.

## Recovery from errors

- Diff is too large to review at once -> group by component (contracts -> core logic -> security boundaries -> tests -> docs) and review each group in order.
- Unclear whether a behavior is intentional -> check `DECISIONS.md`, contracts, and tests before flagging it as a bug; if still ambiguous, mark it as a question rather than a confirmed defect.
