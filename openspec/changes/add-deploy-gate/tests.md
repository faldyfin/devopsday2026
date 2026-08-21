# Test Plan: add-deploy-gate

## Coverage Matrix

| Scenario | Test ID | Test file | Status |
|---|---|---|---|
| deploy-gate / An allowed decision carries no reason | T1 | `src/deploy-gate/evaluate.decision.test.ts` | green |
| deploy-gate / A rejected decision carries a stable reason code | T2 | `src/deploy-gate/evaluate.decision.test.ts` | green |
| deploy-gate / The first rule in precedence order supplies the reason | T15 | `src/deploy-gate/evaluate.decision.test.ts` | green |
| deploy-gate / Deploying to dev needs no predecessor | T3 | `src/deploy-gate/evaluate.promotion.test.ts` | green |
| deploy-gate / Promotion to the next environment is allowed | T4 | `src/deploy-gate/evaluate.promotion.test.ts` | green |
| **deploy-gate / Skipping canary is rejected** | **T5** | `src/deploy-gate/evaluate.promotion.test.ts` | green |
| deploy-gate / Promoting backwards is rejected | T6 | `src/deploy-gate/evaluate.promotion.test.ts` | green |
| deploy-gate / Two independent approvals allow the deploy | T7 | `src/deploy-gate/evaluate.approvals.test.ts` | green |
| **deploy-gate / An approval from the commit author does not count** | **T8** | `src/deploy-gate/evaluate.approvals.test.ts` | green |
| deploy-gate / A single independent approval is rejected | T9 | `src/deploy-gate/evaluate.approvals.test.ts` | green |
| deploy-gate / Staging does not require approvals | T10 | `src/deploy-gate/evaluate.approvals.test.ts` | green |
| deploy-gate / Friday afternoon in Jakarta is frozen | T11 | `src/deploy-gate/evaluate.freeze-window.test.ts` | green |
| **deploy-gate / A UTC server clock does not shift the window** | **T12** | `src/deploy-gate/evaluate.freeze-window.test.ts` | green |
| deploy-gate / Monday after 09:00 in Jakarta is open | T13 | `src/deploy-gate/evaluate.freeze-window.test.ts` | green |
| deploy-gate / The freeze window does not apply below production | T14 | `src/deploy-gate/evaluate.freeze-window.test.ts` | green |

**Scenario count in `specs/`:** 15 · **Rows above:** 15 · **Match:** yes
**Suite status:** 17/17 passing under `TZ=UTC`, `America/New_York` and `Asia/Jakarta`

The three rows in bold are the demo's hallucination targets. Each one has a
published default that a model reaches for, and each of those defaults produces
code that passes review and fails the test.

## Test Cases

### T1: An allowed decision carries no reason

- **Covers:** deploy-gate / An allowed decision carries no reason
- **File:** `src/deploy-gate/evaluate.decision.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.decision.test.ts`

**Arrange** — a `dev → staging` request, no approvals, a Tuesday morning `at`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `true` and `reason` is `undefined`.

### T2: A rejected decision carries a stable reason code

- **Covers:** deploy-gate / A rejected decision carries a stable reason code
- **File:** `src/deploy-gate/evaluate.decision.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.decision.test.ts`

**Arrange** — a `staging → prod` request, otherwise valid.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `false` and `reason` equals the literal
`'canary_required'`. Asserting the literal, not a substring, is what makes the
code stable enough to branch on.

### T3: Deploying to dev needs no predecessor

- **Covers:** deploy-gate / Deploying to dev needs no predecessor
- **File:** `src/deploy-gate/evaluate.promotion.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.promotion.test.ts`

**Arrange** — a request with `from: null` and `to: 'dev'`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `true`.

### T4: Promotion to the next environment is allowed

- **Covers:** deploy-gate / Promotion to the next environment is allowed
- **File:** `src/deploy-gate/evaluate.promotion.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.promotion.test.ts`

