#!/bin/sh
# env-check — assess whether a repository and its host environment are ready
# for engineering work (required tools, runtimes, project manifests).
#
# Tool of the Development Harness Template. Contract (authoritative):
#   harness/tools/env-check.yaml  (tool-contract/0.1)
# Procedure that consumes it: harness/procedures/verify-environment.md
#
# Read-only: never writes files, never accesses the network, never asks for input.
# Convention (inherited from TOOL_CONTRACTS.md, section 4.1):
#   stdout = result envelope JSON only; diagnostics = stderr.
#   Exit codes: 0 success · 1 operation failure (ok:false) · 2 usage/invalid input.
#
# License: MIT — Copyright (c) 2026 Development Harness Template contributors.

set -u

VERSION="0.1.0"
TOOL_ID="env-check"
OPERATION="check"

# ---------------------------------------------------------------- helpers ---

json_str() {
    # Escape a single-line string for JSON (input is validated to have no control chars).
    printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'
}

json_array_from_list() {
    # "a,b,c" -> ["a","b","c"]; empty -> []
    _jafl_in="$1" _jafl_out="[" _jafl_sep="" _jafl_oldIFS="$IFS"
    IFS=,
    for _jafl_item in $_jafl_in; do
        _jafl_out="$_jafl_out$_jafl_sep\"$(json_str "$_jafl_item")\""
        _jafl_sep=","
    done
    IFS=$_jafl_oldIFS
    printf '%s]' "$_jafl_out"
}

existing_from_list() {
    # dir,list -> only the entries that exist as files in dir (same order, comma list)
    _efl_dir="$1" _efl_in="$2" _efl_out="" _efl_sep="" _efl_oldIFS="$IFS"
    IFS=,
    for _efl_item in $_efl_in; do
        if [ -e "$_efl_dir/$_efl_item" ]; then
            _efl_out="$_efl_out$_efl_sep$_efl_item"
            _efl_sep=","
        fi
    done
    IFS=$_efl_oldIFS
    printf '%s' "$_efl_out"
}

usage() {
    cat <<'USAGE'
env-check — assess whether a repository/host environment is ready for engineering work.
Contract: harness/tools/env-check.yaml (tool-contract/0.1). Read-only; no network.

Usage:
  env-check.sh [--path DIR] [--require-tool NAME]... [--fail-on-unready] [--json]
               [--help] [--version]

Options:
  --path DIR            Target directory to assess (default: current directory).
  --require-tool NAME   Extra executable that must be found in PATH (repeatable;
                        each occurrence adds one error-level check).
  --fail-on-unready     Exit 1 with error code PRECONDITION_FAILED when the
                        verdict is NOT READY (useful in scripts/CI).
  --json                Explicit no-op: the default stdout output is already the
                        JSON result envelope (diagnostics always go to stderr).
  --help                Show this help.
  --version             Print "env-check <version>".

Output:
  stdout: result envelope JSON (TOOL_CONTRACTS.md, section 5):
          {"ok":true,"data":{"ready":bool,"target":...,"checks":[...],
           "project":{"manifests":[...]}},"error":null,"evidence":[...],
           "warnings":[...],"meta":{...}}
  stderr: human-readable summary lines and the verdict.

Exit codes:
  0  assessment completed (verdict is in data.ready; ok:true)
  1  operation failure: --path target missing (NOT_FOUND), or --fail-on-unready
     with a NOT READY verdict (PRECONDITION_FAILED); ok:false
  2  usage/invalid input (INVALID_INPUT); ok:false
USAGE
}

# Envelope emitters. stdout gets the envelope only; human text goes to stderr.
meta_fields() {
    printf '"tool":"%s","version":"%s","operation":"%s","duration_ms":%s' \
        "$TOOL_ID" "$VERSION" "$OPERATION" "$1"
}

emit_usage_error() { # $1 message  $2 hint  $3 details_json
    _eue_msg="$(json_str "$1")" _eue_hint="$(json_str "$2")"
    printf '{"ok":false,"data":null,"error":{"code":"INVALID_INPUT","message":"%s","retryable":false,"details":%s,"hint":"%s"},"evidence":[],"warnings":[],"meta":{%s}}\n' \
        "$_eue_msg" "$3" "$_eue_hint" "$(meta_fields 0)"
    printf 'env-check: usage error: %s\n' "$1" >&2
    printf 'env-check: run with --help for usage.\n' >&2
    exit 2
}

