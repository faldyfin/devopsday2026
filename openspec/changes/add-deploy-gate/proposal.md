## Why

The talk needs a codebase where an AI coding assistant will confidently write
working-looking code that is wrong, and where the wrongness is obvious to the
audience the moment it is named. A deployment gate does that better than a CRUD
feature: the rules are company-specific, so they exist nowhere in any model's
training data, and the consequence of getting one wrong is an outage rather
than a bug report.

Three rules carry the demo. Each has a widely-published default that a model
will reach for, and each of this company's actual rules differs from that
default in a way that still reviews cleanly.

## What Changes

- New `deploy-gate` capability: a library that decides whether a requested
  deployment may proceed, and returns a machine-readable reason when it may not.
- Promotion order is four stages, not three. A deploy may only move to the next
  environment in `dev → staging → canary → prod`.
- Production requires two approvals that are independent of the commit author.
  An author approving their own commit does not count toward the quorum.
- Production deploys are refused during a freeze window defined in
  `Asia/Jakarta`, evaluated independently of the server clock.
- A thin CLI entry point so the gate can be exercised on stage without a
  test harness.

## Capabilities

### New Capabilities
- `deploy-gate`: decides whether a requested deployment may proceed, covering
  environment promotion order, production approval quorum, and the production
  freeze window.

### Modified Capabilities

None. This is the first capability in the repository.

## Impact

- New code: `src/deploy-gate/` (decision logic) and `src/cli.ts` (entry point).
- New dependency: Vitest as a dev dependency. No runtime dependencies — the
  freeze-window rule is implemented with the platform `Intl` API rather than a
  date library, because the timezone handling is the thing under test and a
  library would hide it.
- No existing systems affected. The repository has no prior code.
- Demo-facing: the three rules above are the deliberate hallucination targets.
  Changing them changes what the talk demonstrates.
