#!/usr/bin/env bash
# Our quality gate: the same stages as the Week 8 lab.
# Every stage runs; the gate FAILS at the end if any stage failed.
# Usage: bash pipeline.sh            (all stages)
#        bash pipeline.sh lint test  (only some stages)

set -u
cd "$(dirname "$0")" || exit 1

FAILED=()
RESULTS=()
CODE="app.py models.py status.py pages"

stage() {  # stage NAME COMMAND...
  local name="$1"; shift
  echo
  echo "=== STAGE: $name ==="
  if "$@"; then
    RESULTS+=("PASS  $name")
  else
    RESULTS+=("FAIL  $name")
    FAILED+=("$name")
  fi
}

want() {  # want NAME: true if no stage list was given, or NAME is in it
  [ "$#" -eq 1 ] && return 0
  local n="$1"; shift
  for s in "$@"; do [ "$s" = "$n" ] && return 0; done
  return 1
}

stage_lint()    { ruff check . ; }
stage_test()    { python -m pytest --cov=app --cov=models --cov=status --cov=pages --cov-report=term-missing --cov-fail-under=80 -q ; }
stage_sast()    { bandit -q -r $CODE -ll -f custom --msg-template "{relpath}:{line}  {test_id} {severity}: {msg}" ; }
stage_secrets() {
  # Scans the files tracked by Git (not .venv). detect-secrets always exits 0, so we read its report.
  local report
  report=$(mktemp)
  detect-secrets scan --exclude-files '^tests/' > "$report" || return 1
  python - "$report" <<'PY'
import json, sys
found = json.load(open(sys.argv[1]))["results"]
for path, items in found.items():
    for item in items:
        print(f"{path}:{item['line_number']}  {item['type']}")
print("no secrets found" if not found else "")
sys.exit(1 if found else 0)
PY
}
stage_deps()    { pip-audit -r requirements.txt ; }
stage_docker()  {
  # Two cheap rules for the Dockerfile: a pinned base image, and a non-root user.
  local ok=0
  if grep -Eq '^FROM +[^ ]+:latest|^FROM +[^: ]+( |$)' Dockerfile; then
    echo "Dockerfile: base image is not pinned to a version tag"; ok=1
  fi
  if ! grep -Eq '^USER +[^ ]+' Dockerfile; then
    echo "Dockerfile: no USER line, the container runs as root"; ok=1
  fi
  [ $ok -eq 0 ] && echo "Dockerfile rules OK"
  return $ok
}

ALL=(lint test sast secrets deps docker)
for s in "${ALL[@]}"; do
  if want "$s" "$@"; then stage "$s" "stage_$s"; fi
done

echo
echo "=== SUMMARY ==="
printf '%s\n' "${RESULTS[@]}"
if [ "${#FAILED[@]}" -gt 0 ]; then
  echo
  echo "QUALITY GATE: FAILED (${#FAILED[@]} stage(s): ${FAILED[*]})"
  exit 1
fi
echo
echo "QUALITY GATE: PASSED"