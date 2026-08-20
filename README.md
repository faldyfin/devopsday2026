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
