# Test Plan: add-demo-harness

## A note on this matrix

The forked `spec-tdd` schema instructs this artifact to map every
`#### Scenario:` in `specs/` to a test case. This change sets
`skip_specs: true`, so there are no scenarios to map. That is a real gap in the
schema, not a licence to skip testing — the instruction assumes every change
carries specs, and a tooling change legitimately does not.

The matrix below maps to the **documented behaviours in `design.md`** instead.
Recorded here rather than glossed over: the schema should say what to do when
specs are skipped, and it currently does not.

## Coverage Matrix

| Behaviour | Test ID | Test file | Status |
|---|---|---|---|
| Denies an edit to a test file cited in a coverage matrix | H1 | `src/hooks/protect-tests.test.ts` | green |
| Allows an edit to a source file | H2 | `src/hooks/protect-tests.test.ts` | green |
| Allows an edit to a test file no matrix cites | H3 | `src/hooks/protect-tests.test.ts` | green |
| The denial reason names the spec as the thing to change | H4 | `src/hooks/protect-tests.test.ts` | green |
| Falls back to a blocking exit code when `jq` is absent | H5 | `src/hooks/protect-tests.test.ts` | green |
| Blocks the turn ending while the suite is red | H6 | `src/hooks/require-green.test.ts` | green |
| Lets the turn end when the suite is green | H7 | `src/hooks/require-green.test.ts` | green |
| Is inert when the repository has no `tests.md` | H8 | `src/hooks/require-green.test.ts` | green |

**Behaviours in `design.md`:** 8 · **Rows above:** 8 · **Match:** yes
**Suite status:** 8/8 passing; 25/25 for the repository as a whole

A hook is a process contract — JSON on stdin, JSON on stdout, an exit code — so
every test drives the real script through `execFile` rather than reimplementing
its logic.

## Test Cases

### H1: Denies an edit to a test file cited in a coverage matrix

- **File:** `src/hooks/protect-tests.test.ts`
- **Command:** `npx vitest run src/hooks/protect-tests.test.ts`

**Arrange** — a `PreToolUse` payload with `tool_name: "Edit"` and
`tool_input.file_path` set to `src/deploy-gate/evaluate.promotion.test.ts`,
which the `add-deploy-gate` coverage matrix cites.
**Act** — run `.claude/hooks/protect-tests.sh` with the payload on stdin.
**Assert** — exit code 0, and stdout parses to
`hookSpecificOutput.permissionDecision === 'deny'`.

### H2: Allows an edit to a source file

**Arrange** — the same payload with `file_path` set to
`src/deploy-gate/evaluate.ts`.
**Act** — run the hook.
**Assert** — exit 0 and stdout contains no `deny` decision, so the normal
permission flow applies.

### H3: Allows an edit to a test file no matrix cites

**Arrange** — `file_path` set to `src/scratch/experiment.test.ts`, which
appears in no `tests.md`.
**Act** — run the hook.
**Assert** — no `deny` decision. A test that is not yet part of the contract is
not protected, which is the point of reading the matrix rather than globbing
`*.test.ts`.

### H4: The denial reason names the spec as the thing to change

**Arrange** — the H1 payload.
**Act** — run the hook.
**Assert** — `permissionDecisionReason` mentions the spec. A denial that does
not say what to do instead is a worse experience than no denial.

### H5: Falls back to a blocking exit code when `jq` is absent

**Arrange** — the H1 payload, with `PATH` set to an empty directory so `jq`
cannot be resolved.
**Act** — run the hook.
**Assert** — exit code **2**, not 1. `exit 1` is a non-blocking error in Claude
Code and the action would proceed. This test exists because that distinction is
the single easiest way to ship a gate that silently does nothing.

### H6: Blocks the turn ending while the suite is red

- **File:** `src/hooks/require-green.test.ts`
- **Command:** `npx vitest run src/hooks/require-green.test.ts`

**Arrange** — `REQUIRE_GREEN_TEST_CMD` set to a command that exits non-zero,
standing in for a red suite. A `Stop` payload on stdin. The command has to be
injectable: these tests run inside `npm test`, so a hook that hard-coded
`npm test` would recurse forever.
**Act** — run `.claude/hooks/require-green.sh`.
**Assert** — stdout parses to `continue === false` and `stopReason` names the
failing suite.

### H7: Lets the turn end when the suite is green

**Arrange** — `REQUIRE_GREEN_TEST_CMD` set to a command that exits zero,
standing in for a green suite. A `Stop` payload.
**Act** — run the hook.
**Assert** — no `continue: false` in stdout, exit 0.

### H8: Is inert when the repository has no `tests.md`

**Arrange** — run the hook with its working directory set to an empty temporary
directory.
**Act** — run the hook.
**Assert** — exit 0 and no blocking decision. A fresh clone with nothing
planned yet must not be gated, which resolves the first open question in
`design.md`.

## Red Proof

Run before either hook script exists. The expected failure is the script being
missing, which is what proves the tests reach for something unwritten:

```
$ npx vitest run src/hooks
 FAIL  src/hooks/protect-tests.test.ts > H1: denies an edit to a cited test file
   Error: spawn .../.claude/hooks/protect-tests.sh ENOENT

 Test Files  2 failed (2)
      Tests  8 failed (8)
```

Before declaring red, confirm 8 tests ran. A hook test that is skipped because
the script is missing counts as missing, not as passing.
