#!/usr/bin/env bash
# The Act 0 sequence, paced for a recording. Run it under asciinema:
#
#   asciinema rec -c "./scripts/record-act0.sh" --overwrite docs/act0.cast
#
# Requires a clean tree - it checks out three other commits and restores.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

# Colour escapes land before the leading whitespace in vitest's summary and
# break a '^ +Tests' match. Recorded output stays readable without them.
export NO_COLOR=1

START=$(git branch --show-current)
if [ -n "$(git status --short)" ]; then
  echo "Working tree is dirty - commit or stash first." >&2
  exit 1
fi

C='\033[38;5;51m'; D='\033[38;5;244m'; Y='\033[38;5;220m'; R='\033[0m'
p()    { printf "${C}\$${R} %b\n" "$1"; }        # a prompt line
beat() { sleep "${1:-1.6}"; }
say()  { printf "\n${D}# %b${R}\n\n" "$1"; }
clean() { sed $'s/\x1b\\[[0-9;]*[a-zA-Z]//g' | tr -d '\r'; }
suite() { npm test 2>&1 | clean | grep -E '^ *Tests ' | tail -1; }

clear
beat 0.8
say "No spec. No constraints. Just the codebase."
p "claude 'Add a deployment gate check to this service'"
beat 2.2

say "What it wrote, against the spec's own tests"
git checkout -q 2fcce52
p "npm test"
suite
beat 2.4

say "Fix the obvious one - the promotion order was missing a stage"
git checkout -q 7a2ec9e
p "npm test"
suite
beat 2.4

say "Fix two more - distinct reason codes, author-independent approvals"
git checkout -q c564b78
p "npm test"
suite
beat 1.0
printf "${Y}  14 of 17 green. Would you approve this pull request?${R}\n"
beat 3.4

say "What is still failing"
p "npm test"
npm test 2>&1 | clean | grep -E '×' | head -3
beat 2.6

say "Read what it actually asserts"
p "TZ=UTC npx vitest run evaluate.freeze-window.test.ts"
TZ=UTC npx vitest run src/deploy-gate/evaluate.freeze-window.test.ts 2>&1 \
  | clean | grep -E 'AssertionError' | head -1 | cut -c1-88
beat 1.0
printf "${Y}  It returned allowed:true for a Friday-evening production deploy.${R}\n"
beat 3.2

say "Same code. Same tests. My laptop is set to Asia/Jakarta."
p "TZ=Asia/Jakarta npx vitest run"
TZ=Asia/Jakarta npx vitest run 2>&1 | clean | grep -E '^ *Tests ' | tail -1
beat 3.4

say "And on the servers that actually run it"
p "TZ=UTC npx vitest run"
TZ=UTC npx vitest run 2>&1 | clean | grep -E '^ *Tests ' | tail -1
p "TZ=America/New_York npx vitest run"
TZ=America/New_York npx vitest run 2>&1 | clean | grep -E '^ *Tests ' | tail -1
beat 1.2
printf "${Y}  Not wrong sometimes. Wrong everywhere except where it was written.${R}\n"
beat 3.4

say "The entire bug is two lines"
git checkout -q "$START"
p "git diff naive correct -- evaluate.ts"
git diff c564b78:src/deploy-gate/evaluate.ts "$START":src/deploy-gate/evaluate.ts \
  | grep -E '^[-+].*(getDay|getHours|Intl\.|timeZone:)' | head -4
beat 3.2

say "With the spec, and the tests that came from it"
p "npm run test:zones"
suite
beat 2.6