emit_error() { # $1 code  $2 message  $3 hint  $4 details_json  $5 duration_ms  $6 exit_code
    _ee_code="$1" _ee_msg="$(json_str "$2")" _ee_hint="$(json_str "$3")"
    printf '{"ok":false,"data":null,"error":{"code":"%s","message":"%s","retryable":false,"details":%s,"hint":"%s"},"evidence":[],"warnings":[],"meta":{%s}}\n' \
        "$_ee_code" "$_ee_msg" "$4" "$_ee_hint" "$(meta_fields "$5")"
    printf 'env-check: %s\n' "$2" >&2
    exit "$6"
}

# ------------------------------------------------------------------ args ---

target="."
fail_on_unready=0
require_tools=""

while [ $# -gt 0 ]; do
    case "$1" in
        --json)
            shift
            ;;
        --path)
            [ $# -ge 2 ] || emit_usage_error "--path requires a directory argument" "Pass the target directory, e.g. --path ." '{}'
            target="$2"
            shift 2
            ;;
        --require-tool)
            [ $# -ge 2 ] || emit_usage_error "--require-tool requires a tool name argument" "Pass an executable name, e.g. --require-tool python3" '{}'
            case "$2" in
                *[!A-Za-z0-9._+-]*|'')
                    emit_usage_error "invalid --require-tool value: '$2'" "Tool names must be non-empty and contain only [A-Za-z0-9._+-]" '{}'
                    ;;
            esac
            require_tools="$require_tools $2"
            shift 2
            ;;
        --fail-on-unready)
            fail_on_unready=1
            shift
            ;;
        --help)
            usage
            exit 0
            ;;
        --version)
            printf 'env-check %s\n' "$VERSION"
            exit 0
            ;;
        *)
            emit_usage_error "unknown option: $1" "Run with --help for the accepted options." '{}'
            ;;
    esac
done

# Target validation (contract: NOT_FOUND for missing target -> exit 1;
# INVALID_INPUT for a non-directory / control-char path -> exit 2).
case "$target" in
    *[[:cntrl:]]*)
        emit_usage_error "path contains control characters" "Pass a normal directory path." '{"argument":"<path>"}'
        ;;
esac
if [ ! -e "$target" ]; then
    emit_error "NOT_FOUND" \
        "target path does not exist: $target" \
        "Check the path and run again; use --path to point at the repository root." \
        "{\"path\":\"$(json_str "$target")\"}" 0 1
fi
if [ ! -d "$target" ]; then
    emit_error "env-check/TARGET_NOT_DIRECTORY" \
        "target path is not a directory: $target" \
        "Pass the repository directory as --path." \
        "{\"argument\":\"$(json_str "$target")\"}" 0 2
fi

# ------------------------------------------------------------------ checks ---

printf 'env-check %s - target: %s\n' "$VERSION" "$target" >&2

start_ts=$(date +%s)

checks_json="" ; sep="" ; warnings_json="" ; wsep=""
manifests_json="" ; msep=""
n_pass=0 ; n_fail_error=0 ; n_warn=0 ; failed_ids=""

add_check() { # $1 id  $2 severity (error|warn)  $3 status (pass|fail)  $4 detail
    checks_json="$checks_json$sep{\"id\":\"$(json_str "$1")\",\"severity\":\"$2\",\"status\":\"$3\",\"detail\":\"$(json_str "$4")\"}"
    sep=","
    case "$2:$3" in
        error:pass) _ac_tag="PASS" ; n_pass=$((n_pass + 1)) ;;
        error:fail)
            _ac_tag="FAIL"
            n_fail_error=$((n_fail_error + 1))
            failed_ids="$failed_ids$( [ -n "$failed_ids" ] && printf ',' )$1"
            ;;
        warn:pass) _ac_tag="PASS" ; n_pass=$((n_pass + 1)) ;;
        warn:fail)
            _ac_tag="WARN"
            n_warn=$((n_warn + 1))
            warnings_json="$warnings_json$wsep\"$(json_str "$4")\""
            wsep=","
            ;;
    esac
    printf '[%s] %s - %s\n' "$_ac_tag" "$1" "$4" >&2
}

