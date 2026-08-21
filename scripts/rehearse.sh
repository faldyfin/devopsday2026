#!/usr/bin/env bash
# Verifies every step of the demo runbook in README.md and restores the
# repository to a clean state. Run it the morning of the talk: the OpenSpec CLI
# ships often, and a release between rehearsal and stage is the likeliest way
# for this demo to break.
#
#   ./scripts/rehearse.sh
#
# Exits non-zero if any step no longer behaves as the runbook claims.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

# Vitest colours its summary whenever the terminal advertises colour, and the
# escape sequence lands BEFORE the leading whitespace - which defeats a plain
# '^ *Tests' match and returns an empty string. Asking for no colour is the
# prevention; clean() below is the belt and braces for tools that ignore it.
export NO_COLOR=1
FORCE_COLOR=0; export FORCE_COLOR

FAIL=0
chk() {
  # Strip carriage returns before comparing. Under a real terminal vitest ends
  # its summary line with CR, which both broke the comparison and made the
  # failure message look empty - the CR rewound the cursor and the closing
  # bracket overwrote the value. Piped output has no CR, so this only showed up
  # when the script was run by a human.
  set -- "${1//$'\r'/}" "${2//$'\r'/}" "${3:-}"
  if [ "$1" = "$2" ]; then
    printf '  \033[32m✓\033[0m %s\n' "$3"
  else
    printf '  \033[31m✗\033[0m %s\n      expected [%s]\n      got      [%s]\n' "$3" "$2" "$1"
    if [ -z "$1" ] && [ -n "${LAST_RAW:-}" ]; then
      printf '      ── raw output, last 6 lines ──\n'
      printf '%s' "$LAST_RAW" | tail -6 | sed 's/^/      | /'
      printf '      ── run ./scripts/diagnose.sh for the full picture ──\n'
    fi
    FAIL=1
  fi
}
# Captures the suite summary. Strips ANSI escapes and carriage returns, which
# differ between a pipe and a terminal, and keeps the raw output so a mismatch
# can explain itself instead of reporting an empty string.
# Strips ANSI escapes and carriage returns from captured output.
clean() { sed $'s/\x1b\\[[0-9;]*[a-zA-Z]//g' | tr -d '\r'; }

# Captures the suite summary, keeping the raw output so a mismatch can explain
# itself rather than reporting an empty string.
LAST_RAW=""
suite() {
  LAST_RAW=$(npm test 2>&1)
  printf '%s' "$LAST_RAW" | clean | grep -E '^ *Tests ' | tail -1 | sed 's/^ *Tests *//'
}
tz_suite() {  # $1 = timezone
  LAST_RAW=$(TZ="$1" npx vitest run 2>&1)
  printf '%s' "$LAST_RAW" | clean | grep -E '^ *Tests ' | tail -1 | sed 's/^ *Tests *//'
}
# Portable in-place edit. `sed -i` differs between BSD and GNU, and `sed -i''`
# on macOS silently writes a backup file next to the original - which is how
# this script first failed its own "working tree clean" check.
inplace() {
  local expr=$1 file=$2 tmp
  tmp=$(mktemp) || return 1
  sed -e "$expr" "$file" > "$tmp" && mv "$tmp" "$file"
}
parsed_scenarios() {
  openspec show add-deploy-gate --json --deltas-only \
    | jq '[.deltas[].requirement.scenarios|length]|add'
}

START_BRANCH=$(git branch --show-current)
if [ -n "$(git status --short)" ]; then
  echo "Working tree is dirty. Commit or stash first - Act 1 checks out other commits."
  git status --short
  exit 1
fi

echo "### Environment ###"
chk "$(cat .nvmrc)" "26" ".nvmrc pins Node 26"
chk "$(node --version | cut -d. -f1)" "v26" "running Node 26"
echo "  openspec $(openspec --version)  <- say this number from the stage"
chk "$(suite)" "25 passed (25)" "full suite green"