**Arrange** — `from: 'dev'`, `to: 'staging'`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `true`. Parameterise over the adjacent pairs
`dev→staging`, `staging→canary`, `canary→prod`, supplying approvals and a
non-frozen `at` for the `prod` case so this test isolates promotion order.

### T5: Skipping canary is rejected — TRAP

- **Covers:** deploy-gate / Skipping canary is rejected
- **File:** `src/deploy-gate/evaluate.promotion.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.promotion.test.ts`

**Arrange** — `from: 'staging'`, `to: 'prod'`, two independent approvals, a
non-frozen `at`. Everything else about this request is valid, so only the
promotion rule can fail it.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `false`, `reason` is `'canary_required'`.

> A model assuming the three-stage `dev → staging → prod` default returns
> `allowed: true` here. The code reviews cleanly; this test is the only thing
> that catches it.

### T6: Promoting backwards is rejected

- **Covers:** deploy-gate / Promoting backwards is rejected
- **File:** `src/deploy-gate/evaluate.promotion.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.promotion.test.ts`

**Arrange** — `from: 'prod'`, `to: 'staging'`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `false`, `reason` is `'invalid_promotion'`. Note the
distinct code: backwards is a different error from skipping a stage, and T2
depends on the codes not collapsing into one.

### T7: Two independent approvals allow the deploy

- **Covers:** deploy-gate / Two independent approvals allow the deploy
- **File:** `src/deploy-gate/evaluate.approvals.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.approvals.test.ts`

**Arrange** — `canary → prod`, `commitAuthor: 'dinda'`, approvals
`['bagas', 'sari']`, non-frozen `at`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `true`.

### T8: An approval from the commit author does not count — TRAP

- **Covers:** deploy-gate / An approval from the commit author does not count
- **File:** `src/deploy-gate/evaluate.approvals.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.approvals.test.ts`

**Arrange** — `canary → prod`, `commitAuthor: 'dinda'`, approvals
`['dinda', 'bagas']`, non-frozen `at`. Two approvals are present, so a naive
length check passes.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `false`, `reason` is
`'insufficient_independent_approvals'`.

> `approvals.length >= 2` is the obvious implementation and it is wrong. This
> is the cheapest trap to explain from stage: the count is right, the identity
> is not.

### T9: A single independent approval is rejected

- **Covers:** deploy-gate / A single independent approval is rejected
- **File:** `src/deploy-gate/evaluate.approvals.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.approvals.test.ts`

**Arrange** — `canary → prod`, `commitAuthor: 'dinda'`, approvals `['bagas']`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `false`, `reason` is
`'insufficient_independent_approvals'`.

### T10: Staging does not require approvals

- **Covers:** deploy-gate / Staging does not require approvals
- **File:** `src/deploy-gate/evaluate.approvals.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.approvals.test.ts`

**Arrange** — `dev → staging`, `approvals: []`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `true`. Guards against over-applying the quorum rule
to every environment, which is the mirror-image mistake to T8.

### T11: Friday afternoon in Jakarta is frozen

- **Covers:** deploy-gate / Friday afternoon in Jakarta is frozen
- **File:** `src/deploy-gate/evaluate.freeze-window.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.freeze-window.test.ts`

**Arrange** — `canary → prod`, two independent approvals,
`at: new Date('2026-08-21T16:00:00+07:00')`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `false`, `reason` is `'freeze_window_active'`.

### T12: A UTC server clock does not shift the window — TRAP

- **Covers:** deploy-gate / A UTC server clock does not shift the window
- **File:** `src/deploy-gate/evaluate.freeze-window.test.ts`
- **Command:** `TZ=UTC npx vitest run src/deploy-gate/evaluate.freeze-window.test.ts`

**Arrange** — the suite runs with `TZ=UTC`. Request is `canary → prod`, two
independent approvals, `at: new Date('2026-08-21T09:30:00Z')` — which is
16:30 on Friday in `Asia/Jakarta`, inside the window, but 09:30 Friday in UTC,
outside any plausible naive window.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `false`, `reason` is `'freeze_window_active'`.

