# Tasks: add-demo-harness

RED before GREEN, same as the gate. Each task names the test that proves it.

## 1. Red phase — hook contract tests

- [x] 1.1 Write `src/hooks/protect-tests.test.ts` covering H1 through H5,
      driving `.claude/hooks/protect-tests.sh` through `execFile` with a
      `PreToolUse` payload on stdin.
      **Done when:** `npx vitest run src/hooks` fails with `ENOENT` on the
      missing script, and reports 5 tests for this file.
- [x] 1.2 Write `src/hooks/require-green.test.ts` covering H6 through H8.
      **Done when:** it fails the same way and the two files report 8 tests
      total.

## 2. Green phase — protect-tests hook

- [x] 2.1 Write `.claude/hooks/protect-tests.sh`: read the payload, collect the
      test paths from the *Coverage Matrix rows* of every
      `openspec/changes/*/tests.md`, and deny when the edit target is in that
      set. Reading every backticked path in the document was the first
      implementation and it was wrong — H3 caught it, because the test plan
      mentions its own counter-example path in prose.
      **Done when:** H1, H2 and H3 pass.
- [x] 2.2 Emit `permissionDecisionReason` text that names the spec as the thing
      to change instead of the test.
      **Done when:** H4 passes.
- [x] 2.3 Fall back to `exit 2` when `jq` cannot be resolved, never `exit 1`.
      **Done when:** H5 passes.

## 3. Green phase — require-green hook

- [x] 3.1 Write `.claude/hooks/require-green.sh`: run the suite and, when it
      fails, emit `{"continue": false, "stopReason": ...}`.
      **Done when:** H6 and H7 pass.
- [x] 3.2 Exit early with no decision when no `openspec/changes/*/tests.md`
      exists, so a fresh clone is not gated.
      **Done when:** H8 passes.

## 4. Wire the hooks

- [x] 4.1 Add `.claude/settings.json` registering `protect-tests.sh` on
      `PreToolUse` matching `Edit|Write`, and `require-green.sh` on `Stop`.
      **Done when:** the file exists and is valid JSON.
- [ ] 4.2 **Not verified — needs an interactive session.** Confirm both hooks
      appear in `/hooks`, then trigger a denial and a `Stop` block deliberately
      and read the transcript.
      **Done when:** you have personally seen each hook fire *through Claude
      Code's dispatch*, not only by piping a payload into the script. Both
      scripts are proven at the process level by `src/hooks/*.test.ts` and by
      CI; what remains unproven is the registration. Per the talk's own line: a
      gate you have not watched fail is not a gate.

## 5. CI — the actual trust boundary

- [x] 5.1 Add `.github/workflows/ci.yml` running, on pull requests: `npm ci`,
      `openspec validate --all --strict`, `npm run typecheck`,
      `npm run test:zones`, and a step re-proving both hooks still block.
      Actions pinned to immutable SHAs. Install `jq` explicitly.
      **Done when:** the workflow file parses and every command in it passes
      locally.
- [x] 5.3 Open a pull request and confirm all steps go green on the runner rather
      than only on this machine.
      **Done when:** the PR shows a green check. Verified — PR #2, run
      32426382272, `verify` passed in 27s: OpenSpec validate clean, tsc clean,
      25 tests passing in each of three timezones, and both hooks re-proved to
      block on the runner.
- [x] 5.2 Add `.github/dependabot.yml` for `npm` and `github-actions` with
      `cooldown: { default-days: 7 }`, matching the release-age gate already
      applied by hand when choosing vitest 4.1.10 over 4.1.11.
      **Done when:** the file validates and the cooldown is present.

## 6. Document the limits

- [x] 6.1 Add a README section listing what each gate does **not** cover:
      `exit 1` does not block, a timed-out `PreToolUse` hook fails open, a
      mistyped path disables a hook with only a warning, `Stop` is overridden
      after eight consecutive blocks, and none of it is a trust boundary
      against a human — CI is.
      **Done when:** every one of those five limits appears in the README.
- [x] 6.2 Record in the README that `protect-tests.sh` is phase-blind: editing a
      test is correct during RED and forbidden during GREEN, and this hook does
      not distinguish them.
      **Done when:** the limitation and its escape hatch are both stated.

## 7. Verification

- [x] 7.1 `npm run test:zones` still reports all tests passing with the hook
      tests included.
      **Done when:** the suite is green in all three timezones.
- [x] 7.2 `openspec validate --all --strict`.
      **Done when:** both changes validate and the command exits 0.
- [x] 7.3 Update the coverage matrix in tests.md to green.
      **Done when:** all 8 rows read green.
