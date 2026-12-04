---
id: "prepare-environment"
summary: "Prepare a software development environment for a project until it passes readiness verification, resolving what is within permissions and escalating what is not."
when_to_use: "First session on a project; a new machine, container or agent session; after verify-environment reports NOT READY; after tooling or runtime changes. Not for tasks whose mission already guarantees a prepared environment without re-verification."
risk: "external"
inputs:
  - "A target repository directory and a mission that authorizes the work (including, explicitly or via the host sandbox, the installation actions needed — installing dependencies reaches the network, i.e. risk level external, Core ARCHITECTURE.md, section 6.1)."
  - "The verify-environment procedure (baseline and re-verification)."
  - "The project's own setup documentation (README, AGENTS.md, docs/)."
outputs:
  - "An environment that passes the readiness tool (verdict READY), or a documented list of blockers requiring human intervention."
  - "Evidence (envelopes, commands run, outcomes) suitable for the mission report."
checks:
  - "tools/env-check.sh --path <target> returns data.ready true (or every residual failure is classified as an escalated blocker, never silently ignored)."
  - "The project's own declared validation commands (if any) run successfully, or their failure is investigated and reported."
  - "No action exceeded the mission's permissions (network installs, global configuration changes) without authorization."
---

# Prepare environment

## Recommended approach

1. **Read what the project says about itself first.** Inspect `README.md`, `AGENTS.md`, docs, and the dependency manifests detected by verification (`data.project.manifests`). Project-specific setup instructions override generic ecosystem habits. This inspection is read-only and always allowed.

2. **Establish a baseline** with the verify-environment procedure (`tools/env-check.sh --path <target>`). Work from the failed error-level checks, not from guesswork.

3. **Resolve failed checks by category**, choosing the least invasive action that satisfies the project's documentation:

   | Failed check | Typical resolution (verify against project docs first) | Risk level |
   |---|---|---|
   | `tool:git` missing | Install git or move to a host that provides it; if installation exceeds permissions, escalate | `external` if installing |
   | `runtime:<x>` missing (manifest detected) | Install the runtime the way the project documents it (e.g. version manager, system package, container) | `external` (network) when downloading |
   | Dependency state (outside env-check scope) | Run the project's install command (e.g. `npm install`, `pip install -r requirements.txt`, `cargo fetch`) — prefer project-scoped environments (venv, local node_modules) over global installs when the project documents them | `execute` + `external` (network) |
   | `entry:agents-md` / `entry:readme` warnings | Create them only if the mission includes documentation work; otherwise treat as context, not a blocker | `write-local` if created |

   Installation commands listed here are **typical examples, not prescriptions** — the project's docs decide. Each is an `execute`/`external` action: perform it only inside the mission's authorization and the host sandbox, and record what you ran.

4. **Re-verify after every resolution round** (`verify-environment`). An environment is prepared only when the tool says READY and the project's own validation commands (if the project declares any) succeed. Iterate: verify → resolve → verify.

5. **Classify anything you cannot resolve** instead of working around it:

   - **Agent-resolvable (stay autonomous):** missing local dependencies, wrong PATH in the session, missing local config files the project documents, stale lockfile requiring a documented update.
   - **Requires human intervention (stop and escalate, per the inherited stop conditions):** missing credentials or paid services; permissions beyond the mission (system-wide installs, production access); host capability gaps (no shell, no network where the task requires it); anything requiring approval the mission did not grant.

6. **Record evidence as you go** (inherited Mission Standard, section 8): commands run and their outcomes, tool envelopes, what was escalated and why.

## Known pitfalls

- Installing dependencies without the mission authorizing network/external actions — this violates the inherited risk rules even when technically possible.
- Global installs that pollute the host for later sessions; prefer project-scoped environments unless the project documents otherwise.
- Fixing the *check* instead of the *cause*: creating an empty `AGENTS.md` or stub manifest to turn a check green silences the signal without resolving anything — treat that as a rejection criterion (RJ-style: success declared without the underlying condition being met).
- Declaring the environment ready from one successful command: readiness is the *conjunction* of the tool's checks plus the project's own validation commands.
- Ignoring warnings entirely: they do not block, but they often matter (e.g. project not under version control).

## Recovery from errors

- `pip3` missing but `python3` present → use `python3 -m pip` if the project's docs allow; if pip is absent from the installation, install it per project docs or escalate.
- Install fails mid-way with network errors → check the host network allowlist (report the limitation rather than seeking workarounds); retry only if the failure was transient and the mission permits it.
- `command -v <tool>` works interactively but env-check misses it → your shell session loaded a different PATH than the tool's process → fix the session PATH (export it before running) and re-run; do not weaken the tool.
- A project validation command fails after a successful readiness verdict → that is a project problem, not an environment one → investigate it as part of the mission (debugging), and if it invalidates the environment (e.g. wrong runtime version), return to step 3.
