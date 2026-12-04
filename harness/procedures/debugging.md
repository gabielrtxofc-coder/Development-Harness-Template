---
id: "debugging"
summary: "Investigate failures and unexpected behavior systematically, isolate the root cause, implement a verified fix with regression tests, and report any remaining uncertainty."
when_to_use: "When a test fails, a tool or application crashes, output contradicts expectations, or a regression is reported. Not for routine code auditing without a concrete symptom (use code-review)."
risk: "execute"
inputs:
  - "Observed failure: error message, stack trace, failing test output, exit code, or unexpected behavior."
  - "Access to the relevant source files, logs, and test commands (including tools/verify when available)."
outputs:
  - "Identified root cause (distinguished from surface symptoms) backed by reproduction evidence."
  - "A targeted fix addressing the root cause, plus a regression test preventing recurrence."
  - "Re-verification evidence proving the failure is resolved (or an honest statement of limitations if reproduction/confirmation was not possible)."
checks:
  - "The failure was reproduced (or the reason it could not be reproduced is explicitly documented)."
  - "The root cause is explained with concrete evidence (file, line, execution path, state)."
  - "A regression test covers the fixed bug (when feasible within the project's test setup)."
  - "Verification was re-run after the fix and passed without introducing new failures."
---

# Debugging

## Recommended approach

1. **Capture the exact symptom first.**
   - Record the exact command, inputs, exit code, stderr/stdout, stack trace, and environment state.
   - Do not start editing code before you can state precisely what failed and what was expected instead.

2. **Reproduce reliably and minimally.**
   - Run the smallest command that triggers the failure (e.g. `tools/verify --check <id>` or a minimal isolated reproducer in a temporary directory).
   - If the failure is intermittent, note the conditions under which it occurs (timing, environment variables, state).

3. **Gather evidence along the execution path.**
   - Read the stack trace or error origin bottom-up to locate where the invariant first broke.
   - Inspect the relevant code, inputs, configuration, and recent changes (`git diff`, `git log -n 5`).
   - Check logs, boundary conditions (null/empty, paths, symlinks, encoding, exit codes, timeouts), and contract expectations.

4. **Form hypotheses and separate symptoms from root causes.**
   - List 1–3 concrete hypotheses for *why* the failure occurs.
   - Test each hypothesis with targeted observation (reading code, inspecting state, running a focused check) until one is confirmed with evidence.
   - Ask: *"If I fix this line, am I fixing the underlying cause or only masking the symptom?"* Avoid band-aids (broad `try/except: pass`, loosening assertions, retrying blindly).

5. **Implement the root-cause fix.**
   - Make the smallest, clearest change that eliminates the root cause while preserving existing contracts and interfaces.
   - Check whether the same bug pattern exists in adjacent code paths.

6. **Add or adjust regression tests.**
   - Write a test that fails before the fix and passes after the fix, covering the exact failure mode.

7. **Re-verify thoroughly.**
   - Re-run the reproducer / failing check, then run the broader verification suite (`tools/verify --path .` or project test suite) per the [testing](testing.md) procedure.
   - If you cannot fully confirm the fix due to environment limits (e.g. external service unavailable), state clearly what was verified and what remains unverified.

## Known pitfalls

- Guessing a fix from the error message without reading the failing code path.
- Changing multiple unrelated things at once, making it impossible to tell what actually fixed the bug.
- Fixing only the symptom (e.g. suppressing an error) while leaving corrupted state or a broken invariant behind.
- Forgetting to add a regression test or forgetting to re-run the full suite after the fix.

## Recovery from errors

- Cannot reproduce locally -> compare environment differences (`tools/env-check.sh`), input data, and OS/runtime versions; if still unreproducible, document the exact steps tried and escalate with evidence.
- Fix resolves one test but breaks another -> stop and re-examine the contract/invariants; the first hypothesis may have been incomplete.
