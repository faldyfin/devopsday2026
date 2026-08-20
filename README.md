# Deploy Gate — DevOpsDays Jakarta 2026 demo

> **This is a conference demo repository, not production code.**
> The three policy rules below are deliberate fixtures. They differ from their
> widely-published defaults on purpose, because the talk is about rules a model
> cannot guess. **Do not "correct" them.** If you think one is wrong, read
> `openspec/changes/add-deploy-gate/specs/deploy-gate/spec.md` first — the spec
> is the contract, and changing behaviour starts there.

Companion repository for the talk *Taming the AI: How Spec-Driven Development
Prevents Code Hallucinations*.

## What it does

`evaluate()` decides whether a requested deployment may proceed, and returns a
stable reason code when it may not. It never deploys anything.

## The three rules that matter

| Rule | The common default a model reaches for | What this company actually does |
|---|---|---|
| Promotion order | `dev → staging → prod` | `dev → staging → canary → prod` |
| Production approvals | one approver, author not checked | two approvals, **neither from the commit author** |
| Freeze window | server local time, weekend-ish | Friday 15:00 → Monday 09:00 **`Asia/Jakarta`**, independent of the server clock |

The third is the dangerous one. An implementation using `getDay()` and
`getHours()` reads the *ambient* timezone, so on a UTC server it happily allows
a Friday-evening production deploy. The code reviews cleanly and takes the site
down.

## Running it

```bash
npm install
npm test           # runs the suite under TZ=UTC, the adversarial timezone
npm run test:zones # proves timezone independence across three zones
npm run typecheck
```

The default `npm test` deliberately runs in `TZ=UTC`. A naive freeze-window
implementation passes when your laptop is already in Jakarta and fails here,
which is the whole point.

### Exercising the gate by hand

```bash
npm run gate -- --from staging --to prod --author dinda \
  --approve bagas --approve sari --at 2026-08-25T10:00:00+07:00
# {"allowed":false,"reason":"canary_required"}
```

## The gates, and exactly what they do not cover

This repository has three layers of enforcement. Being precise about their
limits is the point of the talk, so they are written down rather than assumed.

| Layer | Mechanism | What it actually guarantees |
|---|---|---|
| Planning | forked `spec-tdd` schema, `apply.requires: [tests, tasks]` | Implementation cannot *start* until a test plan exists. It does not check that the plan is any good. |
| Session | `PreToolUse` and `Stop` hooks in `.claude/settings.json` | The agent cannot edit a test the coverage matrix cites, and cannot end a turn while the suite is red. |
| CI | `.github/workflows/ci.yml` | The only real trust boundary. |

### Limits of the session hooks

- **`exit 1` does not block.** A hook must `exit 2`, or return a JSON decision.
  A hook exiting 1 is a non-blocking error and the action proceeds. This is the
  easiest way to ship a gate that silently does nothing, so
  `protect-tests.sh` exits 2 on failure and there is a test for it.
- **A timed-out `PreToolUse` hook fails open.** The edit goes through.
- **A mistyped command path disables a hook with a warning**, not an error.
- **`Stop` is overridden after eight consecutive blocks.** The loop is bounded.
  It reduces the chance of a turn ending red; it does not guarantee green.
- **None of it is a trust boundary against a human.** Anyone can delete
  `.claude/settings.json`. That is why the same checks run in CI, where nobody's
  laptop settings apply.

### `protect-tests.sh` is phase-blind

The stricter rule is that editing a test is *correct* during RED — you are
confirming it fails for the right reason — and forbidden during GREEN. This
hook does not distinguish the two, because detecting the phase reliably needs
state it does not have.

The escape hatch is the intended path anyway: update the spec and the coverage
matrix in the same change. A test file that no matrix cites is not protected, so
new tests can be written freely until they become part of the contract.

### Auditing them

A gate you have not watched fail is not a gate. Both hooks are exercised by
`src/hooks/*.test.ts` through their real process contract — JSON in, JSON out,
exit code — and CI re-proves that each one still blocks:

```bash
printf '%s' '{"tool_input":{"file_path":"src/deploy-gate/evaluate.promotion.test.ts"}}' \
  | ./.claude/hooks/protect-tests.sh | jq .
```

## How this repository is organised

Planning artifacts live in `openspec/`, not in a wiki:

```
openspec/
├── config.yaml                      project context and per-artifact rules
├── schemas/spec-tdd/                forked workflow: adds `tests` as a
│                                    required artifact before implementation
└── changes/add-deploy-gate/
    ├── proposal.md                  why, and what capability it declares
    ├── specs/deploy-gate/spec.md    15 scenarios — the behaviour contract
    ├── design.md                    technical decisions and trade-offs
    ├── tests.md                     coverage matrix: every scenario → a test
    └── tasks.md                     implementation checklist
```

The forked schema is the interesting part. Vanilla OpenSpec gates
implementation on `tasks` alone; this repository gates it on `tests` **and**
`tasks`, so `openspec instructions apply` refuses to start until a test plan
exists:

```
$ openspec instructions apply --change demo-gate --json
{ "state": "blocked",
  "instruction": "Cannot apply this change yet. Missing artifacts: tests, tasks." }
```

That refusal comes from a state machine, not from a model choosing to be
careful. Everything else in the talk builds on that distinction.
