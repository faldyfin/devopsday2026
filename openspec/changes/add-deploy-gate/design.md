## Context

This code has an unusual primary constraint: it has to be *demonstrated*, live,
in roughly fifteen minutes, projected onto a screen at the back of a room. That
pushes every decision toward fewer files, no indirection, and tests that run in
under a second.

It also has to keep three specific hallucination targets intact. The rules in
the spec differ from their widely-published defaults on purpose. A refactor that
"tidies" the promotion order into three stages, or reaches for a date library
that hides timezone handling, destroys what the repository is for.

There is no prior code and no existing system to integrate with.

## Goals / Non-Goals

**Goals**

- One pure decision function that the whole test suite can exercise without I/O.
- Timezone handling that is visible in the source, because it is the thing the
  talk is about.
- A test suite that runs fast enough to sit inside a `Stop` hook without making
  the demo feel slow.

**Non-Goals**

- Not a deployment system. It decides; it never deploys.
- No persistence, no HTTP server, no auth. The artifact's current environment
  and the approval list arrive as arguments.
- No production hardening. This is a demo repository and the README should say
  so plainly.

## Decisions

**A pure function, not a service.** The gate is
`evaluate(request: DeployRequest): Decision`, with no I/O and no ambient state.
Every scenario in the spec becomes a call and an assertion on the return value.
Alternative considered: a class with injected collaborators. Rejected — it adds
a constructor and a mock to every test for no benefit at this size, and mocks on
screen are hard to read from row twenty.

**Time is a parameter, never read inside the function.** The request carries
`at: Date`. The gate never calls `new Date()`. This makes the freeze-window
scenarios deterministic, and it is also precisely the mistake the demo is built
around: reading the ambient clock is what makes the naive implementation look
correct and behave wrongly. Keeping the seam visible is the point.

**`Intl.DateTimeFormat` rather than a date library.** The freeze window resolves
`Asia/Jakarta` wall-clock time via `Intl.DateTimeFormat` with an explicit
`timeZone`. Alternatives considered: Luxon or `date-fns-tz`. Both rejected —
they would work, and they would move the timezone conversion behind an import,
which is the one line the audience most needs to see. A zero-dependency runtime
also means `npm install` on stage cannot fail.

**Rule precedence is fixed and documented.** A request can break more than one
rule, so the reason code has to be deterministic. Order: promotion order first,
then approval quorum, then freeze window. Rationale — promotion order is a
structural error about the request itself, whereas the other two are policy
about an otherwise well-formed request. Reporting `canary_required` for a
staging-to-prod jump is more useful than reporting a freeze window on a
deployment that was never going to be valid.

**Reason codes are a string union, not an enum or free text.** A TypeScript
union gives exhaustiveness checking at call sites and reads identically to the
spec text, so the spec and the type can be compared by eye on a slide.

**Vitest, tests beside the source.** Fast start-up matters more than ecosystem
breadth here, and colocated `*.test.ts` files mean the coverage matrix in
`tests.md` points at paths the audience can find.

## Risks / Trade-offs

- **A future contributor "fixes" the deliberate rules** → the README and the
  spec both state that the three rules are demo fixtures, and the spec is the
  contract a change would have to modify first.
- **`Intl` timezone data varies across Node builds** → pin Node 26 in
  `.nvmrc` and CI, and assert on the resulting decision rather than on a
  formatted string.
- **A pure function makes the gate look too easy, undercutting the talk** →
  the point is not that the logic is hard; it is that the *rules are
  unguessable*. The demo should say that out loud rather than manufacture
  complexity.
- **Fifteen scenarios is more than fits comfortably on one slide** → present
  the coverage matrix as a whole for effect, then zoom to the three trap rows.

## Migration Plan

Not applicable. New repository, no existing callers, nothing to roll back to.
If the demo needs to be reset between rehearsals, `git checkout` the working
tree; the gate holds no state.

## Open Questions

Both questions from the first draft are now resolved:

- **Does the CLI need an `--at` flag?** Yes, and it is implemented. `now` enters
  the system only at the CLI boundary; the gate never reads the clock. The
  freeze window can therefore be demonstrated without touching the system
  clock.
- **Should the naive implementation live on a branch?** Yes. It sits on
  `demo/naive-implementation` as three commits, each fixing one hallucination
  so the failure count peels back 11 → 7 → 3. That progression turned out to
  be more useful than a single naive commit, because the first fix *masks*
  nothing: it reveals two further bugs that were hidden behind it.

One question remains, raised during implementation:

- Counting approvals by distinct approver (so one person approving twice is one
  approval) is not covered by any scenario. It is safer behaviour than a plain
  filter, but it is currently behaviour without a requirement. Either add a
  scenario or drop the de-duplication.
