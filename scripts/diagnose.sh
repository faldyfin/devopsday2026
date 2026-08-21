#!/usr/bin/env bash
# Answers "why did rehearse.sh report an empty suite result?" by showing the
# raw, unfiltered truth instead of a filtered comparison.
#
#   ./scripts/diagnose.sh
#
# Paste the whole output back. It reads only; it changes nothing.
cd "$(dirname "$0")/.." || exit 1

hr() { printf '\n──── %s ────\n' "$1"; }

hr "interpreter"
echo "bash          : ${BASH_VERSION:-<not bash>}"
echo "interpreter   : $(ps -o comm= -p $$ 2>/dev/null || echo '?')"
echo "\$SHELL        : ${SHELL:-<unset>}"
echo "which bash    : $(command -v bash || echo MISSING)"

hr "toolchain on the script's PATH"
for t in node npm npx openspec jq git; do
  printf '%-10s %s\n' "$t" "$(command -v "$t" || echo '*** MISSING ***')"
done
echo
echo "node   : $(node --version 2>&1 | head -1)"
echo "npm    : $(npm --version 2>&1 | head -1)"
echo "npx    : $(npx --version 2>&1 | head -1)"

hr "environment that changes reporter output"
for v in CI FORCE_COLOR NO_COLOR TERM COLORTERM npm_config_loglevel VITEST; do
  printf '%-20s %s\n' "$v" "${!v:-<unset>}"
done

hr "does node_modules exist here?"
echo "cwd           : $(pwd)"
echo "node_modules  : $([ -d node_modules ] && echo present || echo '*** ABSENT ***')"
echo "vitest binary : $([ -x node_modules/.bin/vitest ] && echo present || echo '*** ABSENT ***')"

hr "RAW 'npm test' output, unfiltered, first 40 lines"
npm test > /tmp/diag-npm.txt 2>&1
code=$?
echo "exit code     : $code"
echo "bytes         : $(wc -c < /tmp/diag-npm.txt | tr -d ' ')"
echo "---8<---"
head -40 /tmp/diag-npm.txt | cat -v
echo "---8<---"

hr "does the summary line match what rehearse.sh looks for?"
echo -n "lines containing 'Tests' : "
grep -c "Tests" /tmp/diag-npm.txt || true
echo "those lines, escaped:"
grep -a "Tests" /tmp/diag-npm.txt | cat -v | sed 's/^/    /' | head -5
echo -n "matches '^ *Tests ' : "
grep -cE '^ *Tests ' /tmp/diag-npm.txt || true

hr "direct vitest, bypassing npm"
node_modules/.bin/vitest run > /tmp/diag-vitest.txt 2>&1
echo "exit code     : $?"
grep -a "Tests" /tmp/diag-vitest.txt | cat -v | sed 's/^/    /' | head -3

hr "done"
echo "Full logs kept at /tmp/diag-npm.txt and /tmp/diag-vitest.txt"
