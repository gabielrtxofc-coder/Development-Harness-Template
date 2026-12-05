#!/bin/sh
# Contract and behavior tests for tools/env-check.sh.
#
# Source of truth: harness/tools/env-check.yaml (tool-contract/0.1).
# Inherits the Core rule "examples are tests" (TOOL_CONTRACTS.md, section 10):
# every contract example is executed here and its expectation asserted.
#
# Requirements: POSIX sh, git, sed, date (present in any dev host), and
# python3 for JSON assertions (fixtures are created in a temp dir; nothing
# outside it is touched; the tests are read-only elsewhere and never hit the
# network).
#
# Usage: tools/env-check.test.sh   (exit 0 = all pass; 1 = failures; details on stderr)

set -u

here=$(cd "$(dirname "$0")" && pwd)
TOOL="$here/env-check.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
trap 'rm -rf "$TMP"; exit 130' INT TERM HUP

pass_count=0
fail_count=0

ok()  { printf 'ok   %s\n' "$1"; pass_count=$((pass_count + 1)); }
bad() { printf 'FAIL %s\n' "$1" >&2; fail_count=$((fail_count + 1)); }

OUT="$TMP/out"; ERR="$TMP/err"; CODE="$TMP/code"
run_tool() { # args... -> writes $OUT (stdout), $ERR (stderr), $CODE (exit code)
    "$TOOL" "$@" >"$OUT" 2>"$ERR"
    printf '%s' "$?" >"$CODE"
}

# JSON assertion helper: tools/env-check.test.sh uses python3 for robust parsing.
PYJSON="$TMP/jget.py"
cat >"$PYJSON" <<'PYEOF'
import json, sys

d = json.load(open(sys.argv[1]))
expr = sys.argv[2]

def fmt(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, (dict, list)):
        return json.dumps(v, separators=(',', ':'), sort_keys=True)
    return v if v is not None else 'None'

if expr == '@keys':
    print(','.join(sorted(d.keys()))); raise SystemExit
if expr == '@failids':
    print(','.join(c['id'] for c in d['data']['checks']
                   if c['severity'] == 'error' and c['status'] == 'fail')); raise SystemExit
if expr == '@manifestfiles':
    print(','.join(m['file'] for m in d['data']['project']['manifests'])); raise SystemExit
if expr == '@data':
    print(json.dumps(d['data'], separators=(',', ':'), sort_keys=True)); raise SystemExit
cur = d
for part in expr.split('.'):
    if isinstance(cur, list):
        cur = cur[int(part)]
    elif isinstance(cur, dict):
        cur = cur.get(part)
print(fmt(cur))
PYEOF

expect() { # $1 description  $2 json-expr  $3 expected
    _e_got="$(python3 "$PYJSON" "$OUT" "$2" 2>"$TMP/pyerr")" || {
        bad "$1 (json parse failed: $(head -c 200 "$TMP/pyerr"))"; return; }
    if [ "$_e_got" = "$3" ]; then ok "$1"; else bad "$1 (got: $_e_got | want: $3)"; fi
}

expect_code() { # $1 description  $2 expected exit code
    if [ "$(cat "$CODE")" = "$2" ]; then ok "$1"; else bad "$1 (exit $(cat "$CODE") != $2)"; fi
}

# ---------------------------------------------------------- fixtures ---

# Restricted PATH dirs (to make negative scenarios deterministic on any host).
make_bin() { # $1 dir  $2... binaries to expose
    _mb_dir="$1"; mkdir -p "$_mb_dir"; shift
    for _mb_b in "$@"; do
        _mb_src="$(command -v "$_mb_b")" || { printf 'missing %s for fixture\n' "$_mb_b" >&2; exit 1; }
        ln -s "$_mb_src" "$_mb_dir/$_mb_b"
    done
}
BIN_MIN="$TMP/bin-min"      ; make_bin "$BIN_MIN" sh sed date git
BIN_NO_PY="$TMP/bin-nopy"   ; make_bin "$BIN_NO_PY" sh sed date git
BIN_PY="$TMP/bin-py"        ; make_bin "$BIN_PY" sh sed date git python3 pip3

