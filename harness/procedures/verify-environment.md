---
id: "verify-environment"
summary: "Establish whether a repository's environment is ready for engineering work, with reproducible evidence instead of assumptions."
when_to_use: "Before starting or resuming work on a project; after any environment change (new host, new tool, updated runtime); when builds or tests fail for reasons that look environmental. Not for fixing a not-ready environment — use the prepare-environment procedure."
risk: "read"
inputs:
  - "A target repository directory (the project to be assessed)."
  - "A host with a POSIX shell (the tool runs tools/env-check.sh; contract: harness/tools/env-check.yaml)."
  - "The mission's authorization context, to interpret what may be fixed autonomously afterwards."
outputs:
  - "A readiness verdict (READY / NOT READY) backed by the tool's result envelope (JSON, evidence type: command)."
  - "The list of failed error-level checks and warnings, or an error envelope when the assessment itself could not run."
  - "A decision on the next step: proceed, fix (prepare-environment), or escalate to a human."
checks:
  - "The tool exits with a code matching its contract (0 assessment completed, 1 operation failure, 2 usage error) and stdout parses as a JSON envelope."
  - "When READY: data.ready is true and spot-checking one or two reported checks (e.g. which manifest was detected) matches reality."
  - "When NOT READY: every entry of data.checks with severity error and status fail is understood and either acted on or escalated."
---

# Verify environment

## Recommended approach

1. **Run the readiness tool under its contract** (from the repository root; adjust `--path` for another target):

   ```sh
   tools/env-check.sh --path <target-directory> --json
   ```

   `stdout` carries exactly one JSON result envelope (`ok`, `data`, `error`, `evidence`, `warnings`, `meta`); the human-readable per-check lines and verdict go to `stderr`. Diagnostics never mix with data.

2. **Interpret the envelope, not impressions:**

   | Result | Meaning | Next step |
   |---|---|---|
   | `ok: true`, `data.ready: true` | No error-level check failed; warnings (if any) are informational | Proceed with the engineering task; record the envelope as evidence in the mission report |
   | `ok: true`, `data.ready: false` | Assessment completed; some checks failed at error level | Read `data.checks`: every `severity: error, status: fail` entry must be resolved or escalated — usually via the prepare-environment procedure |
   | `ok: false`, `error.code: NOT_FOUND` | The target path does not exist | Fix the path; do not create directories blindly to make the error go away |
   | `ok: false`, `error.code: INVALID_INPUT` | Usage error (bad flag, path is a file, invalid tool name) | Correct the invocation per `--help` |
   | `ok: false`, `error.code: PRECONDITION_FAILED` | Only with `--fail-on-unready`: the verdict was NOT READY | `error.details.failed_checks` lists the failing check ids — same follow-up as the `ready: false` row |

3. **Decide what a failed check means for you.** Error-level failures block readiness (missing git, a runtime required by a detected manifest, a `--require-tool` entry). Warnings (not a git work tree, missing `AGENTS.md`/`README.md`) never block — weigh them against the project's context and the mission.

4. **For scripted/CI use**, add `--fail-on-unready` so the exit code carries the verdict (exit 1 on NOT READY); without it the exit code only signals assessment completion (exit 0), which is the contract's default semantics.

5. **Complement with the Host Capability Check** (inherited; Core CAPABILITIES.md, section 2) when the *host's* capabilities (web, MCP, connectors, background processes) matter to the mission. env-check covers project-level readiness; the Capability Check covers host-level capabilities. Neither replaces the other.

## Known pitfalls

- Treating warnings as failures: only error-level checks affect `data.ready`; a READY verdict with warnings is still READY.
- Parsing anything but stdout: stderr is for humans; mixing them breaks scripted interpretation.
- Assuming a detected manifest means a working setup: env-check performs static, structural checks — "runtime exists and manifest exists", not "dependencies installed and project builds". Dependency installation state is verified by the project's own commands (see prepare-environment).
- Running it on a *file* path or an environment with a stripped PATH and expecting project verdicts — the tool reports its own dependency problems honestly (git check fails) rather than guessing.

## Recovery from errors

- `NOT_FOUND` on a path that should exist → you are in the wrong working directory or the mission context names a different repo → re-read the mission context, correct `--path`.
- Envelope not valid JSON → stdout was polluted by something outside the tool (e.g. a shell profile) → run with a clean environment; never parse stderr.
- Tool itself missing (e.g. `sh: not found`) → the host lacks a POSIX shell → escalate: this is a host capability gap, not a project problem.
- A runtime check fails although the runtime exists → the runtime may not be in PATH for your session → verify with `command -v <runtime>`; if PATH is session-specific, fix the session environment (write-local action) and re-run.
