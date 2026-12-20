#!/usr/bin/env bash
# The full gate (TEST_PLAN §3). CI runs exactly this.
# Pass --no-audit only when the machine is offline; the report must then say audit was not run.
set -euo pipefail
cd "$(dirname "$0")/.."
audit=1
args=()
for arg in "$@"; do
  if [[ "$arg" == "--no-audit" ]]; then audit=0; else args+=("$arg"); fi
done
echo "== uv lock --check";            uv lock --check
echo "== ruff check";                 uv run --locked ruff check .
echo "== ruff format --check";        uv run --locked ruff format --check .
echo "== mypy";                       uv run --locked mypy src tests scripts/demo.py scripts/build_skill_zip.py
echo "== secrets scan";               uv run --locked python -I scripts/ain/scan_secrets.py --tracked
echo "== pytest with coverage";       uv run --locked pytest --cov --cov-report=term-missing ${args[@]+"${args[@]}"}
if [[ $audit == 1 ]]; then
  echo "== uv audit";                 uv audit
else
  echo "== uv audit: NOT RUN (--no-audit, offline)"
fi
echo "== all gates passed"