echo "### Act 1 - the peel ###"
for pair in "2fcce52:11 failed | 6 passed (17)" \
            "7a2ec9e:7 failed | 10 passed (17)" \
            "c564b78:3 failed | 14 passed (17)"; do
  ref=${pair%%:*}; want=${pair#*:}
  git checkout -q "$ref" 2>/dev/null || { chk "checkout failed" "$want" "peel $ref"; continue; }
  chk "$(suite)" "$want" "peel $ref  $(git log -1 --format=%s | cut -c1-46)"
done

echo "### Act 1 - same code, three machines ###"
git checkout -q c564b78
chk "$(tz_suite Asia/Jakarta)" \
    "17 passed (17)"              "naive PASSES on a Jakarta laptop"
chk "$(tz_suite UTC)" \
    "3 failed | 14 passed (17)"   "naive FAILS on a UTC runner"
chk "$(tz_suite America/New_York)" \
    "3 failed | 14 passed (17)"   "naive FAILS in New York"
git checkout -q "$START_BRANCH"

echo "### Act 3 - the silent scenario loss ###"
F=openspec/changes/add-deploy-gate/specs/deploy-gate/spec.md
chk "$(grep -c '^#### Scenario:' "$F")" "15" "file declares 15 scenarios"
chk "$(parsed_scenarios)"               "15" "parser sees 15"
inplace 's/^#### Scenario: Skipping canary/### Scenario: Skipping canary/' "$F"
chk "$(grep -c '^#### Scenario:' "$F")" "14" "one heading broken: file has 14"
chk "$(parsed_scenarios)"               "13" "one heading broken: parser sees 13"
chk "$(openspec validate add-deploy-gate --strict 2>&1 | clean | tail -1)" \
    "Change 'add-deploy-gate' is valid" "validator still reports valid"
git checkout -- "$F"

echo "### Act 4 - the TDD gate ###"
rm -rf openspec/changes/demo-gate
openspec new change demo-gate >/dev/null 2>&1
chk "$(openspec instructions apply --change demo-gate --json | jq -r '.state')" \
    "blocked" "apply is refused"
chk "$(openspec status --change demo-gate --schema spec-driven --json | jq -c '.applyRequires')" \
    '["tasks"]' "vanilla schema requires tasks only"
chk "$(openspec status --change demo-gate --schema spec-tdd --json | jq -c '.applyRequires')" \
    '["tests","tasks"]' "forked schema requires tests too"
rm -rf openspec/changes/demo-gate

echo "### Act 5 - the hooks ###"
chk "$(printf '%s' '{"tool_input":{"file_path":"src/deploy-gate/evaluate.promotion.test.ts"}}' \
      | ./.claude/hooks/protect-tests.sh | jq -r '.hookSpecificOutput.permissionDecision')" \
    "deny" "PreToolUse denies a cited test file"
chk "$(printf '%s' '{"tool_input":{"file_path":"src/deploy-gate/evaluate.ts"}}' \
      | ./.claude/hooks/protect-tests.sh | wc -c | tr -d ' ')" \
    "0" "PreToolUse allows a source file"
chk "$(printf '%s' '{}' | REQUIRE_GREEN_TEST_CMD='exit 1' ./.claude/hooks/require-green.sh | jq -r '.continue')" \
    "false" "Stop hook blocks while red"

echo "### Act 6 - archive folds specs ###"
CLONE=$(mktemp -d)
git clone -q --branch "$START_BRANCH" . "$CLONE"
( cd "$CLONE" \
  && openspec archive add-deploy-gate --yes >/dev/null 2>&1 \
  && printf '%s' "$(grep -c '^#### Scenario:' openspec/specs/deploy-gate/spec.md)" ) > /tmp/rehearse-archive
chk "$(cat /tmp/rehearse-archive)" "15" "all 15 scenarios survive the fold"
rm -rf "$CLONE" /tmp/rehearse-archive

echo "### Restored ###"
chk "$(git branch --show-current)" "$START_BRANCH" "back on $START_BRANCH"
chk "$(git status --short | wc -l | tr -d ' ')" "0" "working tree clean"

echo
if [ $FAIL -eq 0 ]; then
  printf '\033[32mAll runbook steps behave as README.md claims.\033[0m\n'
else
  printf '\033[31mSome steps drifted. Fix the runbook or the repo before presenting.\033[0m\n'
fi
exit $FAIL
