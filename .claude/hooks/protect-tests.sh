#!/usr/bin/env bash
# PreToolUse hook: refuse to edit a test file that a change's coverage matrix
# cites. Tests named in tests.md are part of the contract; the way to change
# expected behaviour is to change the spec, not the assertion.
#
# Limits, stated because an unstated limit is worse than no gate:
#   - phase-blind: editing a test is legitimate during RED, forbidden during
#     GREEN, and this hook does not distinguish the two
#   - not a trust boundary: anyone can delete this file. CI is the boundary.
set -uo pipefail

# Claude Code sets CLAUDE_PROJECT_DIR; fall back to the inherited cwd so the
# script stays runnable by hand and by its own tests.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

# Checked first, and with a shell builtin, so this still works when PATH is
# empty. exit 2 blocks the tool call; exit 1 would NOT - it is a non-blocking
# error and the edit would proceed.
if ! command -v jq >/dev/null 2>&1; then
  echo "protect-tests: jq not found; blocking rather than failing open" >&2
  exit 2
fi

payload=$(cat)
target=$(printf '%s' "$payload" | jq -r '.tool_input.file_path // empty')

[ -z "$target" ] && exit 0

# Only Coverage Matrix rows count, not every backticked path in the document.
# Reading the whole file would protect anything merely *mentioned* in prose -
# including the counter-example paths the test plan uses to describe what is
# deliberately NOT protected.
protected=$(awk -F'|' 'NF>=5 {print $4}' openspec/changes/*/tests.md 2>/dev/null \
  | tr -d ' `' | grep '\.test\.ts$' | sort -u)

[ -z "$protected" ] && exit 0

while IFS= read -r candidate; do
  [ -z "$candidate" ] && continue
  case "$target" in
    *"$candidate")
      jq -n --arg path "$candidate" '{
        hookSpecificOutput: {
          hookEventName: "PreToolUse",
          permissionDecision: "deny",
          permissionDecisionReason: (
            "\($path) is cited in a tests.md coverage matrix, so it is part of "
            + "the behaviour contract. Change the spec first, then the test "
            + "plan - never the assertion. If the test is genuinely wrong, "
            + "update specs/ and tests.md in the same change."
          )
        }
      }'
      exit 0
      ;;
  esac
done <<< "$protected"

exit 0