F_EMPTY="$TMP/empty"          ; mkdir -p "$F_EMPTY"
F_REPO="$TMP/repo"            ; mkdir -p "$F_REPO"
F_NODE="$TMP/nodeproj"        ; mkdir -p "$F_NODE"
F_PY="$TMP/pyproj"            ; mkdir -p "$F_PY"

(cd "$F_REPO" && git init -q)
: >"$F_REPO/AGENTS.md"
printf 'demo project\n' >"$F_REPO/README.md"
printf '{"name":"demo","version":"0.0.0"}\n' >"$F_NODE/package.json"
printf '[project]\nname = "demo"\nversion = "0.0.0"\n' >"$F_PY/pyproject.toml"

# --------------------------------------------------------------- tests ---

# T01/T02 --help / --version
run_tool --help
expect_code "T01a --help exits 0" 0
grep -q "env-check" "$OUT" && grep -q "Usage:" "$OUT" && ok "T01b --help prints usage" || bad "T01b --help prints usage"
run_tool --version
expect_code "T02 --version exits 0" 0
grep -q "env-check 0.1.0" "$OUT" && ok "T02b --version prints tool version" || bad "T02b --version prints tool version"

# T03 unknown option -> INVALID_INPUT, exit 2
run_tool --bogus
expect_code "T03a unknown option exits 2" 2
expect "T03b unknown option -> ok:false" "ok" "false"
expect "T03c unknown option -> INVALID_INPUT" "error.code" "INVALID_INPUT"

# T04 missing target -> NOT_FOUND, exit 1
run_tool --path "$TMP/does-not-exist"
expect_code "T04a missing target exits 1" 1
expect "T04b missing target -> NOT_FOUND" "error.code" "NOT_FOUND"
expect "T04c missing target path recorded" "error.details.path" "$TMP/does-not-exist"

# T05 file as target -> env-check/TARGET_NOT_DIRECTORY (maps_to INVALID_INPUT), exit 2
printf 'x' >"$TMP/plainfile"
run_tool --path "$TMP/plainfile"
expect_code "T05a file-as-target exits 2" 2
expect "T05b file-as-target -> env-check/TARGET_NOT_DIRECTORY" "error.code" "env-check/TARGET_NOT_DIRECTORY"

# T06 control characters in path -> INVALID_INPUT, exit 2
run_tool --path "$TMP/$(printf 'bad\tpath')"
expect_code "T06a control-char path exits 2" 2
expect "T06b control-char path -> INVALID_INPUT" "error.code" "INVALID_INPUT"

# T07 invalid --require-tool name -> INVALID_INPUT, exit 2
run_tool --require-tool "bad name;"
expect_code "T07a invalid tool name exits 2" 2
expect "T07b invalid tool name -> INVALID_INPUT" "error.code" "INVALID_INPUT"

# T08 empty dir, full PATH -> assessment ok, ready (warnings only)
run_tool --path "$F_EMPTY"
expect_code "T08a empty dir exits 0" 0
expect "T08b empty dir -> ok:true" "ok" "true"
expect "T08c empty dir -> ready:true (warnings do not fail)" "data.ready" "true"
python3 - "$ERR" <<'PY' && ok "T08d warnings reported on stderr" || bad "T08d warnings reported on stderr"
import sys
lines = open(sys.argv[1]).read()
raise SystemExit(0 if "[WARN]" in lines else 1)
PY

# T09 git repo fixture, full PATH -> ready, zero warnings, envelope shape
run_tool --path "$F_REPO"
expect_code "T09a repo fixture exits 0" 0
expect "T09b repo fixture -> ready:true" "data.ready" "true"
expect "T09c repo fixture -> no warnings" "warnings" "[]"
expect "T09d meta.tool" "meta.tool" "env-check"
expect "T09e meta.operation" "meta.operation" "check"
expect "T09f envelope keys complete" "@keys" "data,error,evidence,meta,ok,warnings"
expect "T09g evidence[0].type" "evidence.0.type" "command"
expect "T09h evidence[0].ref uses valid CLI command" "evidence.0.ref" "tools/env-check.sh --path $F_REPO"

