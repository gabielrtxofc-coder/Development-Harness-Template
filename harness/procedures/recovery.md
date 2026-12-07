---
id: "recovery"
summary: "Coordinate failure triage, root-cause recovery across environment, test, conflict, and integration failures, interruption resumption, and loop-breaking escalation."
when_to_use: "When verification fails, a regression appears, an environment or dependency problem blocks work, implementation/integration conflicts arise, a session resumes after interruption, or repeated fixes fail to make progress. Coordinates debugging.md, investigation.md, prepare-environment.md, and testing.md as a higher-level workflow."
risk: "external"
inputs:
  - "Observed problem: failing check/command output, error envelope, conflict, regression, or interrupted workspace state."
  - "The discovery baseline (project-discovery.md), active mission scope/permissions, and execution-rules.md."
  - "Any prior recovery attempts recorded in the session or in harness/reports/ via continuity.md."
outputs:
  - "A verified root-cause resolution within scope and permissions, backed by clean re-verification and regression checks — OR a clean Blocked/Escalated stop state with preserved workspace, evidence, and ruled-out hypotheses."
checks:
  - "Symptoms were separated from probable causes and routed to the appropriate mechanism before editing."
  - "Fixes stayed within scope and permissions without weakening tests, contracts, or approval gates."
  - "Both the failing check and broader regression checks were re-run after the fix."
  - "No-progress cycles were halted promptly with evidence and continuity state preserved."
---

# Recovery workflow

## 1. Role and delegation boundaries

This procedure is the **higher-level failure triage and recovery coordinator** invoked by [development.md](development.md) (§4.6) whenever execution diverges from expectations. It does **not** duplicate Phase 1 or Phase 2 procedures — it classifies the problem, routes diagnosis and repair to the right existing mechanism, guards against unproductive retry loops, and manages safe escalation:

- **Code-level defect reproduction & root-cause fix:** delegate to [debugging.md](debugging.md).
- **Unfamiliar subsystem, contract, or call-flow mapping:** delegate to [investigation.md](investigation.md).
- **Environment readiness diagnosis & repair:** delegate to [verify-environment.md](verify-environment.md) and [prepare-environment.md](prepare-environment.md).
- **Test selection & post-fix re-verification:** delegate to [testing.md](testing.md).
- **Regression & contract audit on the resulting diff:** delegate to [code-review.md](code-review.md).
- **Permission, scope, and Git safety boundaries:** governed by [execution-rules.md](../policies/execution-rules.md).

## 2. Ten-step operational recovery sequence

1. **Identify and characterize the failure.** Record the exact failing step, command, exit code, structured envelope (`error.code`, `retryable`, `failed_checks`), stderr/stdout snippet, and affected files. Classify the failure using §3.
2. **Distinguish symptoms from probable causes.** Separate what was observed (the error message or broken output) from where an invariant, precondition, or contract could have failed. Compare against the [project-discovery.md](project-discovery.md) baseline to distinguish a **new failure** from a **pre-existing baseline issue**.
3. **Consult logs, tests, history, and existing evidence.** Inspect full failure output, `git diff`, recent `git log`, tool contracts, and any prior recovery attempts recorded via [continuity.md](continuity.md) so ruled-out ideas are not retried.
4. **Formulate verifiable hypotheses.** State 1–3 concrete, falsifiable hypotheses ranked by evidence strength and blast radius, along with the fastest observation or check that confirms or refutes each.
5. **Investigate the root cause.** Execute the diagnostic route for the failure class (§3) — e.g., minimal reproduction and code-path trace via [debugging.md](debugging.md), contract inspection via [investigation.md](investigation.md), or `env-check` via [verify-environment.md](verify-environment.md) — until the cause is confirmed by evidence rather than guesswork.
6. **Determine a correction strategy.** Select the smallest root-cause fix (or an internal plan adjustment) compatible with [DECISIONS.md](../../DECISIONS.md), contracts, and [execution-rules.md](../policies/execution-rules.md). If every valid fix exceeds mission scope or permissions, skip directly to §4 (escalate).
7. **Execute the correction within scope and permissions.** Apply one coherent fix at a time. When fixing a code defect or regression, add or update a regression test per [debugging.md](debugging.md). Never silence errors, weaken assertions, spoof host approval (`APPROVAL_REQUIRED`), or overwrite protected pre-existing changes.
8. **Repeat relevant verifications.** Re-run the exact check or reproducer that failed, then run the broader suite proportional to risk per [testing.md](testing.md).
9. **Evaluate possible regressions.** Compare verification counts against the baseline and review the cumulative diff with [code-review.md](code-review.md) to confirm fixing issue A did not break invariant B or public interfaces.
10. **Record the result and any limitations.** Document the symptom, confirmed root cause, fix, re-verification evidence, and any residual limitation in the delivery and continuity records ([delivery-report.md](../templates/delivery-report.md), [continuity.md](continuity.md)).

