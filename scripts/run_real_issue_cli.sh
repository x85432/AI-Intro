#!/usr/bin/env bash
# Run the real Handoff pipeline (`handoff scan`: inputs -> filters -> detector -> drafter -> writer)
# on each real-issue case. One HANDOFF.md per case, plus the console log.
#
# Usage (from the repo root, API key already set, files fetched with scripts/fetch_real_issue_cases.py):
#   bash scripts/run_real_issue_cli.sh docs/eval/real-issues-cli-flash-lite
# Re-running with the same directory skips cases that already have a HANDOFF.md.
set -u

OUT="${1:?give an output directory, e.g. docs/eval/real-issues-cli-flash-lite}"
PY="${PYTHON:-.venv/bin/python}"
WAIT="${WAIT_SECONDS:-20}"
CASES_DIR="tests/real_issue_cases"

mkdir -p "$OUT"
{
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "commit: $(git rev-parse HEAD)"
  echo "dirty_worktree: $([ -n "$(git status --porcelain -- handoff CLAUDE.md scripts tests/real_issue_cases)" ] && echo true || echo false)"
  echo "model: ${HANDOFF_MODEL:-default (see handoff/drafter.py)}"
} >> "$OUT/run.txt"

"$PY" - "$CASES_DIR/cases.json" <<'EOF' > "$OUT/.cases"
import json, sys
m = json.load(open(sys.argv[1]))
for c in (m if isinstance(m, list) else m["cases"]):
    print(c["id"] + "\t" + " ".join(c["files"]))
EOF

while IFS=$'\t' read -r id files; do
  dest="$OUT/$id"
  if [ -f "$dest/HANDOFF.md" ]; then
    echo "$id: already done, skipping"
    continue
  fi
  mkdir -p "$dest"
  paths=()
  for f in $files; do paths+=("$CASES_DIR/$f"); done
  echo "$id: running handoff scan on ${#paths[@]} file(s)"
  "$PY" -m handoff scan "${paths[@]}" -o "$dest/HANDOFF.md" > "$dest/console.log" 2>&1
  status=$?
  echo "exit: $status" >> "$dest/console.log"
  echo "$id: exit $status (see $dest/console.log)"
  sleep "$WAIT"
done < "$OUT/.cases"
rm -f "$OUT/.cases"