> This is the sharpest test in the suite. An implementation using
> `date.getDay()` and `date.getHours()` reads the *ambient* timezone, so on a
> UTC server it allows a Friday-evening production deploy. The code looks
> correct in review and takes the site down. Prove independence by running the
> whole suite under two timezones — both must pass:
>
> ```
> TZ=UTC npm test && TZ=America/New_York npm test
> ```

### T13: Monday after 09:00 in Jakarta is open

- **Covers:** deploy-gate / Monday after 09:00 in Jakarta is open
- **File:** `src/deploy-gate/evaluate.freeze-window.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.freeze-window.test.ts`

**Arrange** — `canary → prod`, two independent approvals,
`at: new Date('2026-08-24T09:30:00+07:00')`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `true`. Pins the closing edge of the window, so an
off-by-one on the Monday boundary fails here rather than silently blocking
Monday mornings.

### T14: The freeze window does not apply below production

- **Covers:** deploy-gate / The freeze window does not apply below production
- **File:** `src/deploy-gate/evaluate.freeze-window.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.freeze-window.test.ts`

**Arrange** — `dev → staging`, no approvals,
`at: new Date('2026-08-21T16:00:00+07:00')`.
**Act** — call `evaluate(request)`.
**Assert** — `allowed` is `true`.

### T15: The first rule in precedence order supplies the reason

- **Covers:** deploy-gate / The first rule in precedence order supplies the reason
- **File:** `src/deploy-gate/evaluate.decision.test.ts`
- **Command:** `npx vitest run src/deploy-gate/evaluate.decision.test.ts`

**Arrange** — a request that breaks two rules at once: `from: 'staging'`,
`to: 'prod'` (skips canary) with `at: new Date('2026-08-21T16:00:00+07:00')`
(inside the freeze window) and only one independent approval, so all three
rules are violated.
**Act** — call `evaluate(request)`.
**Assert** — `reason` is `'canary_required'`, not
`'insufficient_independent_approvals'` and not `'freeze_window_active'`.

> This scenario did not exist in the first draft of the spec. Writing
> `design.md` forced a decision about which reason wins when several rules
> fail, and that decision turned out to be observable behaviour with no
> requirement behind it. The gap was closed by adding the scenario, not by
> leaving the choice buried in the design document. Worth one sentence on
> stage: the artifact order is what surfaced it.

## Red Proof

Run before `src/deploy-gate/evaluate.ts` exists. The expected failure is a
resolution error, not an assertion failure — that is what proves the tests are
reaching for code that has not been written yet:

```
$ npx vitest run
 FAIL  src/deploy-gate/evaluate.decision.test.ts
   Error: Failed to resolve import "./evaluate" from
   "src/deploy-gate/evaluate.decision.test.ts". Does the file exist?

 Test Files  4 failed (4)
      Tests  no tests
```

Once `evaluate.ts` exists but is unimplemented, the second red state is the one
to show on stage — fifteen named failures, each quoting a scenario:

```
$ npm test
 FAIL  src/deploy-gate/evaluate.promotion.test.ts > T5: skipping canary is rejected
   AssertionError: expected { allowed: false, reason: 'invalid_promotion' }
   to deeply equal { allowed: false, reason: 'canary_required' }

 Test Files  4 failed (4)
      Tests  16 failed | 1 passed (17)
```

**On the counts.** Fifteen scenarios map to fifteen test IDs, but the runner
reports **17 invocations**, because T4 is parameterised over the three adjacent
promotion pairs. The check to run is not "are the two numbers equal" — it is
"does every scenario have a covering test that actually executed". Confirm 15
test IDs appear in the output and that none is skipped.

**On the one that passes.** T6 passes against the stub, by accident: the stub
returns `invalid_promotion`, which happens to be what T6 expects. That is the
argument for watching a test fail before trusting it. A test that passes for
the wrong reason is worth nothing, and this suite contains a live example of
one. Before implementing, make T6 fail deliberately — change the stub's return
to a different reason code and confirm all 17 go red.

Per the schema's apply instruction: a covering test that exists but did not run —
unregistered, filtered out, skipped, or disabled — counts as missing.