add_manifest() { # $1 file  $2 ecosystem  $3 tools_csv  $4 lockfile_candidates_csv
    _am_locks="$(existing_from_list "$target" "$4")"
    manifests_json="$manifests_json$msep{\"file\":\"$(json_str "$1")\",\"ecosystem\":\"$(json_str "$2")\",\"tools\":$(json_array_from_list "$3"),\"lockfiles\":$(json_array_from_list "$_am_locks")}"
    msep=","
}

check_runtime() { # $1 executable  $2 manifest
    if command -v "$1" >/dev/null 2>&1; then
        add_check "runtime:$1" error pass "found in PATH (required by $2)"
    else
        add_check "runtime:$1" error fail "not found in PATH (required by $2)"
    fi
}

# Base checks (fixed order).
if command -v git >/dev/null 2>&1; then
    add_check "tool:git" error pass "git available in PATH"
else
    add_check "tool:git" error fail "git not found in PATH (required for version control work)"
fi

run_git_worktree_check() {
    if command -v timeout >/dev/null 2>&1; then
        timeout 30 git -C "$target" rev-parse --is-inside-work-tree >/dev/null 2>&1
    else
        git -C "$target" rev-parse --is-inside-work-tree >/dev/null 2>&1
    fi
}

if run_git_worktree_check; then
    add_check "git-repo" warn pass "target is inside a git work tree"
else
    add_check "git-repo" warn fail "target is not inside a git work tree (project may not be under version control yet)"
fi

if [ -f "$target/AGENTS.md" ]; then
    add_check "entry:agents-md" warn pass "AGENTS.md present (harness entry point)"
else
    add_check "entry:agents-md" warn fail "AGENTS.md not found (harness entry point convention)"
fi

if [ -f "$target/README.md" ]; then
    add_check "entry:readme" warn pass "README.md present"
else
    add_check "entry:readme" warn fail "README.md not found (project documentation convention)"
fi

# Project manifests and their runtimes (fixed order; root of the target only).
if [ -f "$target/package.json" ]; then
    add_manifest "package.json" node "node,npm" "package-lock.json,yarn.lock,pnpm-lock.yaml"
    check_runtime node package.json
    check_runtime npm package.json
fi

if [ -f "$target/pyproject.toml" ]; then
    add_manifest "pyproject.toml" python "python3,pip3" "poetry.lock,uv.lock"
    check_runtime python3 pyproject.toml
    check_runtime pip3 pyproject.toml
fi

requirements_found=0
for _f in "$target"/requirements*.txt; do
    [ -e "$_f" ] && requirements_found=1
done
if [ "$requirements_found" = 1 ]; then
    add_manifest "requirements*.txt" python "python3,pip3" ""
    check_runtime python3 "requirements*.txt"
    check_runtime pip3 "requirements*.txt"
fi

if [ -f "$target/Cargo.toml" ]; then
    add_manifest "Cargo.toml" rust "cargo" "Cargo.lock"
    check_runtime cargo Cargo.toml
fi

if [ -f "$target/go.mod" ]; then
    add_manifest "go.mod" go "go" "go.sum"
    check_runtime go go.mod
fi

if [ -f "$target/Gemfile" ]; then
    add_manifest "Gemfile" ruby "bundle" "Gemfile.lock"
    check_runtime bundle Gemfile
fi

if [ -f "$target/pom.xml" ]; then
    add_manifest "pom.xml" java-maven "mvn" ""
    check_runtime mvn pom.xml
fi

gradle_found=0
for _f in "$target"/build.gradle "$target"/build.gradle.kts; do
    [ -e "$_f" ] && gradle_found=1
