#!/usr/bin/env bash
# Stop hook: refuse to let the turn end while the suite is red.
#
# Limits:
#   - Claude Code overrides a Stop hook after 8 consecutive blocks, so this
#     bounds iteration, it does not guarantee green
#   - inert in a repository with no planned change, so a fresh clone is not
#     gated
#   - not a trust boundary. CI is.
set -uo pipefail

# Claude Code sets CLAUDE_PROJECT_DIR; fall back to the inherited cwd so the
# script stays runnable by hand and by its own tests.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

cat >/dev/null   # drain the payload; this hook needs nothing from it

# Nothing planned yet means nothing to enforce.
if ! compgen -G "openspec/changes/*/tests.md" >/dev/null 2>&1; then
  exit 0
fi

# Injectable on purpose: this hook's own tests run inside `npm test`, so a
# hard-coded command would make the suite invoke the hook that invokes the
# suite, without end.
test_command=${REQUIRE_GREEN_TEST_CMD:-npm test}

if output=$(eval "$test_command" 2>&1); then
  exit 0
fi

tail=$(printf '%s' "$output" | tail -5)

if command -v jq >/dev/null 2>&1; then
  jq -n --arg tail "$tail" '{
    continue: false,
    stopReason: ("The test suite is red, so this turn is not finished.\n\n"
      + $tail
      + "\n\nFix the implementation. Do not edit a test to make it pass - if a "
      + "test is wrong, update the spec and the test plan together.")
  }'
else
  printf '{"continue":false,"stopReason":"The test suite is red, so this turn is not finished."}\n'
fi
exit 0
