#!/usr/bin/env bash
# Stop/SubagentStop hook: a agent may only finish when lint, types and unit tests are green.
# Exit 2 blocks the stop and feeds stderr back to the agent.
set -u
input=$(cat)

# Avoid endless loops: if we already blocked once in this stop cycle, let it go.
if printf '%s' "$input" | grep -q '"stop_hook_active": *true'; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

# Nothing changed in code or tests: nothing to check.
if git diff --quiet HEAD -- src tests e2e && [ -z "$(git ls-files --others --exclude-standard src tests e2e)" ]; then
  exit 0
fi

out=$( {
  uv run ruff check . &&
  uv run ruff format --check . &&
  uv run pyright &&
  uv run pytest -q
} 2>&1 )
status=$?

if [ $status -ne 0 ]; then
  echo "Quality gate rot. Du bist noch nicht fertig. Behebe die Ursache (Tests nicht abschwächen):" >&2
  printf '%s\n' "$out" | tail -40 >&2
  exit 2
fi
exit 0
