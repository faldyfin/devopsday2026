# Tasks: add-deploy-gate

Work the TDD loop per the schema's apply instruction: RED, then GREEN, then
REFACTOR. A task is complete only when the tests it names pass. During GREEN,
never edit a test to make it pass — if a test is wrong, stop and update the
spec first.

## 1. Project bootstrap

- [x] 1.1 Add `package.json` with `typescript` and `vitest` as dev dependencies,
      a `test` script running `vitest run`, and no runtime dependencies.
      **Done when:** `npx vitest run` executes and reports "No test files found"
      rather than a module error.
- [x] 1.2 Add `tsconfig.json` with `strict: true`, `target: ES2022`,
      `moduleResolution: bundler`, and `noUncheckedIndexedAccess: true`.
      **Done when:** `npx tsc --noEmit` exits 0 on an empty `src/`.
- [x] 1.3 Add `.nvmrc` pinning Node 26, per the `Intl` timezone-data risk in
      design.md.
      **Done when:** the file exists and `node --version` matches it locally.
- [x] 1.4 Add a `README.md` stating in the first paragraph that this is a
      conference demo repository and that the three policy rules are deliberate
      fixtures which must not be "corrected".
      **Done when:** the warning is visible without scrolling.

## 2. Red phase — tests before implementation

- [x] 2.1 Write `src/deploy-gate/evaluate.decision.test.ts` covering T1, T2 and
      T15 exactly as specified in tests.md, including the scenario name in each
      test title.
      **Done when:** the file exists and `npx vitest run` fails with the
      import-resolution error shown in the tests.md Red Proof.
- [x] 2.2 Write `src/deploy-gate/evaluate.promotion.test.ts` covering T3, T4, T5
      and T6.
      **Done when:** it fails for the same resolution reason, not an assertion.
- [x] 2.3 Write `src/deploy-gate/evaluate.approvals.test.ts` covering T7, T8, T9
      and T10.
      **Done when:** it fails for the same resolution reason.
- [x] 2.4 Write `src/deploy-gate/evaluate.freeze-window.test.ts` covering T11,
      T12, T13 and T14. T12 must assert the decision under `TZ=UTC`.
      **Done when:** it fails for the same resolution reason.
- [x] 2.5 Create `src/deploy-gate/evaluate.ts` exporting the `Environment`,
      `ReasonCode`, `DeployRequest` and `Decision` types plus an unimplemented
      `evaluate` that returns `{ allowed: false }`.
      **Done when:** `npm test` reports **16 failed | 1 passed (17)** — the
      second red state in tests.md. 15 test IDs, 17 invocations because T4 is
      parameterised. T6 passes against the stub by accident; that is recorded
      in tests.md rather than hidden.

## 3. Green phase — decision shape and rule precedence

- [x] 3.1 Implement the `Decision` return contract: `allowed: true` carries no
      `reason`; `allowed: false` always carries one of the four literal reason
      codes, typed as a string union.
      **Done when:** T1 and T2 pass.
- [x] 3.2 Implement rule evaluation in the documented precedence order —
      promotion, then approvals, then freeze window — returning on the first
      violation.
      **Done when:** T15 passes and T1, T2 still pass.

## 4. Green phase — environment promotion order

- [x] 4.1 Implement the four-stage order `dev → staging → canary → prod`, with
      `dev` accepting a `null` predecessor.
      **Done when:** T3 and T4 pass.
- [x] 4.2 Reject non-adjacent forward promotion with `canary_required`, and any
      backward promotion with `invalid_promotion`.
      **Done when:** T5 and T6 pass, with distinct reason codes.

## 5. Green phase — production approval quorum

- [x] 5.1 Require two approvals for `prod`, excluding any approval whose
      approver equals `commitAuthor` before counting.
      **Done when:** T7, T8 and T9 pass.
- [x] 5.2 Skip the quorum check entirely for environments below `prod`.
      **Done when:** T10 passes and T7 through T9 still pass.

## 6. Green phase — production freeze window

- [x] 6.1 Resolve the request instant to `Asia/Jakarta` weekday and hour using
      `Intl.DateTimeFormat` with an explicit `timeZone`. Do not read the ambient
      timezone and do not call `new Date()` inside the module.
      **Done when:** T11 and T12 pass.
- [x] 6.2 Apply the window from Friday 15:00 to Monday 09:00 inclusive of the
      opening edge and exclusive of the closing edge, and only for `prod`.
      **Done when:** T13 and T14 pass.
- [x] 6.3 Prove timezone independence by running the full suite under two
      unrelated zones.
      **Done when:** `npm run test:zones` reports 17 passed in all three of
      `UTC`, `America/New_York` and `Asia/Jakarta`.

## 7. CLI entry point

The CLI carries no policy of its own — it parses arguments, calls `evaluate`,
and prints the decision. That is why it has no spec requirement. Any policy
logic that appears here is a bug, because it would be behaviour with no
requirement behind it.

- [x] 7.1 Add `src/cli.ts` accepting `--from`, `--to`, `--author`,
      `--approve` (repeatable) and `--at`, printing the decision as JSON and
      exiting 0 when allowed, 1 when not.
      **Done when:** the staging-to-prod jump prints
      `{"allowed":false,"reason":"canary_required"}` and exits 1.
- [x] 7.2 Confirm `--at` accepts an ISO instant with an offset, so the freeze
      window can be demonstrated on stage without touching the system clock —
      this resolves the first open question in design.md.
      **Done when:** `--at 2026-08-21T16:00:00+07:00` on an otherwise valid
      prod deploy prints `freeze_window_active`.

## 8. Verification before archive

- [x] 8.1 Confirm every row in the tests.md Coverage Matrix reads `green` and
      that the scenario count still matches the row count.
      **Done when:** all 15 rows read green and the scenario count still
      matches the row count.
- [x] 8.2 Run `openspec validate add-deploy-gate --strict`.
      **Done when:** it reports the change is valid and exits 0.
- [x] 8.3 Run `npx tsc --noEmit` across the project.
      **Done when:** it exits 0 with `strict` enabled.

## Out of scope for this change

The demo harness is deliberately not here, because this change's proposal
declares only the `deploy-gate` capability. It needs its own change:

- the forked `spec-tdd` schema is already in the repository, but the
  `protect-tests.sh` PreToolUse hook and the test-running `Stop` hook are not
- the GitHub Action running `openspec validate --strict` on pull requests
- the branch holding the naive, hallucinated implementation for side-by-side
  diffing on stage, which is the second open question in design.md

Keeping them separate is the point. A change that quietly grows past the
capability its proposal declared is the same failure the talk is about, one
level up.