done
if [ "$gradle_found" = 1 ]; then
    add_manifest "build.gradle(.kts)" java-gradle "gradle" ""
    if command -v gradle >/dev/null 2>&1; then
        add_check "runtime:gradle" error pass "gradle found in PATH (required by build.gradle(.kts))"
    elif [ -x "$target/gradlew" ]; then
        add_check "runtime:gradle" error pass "gradle wrapper (gradlew) available (gradle itself not in PATH)"
    else
        add_check "runtime:gradle" error fail "neither gradle in PATH nor a gradlew wrapper found (required by build.gradle(.kts))"
    fi
fi

if [ -f "$target/composer.json" ]; then
    add_manifest "composer.json" php "composer" "composer.lock"
    check_runtime composer composer.json
fi

if [ -f "$target/mix.exs" ]; then
    add_manifest "mix.exs" elixir "mix" "mix.lock"
    check_runtime mix mix.exs
fi

if [ -f "$target/pubspec.yaml" ]; then
    add_manifest "pubspec.yaml" dart "dart,flutter" "pubspec.lock"
    if command -v dart >/dev/null 2>&1 || command -v flutter >/dev/null 2>&1; then
        add_check "runtime:dart" error pass "dart or flutter found in PATH (required by pubspec.yaml)"
    else
        add_check "runtime:dart" error fail "neither dart nor flutter found in PATH (required by pubspec.yaml)"
    fi
fi

dotnet_first=""
for _f in "$target"/*.csproj; do
    [ -e "$_f" ] && { [ -z "$dotnet_first" ] && dotnet_first=${_f##*/}; }
done
for _f in "$target"/*.sln; do
    [ -e "$_f" ] && { [ -z "$dotnet_first" ] && dotnet_first=${_f##*/}; }
done
if [ -n "$dotnet_first" ]; then
    add_manifest "$dotnet_first" dotnet "dotnet" ""
    check_runtime dotnet "$dotnet_first"
fi

# Extra required tools from --require-tool (order given on the command line).
for _t in $require_tools; do
    if command -v "$_t" >/dev/null 2>&1; then
        add_check "tool:$_t" error pass "found in PATH (requested via --require-tool)"
    else
        add_check "tool:$_t" error fail "not found in PATH (requested via --require-tool)"
    fi
done

end_ts=$(date +%s)
duration_ms=$(( (end_ts - start_ts) * 1000 ))

ready="true"
[ "$n_fail_error" -gt 0 ] && ready="false"

# ------------------------------------------------------------- reporting ---

# Human-readable verdict on stderr (per-check lines were printed as they ran).
if [ "$n_fail_error" -gt 0 ]; then
    printf 'verdict: NOT READY (%d check(s) failed at error level, %d warning(s), %d passed)\n' \
        "$n_fail_error" "$n_warn" "$n_pass" >&2
else
    printf 'verdict: READY (%d check(s) failed at error level, %d warning(s), %d passed)\n' \
        "$n_fail_error" "$n_warn" "$n_pass" >&2
fi

ev_summary="assessed $target: $((n_pass + n_fail_error + n_warn)) checks ($n_fail_error failed at error level, $n_warn warning(s))"
ev_ref="tools/env-check.sh --path $(json_str "$target")"

if [ "$fail_on_unready" = 1 ] && [ "$n_fail_error" -gt 0 ]; then
    emit_error "PRECONDITION_FAILED" \
        "environment not ready: $n_fail_error error-level check(s) failed" \
        "Resolve the failed checks (see data of a run without --fail-on-unready, or the stderr summary) or escalate per the mission rules." \
        "{\"failed_checks\":$(json_array_from_list "$(printf '%s' "$failed_ids" | sed 's/^,//')")}" \
        "$duration_ms" 1
fi

printf '{"ok":true,"data":{"ready":%s,"target":"%s","checks":[%s],"project":{"manifests":[%s]}},"error":null,"evidence":[{"type":"command","summary":"%s","ref":"%s"}],"warnings":[%s],"meta":{%s}}\n' \
    "$ready" \
    "$(json_str "$target")" \
    "$checks_json" \
    "$manifests_json" \
    "$(json_str "$ev_summary")" \
    "$ev_ref" \
    "$warnings_json" \
    "$(meta_fields "$duration_ms")"
exit 0
