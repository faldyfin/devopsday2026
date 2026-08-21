## Context

Two hooks, one CI workflow. The interesting design problem is not writing them
— it is being precise about what they actually guarantee, because the talk's
whole argument is that people conflate instruction with enforcement. Shipping
a hook and overstating it would commit the error the talk criticises.

Claude Code hook facts this design relies on, and their limits:

- A `PreToolUse` hook can deny a tool call. The decision is evaluated by the
  client, not the model, so it is real enforcement against the agent.
- `exit 2` blocks. **`exit 1` does not** — it is a non-blocking error and the
  action proceeds.
- A hook that times out fails **open**.
- A mistyped command path disables the hook with a warning rather than an
  error.
- A `Stop` hook can return `continue: false`, but Claude Code overrides it
  after **eight consecutive blocks**.

None of these is a trust boundary against a human: anyone can edit
`.claude/settings.json`. They are enforcement against the *agent*, which is a
narrower and honest claim. The trust boundary lives in CI.

## Goals / Non-Goals

**Goals**

- Deny test edits during the green phase, with a message that redirects to the
  spec.
- Prevent the agent from ending a turn while the suite is red.
- Make both hooks testable, and test them.
- State every limit in the README.

**Non-Goals**

- Not tamper-proof. A developer can delete the hooks.
- No adversarial critic hook in this change. The five-critic panel is a
  third-party component whose figures still need verifying against its source;
  wiring it here would put unverified behaviour into the demo.
- No attempt to make the `Stop` hook loop indefinitely. Eight blocks is the
  documented ceiling and the demo says so.

## Decisions

**Shell plus `jq`, not a Node script.** Hooks run on every matching tool call,
so start-up cost matters, and `node` would add roughly 40ms per invocation for
no benefit. `jq` is the one external tool assumed; CI installs it explicitly so
a missing `jq` fails loudly there rather than silently in a session.

**`protect-tests.sh` reads the coverage matrix rather than a glob.** The rule
is "a test cited in `tests.md` is protected", not "anything matching
`*.test.ts`". Deriving the protected set from the artifact is what makes this a
*spec-coupled* gate rather than a generic file guard — which is the exact
distinction the comparison section of the talk turns on. A new test file that
nobody has written into the matrix is not protected, and that is correct: it is
not yet part of the contract.

**Both hooks emit JSON on `exit 0`, never a bare `exit 2`.** Both are
equivalent to the client, but the JSON form carries
`permissionDecisionReason`, which the user sees. A blocked action with no
stated reason is a bad experience and a worse demo. `exit 2` remains the
fallback if `jq` is missing.

**`require-green.sh` runs the suite, it does not parse a cached result.**
Reading a stale results file would make the gate lie. The suite is fast enough
— well under a second — that running it is affordable on every `Stop`.

**The test command is injectable, and it has to be.** The hook reads
`REQUIRE_GREEN_TEST_CMD`, defaulting to `npm test`. This is not a convenience:
the hook's own tests live inside `npm test`, so a hard-coded command would make
the hook invoke the suite that invokes the hook, forever. Discovered while
writing the tests, which is the argument for writing them first.

**The hooks are tested by invoking them with a crafted payload on stdin.** A
hook is a process contract: JSON in, JSON out, exit code. That is directly
testable with Vitest driving `execFile`, and it means the assertion in the talk
— "audit the gate's first run" — is something this repository actually does
rather than merely recommends.

**Phase awareness is deferred, deliberately.** The stricter rule is that
editing a test is *correct* during RED and forbidden during GREEN. Detecting
the current phase reliably needs state the hook does not have. This change
implements the blunt version and records the refinement here, rather than
claiming phase awareness it does not have.

## Risks / Trade-offs

- **The hook fails open on timeout or a missing `jq`** → CI is the real gate;
  the README states that the hooks are convenience, not a boundary.
- **`Stop` hook makes iteration feel slow if the suite grows** → the suite is
  17 fast unit tests; if it ever exceeds a second, move the gate to CI only.
- **Blocking test edits blocks legitimate RED-phase work** → documented as a
  known limitation with the escape hatch: update the spec and the matrix, which
  is the intended path anyway.
- **A `Stop` hook could strand a session after eight blocks** → the ceiling is
  Claude Code's, not ours, and the README names the number so nobody is
  surprised on stage.

## Migration Plan

Additive. Deleting `.claude/settings.json` reverts to normal behaviour with no
other cleanup. CI is additive on pull requests only.

## Open Questions

- Should `require-green.sh` skip when no `tests.md` exists anywhere, so the
  hook is inert in a fresh clone before any change is planned? Leaning yes.
- Does the eight-block `Stop` ceiling apply to `SubagentStop` and
  `PostToolBatch` as well? It is documented only for `Stop`. Worth verifying
  before claiming a general bound on stage.