# T10 node project without node in PATH -> not ready, ok:true, exit 0
env PATH="$BIN_NO_PY" "$TOOL" --path "$F_NODE" >"$OUT" 2>"$ERR"; printf '%s' "$?" >"$CODE"
expect_code "T10a node project w/o node exits 0 (verdict in data)" 0
expect "T10b node project w/o node -> ok:true" "ok" "true"
expect "T10c node project w/o node -> ready:false" "data.ready" "false"
expect "T10d runtime:node failed" "@failids" "runtime:node,runtime:npm"
expect "T10e manifest detected" "@manifestfiles" "package.json"

# T11 --fail-on-unready on not-ready fixture -> PRECONDITION_FAILED, exit 1
env PATH="$BIN_NO_PY" "$TOOL" --path "$F_NODE" --fail-on-unready >"$OUT" 2>"$ERR"; printf '%s' "$?" >"$CODE"
expect_code "T11a --fail-on-unready exits 1" 1
expect "T11b --fail-on-unready -> PRECONDITION_FAILED" "error.code" "PRECONDITION_FAILED"
expect "T11c failed checks recorded" "error.details.failed_checks" '["runtime:node","runtime:npm"]'

# T12 python project with python3/pip3 available (restricted PATH) -> ready
env PATH="$BIN_PY" "$TOOL" --path "$F_PY" >"$OUT" 2>"$ERR"; printf '%s' "$?" >"$CODE"
expect_code "T12a python project w/ python exits 0" 0
expect "T12b python project -> ready:true" "data.ready" "true"
expect "T12c manifest detected" "@manifestfiles" "pyproject.toml"

# T13 --require-tool with a missing binary -> not ready
run_tool --path "$F_REPO" --require-tool "definitely-not-a-real-binary-xyz"
expect "T13a missing required tool -> ready:false" "data.ready" "false"
expect "T13b missing required tool id recorded" "@failids" "tool:definitely-not-a-real-binary-xyz"

# T14 contract examples are tests (TOOL_CONTRACTS.md section 10)
# ex1 "ready-repo": tools/env-check.sh --json --path .  -> ok:true, ready true here
run_tool --json --path "$here/.."
expect_code "T14a ex1 ready-repo exits 0" 0
expect "T14b ex1 -> ok:true" "ok" "true"
expect "T14c ex1 -> data.ready:true on this repository" "data.ready" "true"
# ex2 "missing-target": tools/env-check.sh --path <missing> -> ok:false NOT_FOUND
run_tool --path "$TMP/definitely-missing-target"
expect_code "T14d ex2 missing-target exits 1" 1
expect "T14e ex2 -> error.code NOT_FOUND" "error.code" "NOT_FOUND"
# ex3 "not-ready-fail-flag": --fail-on-unready on unready project -> ok:false PRECONDITION_FAILED
env PATH="$BIN_NO_PY" "$TOOL" --path "$F_NODE" --fail-on-unready >"$OUT" 2>"$ERR"; printf '%s' "$?" >"$CODE"
expect_code "T14f ex3 not-ready-fail-flag exits 1" 1
expect "T14g ex3 -> error.code PRECONDITION_FAILED" "error.code" "PRECONDITION_FAILED"

# T15 this repository: no language manifests detected, harness files present
run_tool --path "$here/.."
expect "T15a this repo -> no language manifests" "@manifestfiles" ""
expect "T15b this repo -> agents-md check passes" "data.checks.2.status" "pass"

# T16 stdout purity: exactly one JSON line on stdout; diagnostics on stderr
run_tool --path "$F_REPO"
[ "$(wc -l <"$OUT")" = "1" ] && ok "T16a stdout is a single line (envelope only)" || bad "T16a stdout is a single line (envelope only)"
python3 - "$ERR" <<'PY' && ok "T16b diagnostics on stderr" || bad "T16b diagnostics on stderr"
import sys
raise SystemExit(0 if len(open(sys.argv[1]).read().strip()) > 0 else 1)
PY

# T17 determinism: same input -> identical data object (duration excluded)
run_tool --path "$F_REPO"; cp "$OUT" "$TMP/run1"
run_tool --path "$F_REPO"
[ "$(python3 "$PYJSON" "$TMP/run1" "@data")" = "$(python3 "$PYJSON" "$OUT" "@data")" ] \
    && ok "T17 data identical across runs (deterministic)" || bad "T17 data identical across runs (deterministic)"

# ------------------------------------------------------------- summary ---

printf '%d passed, %d failed\n' "$pass_count" "$fail_count"
[ "$fail_count" = 0 ]