## 3. Recovery playbooks by failure class

| Failure class | Diagnostic & recovery route | Guardrails |
|---|---|---|
| **Environment failures** (missing runtime/tool, broken `PATH`, stale cache) | Run [verify-environment.md](verify-environment.md); if `NOT READY`, follow [prepare-environment.md](prepare-environment.md) within granted permissions and re-verify | Never create fake binary stubs to turn `env-check` green; escalate host-level missing tools |
| **Failed tests** (unit, integration, contract, or schema failure) | Check baseline first; if in-scope, follow [debugging.md](debugging.md) (reproduce → isolate root cause → fix → add regression test) and re-run via [testing.md](testing.md) | Never weaken a valid test; change a test only when it demonstrably contradicts the authoritative specification |
| **Regressions** (previously passing check broken by current session edits) | Isolate offending hunks via `git diff`; inspect caller contracts ([investigation.md](investigation.md)); fix the broken invariant or selectively revert only your broken session hunk and redesign | Never run blanket `git reset`/`git checkout` that would discard pre-existing workspace changes ([execution-rules.md](../policies/execution-rules.md) §5) |
| **Unavailable dependencies** (missing package, restricted network, version mismatch) | Check stdlib, host tools, and already-installed packages first; verify network/manifest permissions ([execution-rules.md](../policies/execution-rules.md) §7) | If installation is unauthorized or unreachable and no stdlib/local alternative satisfies the contract, stop and escalate or record the limitation — never ship a silent no-op |
| **Implementation conflicts** (mutually incompatible requirements, API mismatch, dead-end approach) | Check authority order ([execution-rules.md](../policies/execution-rules.md) §1) and trace actual contracts ([investigation.md](investigation.md)); replan the technical approach autonomously if inside scope | If the conflict is between binding user/architectural instructions and priority rules cannot resolve it, stop and escalate |
| **Integration problems** (cross-module contract drift, broken relative links, schema mismatch, Git upstream divergence) | Validate against schemas/contracts (`ARCHITECTURE.md` §9, link checks); for Git divergence, `git fetch` and inspect commits without destructive rewrites; reconcile interfaces end-to-end | Never force-push, silently drop third-party changes, or update only one side of a shared contract |
| **Recovery after interruptions** (resumed session, partial edits, timeout, prior `Blocked` state) | Reconstruct state via [continuity.md](continuity.md) + `git status`/`git diff` + [verify-environment.md](verify-environment.md); verify which files are complete vs. half-edited before resuming | Do not blindly re-run non-idempotent commands or recreate existing work from scratch |
| **No-progress cycles** (repeated unsuccessful attempts) | Trigger the loop breaker in §4 immediately | Stop insisting once progress stalls; preserve evidence instead of thrashing |

## 4. Loop detection, safe halt, and escalation

Companion rule: [execution-rules.md](../policies/execution-rules.md) §12 ("Loop-breaking") requires every cycle to be justified by a new hypothesis or new evidence and a visible progress signal; when two consecutive cycles yield nothing new, change strategy or escalate. Insisting without new evidence wastes budget and compounds regressions. **Halt autonomous retries immediately** when any of these conditions holds:

1. **Duplicate attempt:** the proposed fix is identical or functionally equivalent to an attempt already tried in this or a prior session without new diagnostic evidence.
2. **Unnarrowed failure streak:** **three** consecutive hypothesis–fix–verify cycles on the same failure neither resolve it nor narrow the root cause with new verified facts.
3. **Oscillating regressions:** fixing check A breaks check B and fixing check B breaks check A, indicating an unresolved architectural or contract tension.
4. **Boundary reached:** the confirmed root cause requires an action outside mission scope or requiring human authorization ([execution-rules.md](../policies/execution-rules.md) §§9–10), or hits an unrecoverable host limitation.

**Safe halt protocol:**

1. Revert **only** unverified or broken speculative edits introduced during the failed recovery attempt, keeping verified session progress and all pre-existing baseline changes intact.
2. Run a quick sanity check (`git status`, `git diff`, and fast baseline checks if applicable) so the workspace is left in a known, clean-to-resume state.
3. Record all attempted hypotheses, exact commands/errors, confirmed facts, and the specific blocker using [continuity.md](continuity.md) and [delivery-report.md](../templates/delivery-report.md), then transition to `Blocked` or `Escalated` ([development.md](development.md) §5).
