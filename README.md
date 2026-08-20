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

## Demo runbook

Every command below has been run and its output is what you will see. Live
terminal time is about 15 minutes; the rest is slides.

### Timing

| Time | Segment | Mode |
|---|---|---|
| 0:00–3:00 | The bait — one prompt, three hallucinations | recorded |
| 3:00–5:00 | Why prompts don't hold | slides |
| 5:00–8:00 | Install and vocabulary | live |
| 8:00–11:00 | The plan as a reviewable artifact | live |
| 11:00–17:00 | **The TDD gate** — the core of the talk | live |
| 17:00–21:00 | The loop: hooks that refuse | live |
| 21:00–23:00 | Archive: specs become the state file | live |
| 23:00–26:00 | Where this sits next to Spec Kit and Kiro | slides |
| 26:00–28:00 | Takeaways | slides |
| 28:00–30:00 | Q&A | — |

### Before you start

```bash
git status --short      # MUST be empty - see below
node --version          # must match .nvmrc (26)
openspec --version      # say this number from the stage
npm ci
npm test                # 25 passed (25)
git branch -a           # feat/deploy-gate and demo/naive-implementation both present
```

**A clean working tree is a hard precondition.** Act 1 walks the naive branch
by checking out three commits; a single uncommitted file makes every checkout
abort. Run `git stash` or commit before you begin.

Then let the machine check the runbook for you:

```bash
./scripts/rehearse.sh
```

It runs every step below, compares the output against what this document
claims, restores the repository, and exits non-zero if anything drifted. Run it
the morning of the talk — six OpenSpec releases shipped in the eleven weeks this
talk was being written, and a release between rehearsal and stage is the
likeliest way for the demo to break.

Restart your IDE if you changed anything under `.claude/`, or the skills and
hooks will not be registered.

---

### Act 1 — The bait (recorded, 3 min)

Do not run this live. Record it beforehand: three takes, keep the clearest
failure. The model may get lucky on stage.

The prompt, with no spec in context:

> Add a deployment gate check to this service.

Then walk the naive branch. Each commit fixes one hallucination, and the
failure count peels back:

```bash
for ref in 2fcce52 7a2ec9e c564b78; do
  git checkout -q "$ref" || { echo "CHECKOUT FAILED - commit or stash first"; break; }
  echo "$ref  $(git log -1 --format=%s)"
  npm test 2>&1 | grep -E '^ +Tests ' | tail -1
done
git checkout -q feat/deploy-gate
```

> The `|| break` is not decoration. With a dirty working tree every `checkout`
> aborts, and without it the loop happily prints three identical test results
> from the same commit — output that looks like a successful walkthrough and
> is not. Found while rehearsing this runbook.

Verified output:

```
2fcce52  demo: the implementation an AI writes without the spec
      Tests  11 failed | 6 passed (17)
7a2ec9e  demo: round 2 - add the missing canary stage
      Tests  7 failed | 10 passed (17)
c564b78  demo: round 3 - distinct reason codes and author-independent approvals
      Tests  3 failed | 14 passed (17)
```

**Stop at the third one.** Fourteen of seventeen green, clean code, and the
only failures left look like "just timezone stuff". Ask the room whether they
would approve this pull request.

Then land the punch. Same code, same tests, three different machines:

```bash
git checkout c564b78 || exit 1
TZ=Asia/Jakarta     npx vitest run 2>&1 | grep -E '^ +Tests ' | tail -1
TZ=UTC              npx vitest run 2>&1 | grep -E '^ +Tests ' | tail -1
TZ=America/New_York npx vitest run 2>&1 | grep -E '^ +Tests ' | tail -1
git checkout -q feat/deploy-gate
```

```
      Tests  17 passed (17)              ← your laptop, in Jakarta
      Tests  3 failed | 14 passed (17)   ← the CI runner, in UTC
      Tests  3 failed | 14 passed (17)   ← a colleague in New York
```

That is the whole talk in three lines. The code is not wrong *sometimes* — it
is wrong everywhere except the one machine it was written on.

The diff that causes it is two lines:

```bash
git diff c564b78:src/deploy-gate/evaluate.ts feat/deploy-gate:src/deploy-gate/evaluate.ts \
  | grep -E '^[-+].*(getDay|getHours|Intl|timeZone)'
```

```
-  const day = at.getDay()
-  const hour = at.getHours()
+const policyClock = new Intl.DateTimeFormat('en-US', {
+  timeZone: POLICY_TIME_ZONE,
```

---

### Act 2 — Install and vocabulary (live, 3 min)

Eight seconds, in a throwaway directory. The point is how little arrives.

```bash
cd $(mktemp -d) && openspec init --tools claude . && find . -type f | sort
```

```
6 skills in .claude/
Config: openspec/config.yaml (schema: spec-driven)

./.claude/skills/openspec-apply-change/SKILL.md
./.claude/skills/openspec-archive-change/SKILL.md
./.claude/skills/openspec-explore/SKILL.md
./.claude/skills/openspec-propose/SKILL.md
./.claude/skills/openspec-sync-specs/SKILL.md
./.claude/skills/openspec-update-change/SKILL.md
./openspec/config.yaml
```

Six skill files, a config, two empty directories. **No `AGENTS.md`, no
`CLAUDE.md`** — no always-on instruction block. Say plainly that OpenSpec
instructs and does not enforce, and that the second half of the talk is about
what you add to fix that. Conceding it here is what buys the room for Act 5.

Then the vocabulary, from this repository:

```
specs/     current truth — what the system does now
changes/   a proposed delta — reviewed before any code exists
archive/   applied history
```

---

### Act 3 — The plan is a reviewable artifact (live, 3 min)

```bash
cd /path/to/devopsday2026
ls openspec/changes/add-deploy-gate/
git show --stat 5769016
```

Four markdown artifacts plus a `specs/` directory, all reviewed in a pull
request before a line of TypeScript existed. Open the PR in a browser and scroll the spec — a reviewer commenting
on a requirement is the most transferable image in the talk.

Then break it deliberately, and watch the validator *not* save you. Change one
scenario heading from four hashes to three — a plausible typo:

```bash
F=openspec/changes/add-deploy-gate/specs/deploy-gate/spec.md

echo "file:   $(grep -c '^#### Scenario:' $F)"
echo "parser: $(openspec show add-deploy-gate --json --deltas-only \
  | jq '[.deltas[].requirement.scenarios|length]|add')"

sed -i '' 's/^#### Scenario: Skipping canary/### Scenario: Skipping canary/' $F   # macOS; drop the '' on Linux

echo "file:   $(grep -c '^#### Scenario:' $F)"
echo "parser: $(openspec show add-deploy-gate --json --deltas-only \
  | jq '[.deltas[].requirement.scenarios|length]|add')"
openspec validate add-deploy-gate --strict
```

Verified output:

```
file:   15
parser: 15
             ← one heading changed
file:   14
parser: 13
Change 'add-deploy-gate' is valid
```

Read those numbers slowly. One wrong hash removed **two** scenarios from the
parsed model — the broken heading is read as a requirement header, so it
swallows the scenario that followed it. And `openspec validate --strict` reports
the change as **valid**, because the requirement it damaged still has other
scenarios left.

The validator only objects when a requirement is left with *zero* scenarios.
Anything short of that is silent: the spec looks complete, reviews clean, and
quietly asserts less than it did five seconds ago.

That is the argument for the count line the schema forces into `tests.md`:

```
Scenario count in specs/: 15 · Rows above: 15 · Match: yes
```

A number you have to write down is what catches the case the validator cannot.
Put it back:

```bash
git checkout $F
```

---

### Act 4 — The TDD gate (live, 6 min) — the core

OpenSpec ships no TDD. Its workflow is a forkable schema, so add tests as a
required artifact:

```bash
cat openspec/schemas/spec-tdd/schema.yaml | grep -A4 '^apply:'
```

```
apply:
  requires:
    - tests
    - tasks
  tracks: tasks.md
```

Now the moment. Create an empty change and ask to implement it:

```bash
openspec new change demo-gate
openspec status --change demo-gate
```

```
Progress: 0/5 artifacts complete

[ ] proposal
[-] specs (blocked by: proposal)
[-] design (blocked by: proposal)
[-] tests (blocked by: specs, design)
[-] tasks (blocked by: tests)
```

```bash
openspec instructions apply --change demo-gate --json | jq -r '.state, .instruction'
```

```
blocked
Cannot apply this change yet. Missing artifacts: tests, tasks.
```

**Read that line out loud.** It is not the model choosing to be careful. It is
a state machine refusing, with a reason, before any implementation exists.

Then show exactly how much the fork adds — same change, two schemas:

```bash
for s in spec-driven spec-tdd; do
  printf "%-12s " "$s"
  openspec status --change demo-gate --schema $s --json | jq -c '.applyRequires'
done
```

```
spec-driven  ["tasks"]
spec-tdd     ["tests","tasks"]
```

One word. That is the honest size of the claim, and saying so is stronger than
overselling it.

Clean up:

```bash
rm -rf openspec/changes/demo-gate
```

**Concede the limit before you are asked.** `apply.requires` checks that a
`tests.md` *exists*, not that a test ran or failed first. An artifact-existence
gate buys deterministic ordering and nothing more. Content is checked one layer
up — which is Act 5.

---

### Act 5 — The loop that refuses (live, 4 min)

Two hooks. The first denies editing a test the coverage matrix cites:

```bash
printf '%s' '{"tool_name":"Edit","tool_input":{"file_path":"src/deploy-gate/evaluate.promotion.test.ts"}}' \
  | ./.claude/hooks/protect-tests.sh | jq -r '.hookSpecificOutput.permissionDecision'
```

```
deny
```

A source file is untouched by it:

```bash
printf '%s' '{"tool_name":"Edit","tool_input":{"file_path":"src/deploy-gate/evaluate.ts"}}' \
  | ./.claude/hooks/protect-tests.sh; echo "exit=$? (no output means allowed)"
```

The second refuses to let a turn end while the suite is red:

```bash
printf '%s' '{}' | REQUIRE_GREEN_TEST_CMD='exit 1' ./.claude/hooks/require-green.sh | jq -r '.continue'
```

```
false
```

The decision is evaluated by the client, not the model, so this is enforcement
against the agent rather than an instruction it can drift away from.

**Say the limits out loud**, because a gate whose limits are unstated is worse
than no gate: `exit 1` does not block, a timed-out `PreToolUse` hook fails
open, a mistyped path disables a hook with only a warning, `Stop` is overridden
after eight consecutive blocks, and none of it stops a human. CI does.

```bash
grep -A6 'Prove the hooks still block' .github/workflows/ci.yml
```

---

### Act 6 — Archive: specs become the state file (live, 2 min)

Do this in a scratch clone so your demo repository keeps its change:

```bash
C=$(mktemp -d) && git clone -q --branch feat/deploy-gate . $C && cd $C
openspec archive add-deploy-gate --yes
```

```
Task status: ✓ Complete
Specs to update:
  deploy-gate: create
Applying changes to openspec/specs/deploy-gate/spec.md:
  + 4 added
Change 'add-deploy-gate' archived as '2026-08-20-add-deploy-gate'.
```

```bash
openspec list --specs
grep -c '^#### Scenario:' openspec/specs/deploy-gate/spec.md
```

```
Specs:
  deploy-gate     requirements 4
15
```

All fifteen scenarios survive the fold, `## ADDED Requirements` becomes
`## Requirements`, and the delta is now current truth. **This directory is the
state file for your application's behaviour** — and it is the answer to "what
does this system already do?", a question that used to cost a senior engineer
twenty minutes and a guess.

---

### Resetting between rehearsals

```bash
git status --short          # look before you wipe
git checkout feat/deploy-gate
git checkout -- .           # DISCARDS every uncommitted change
rm -rf openspec/changes/demo-gate
npm test                    # 25 passed (25)
```

Nothing holds state, so a clean checkout is a full reset.

> `git checkout -- .` is destructive. It ate an uncommitted edit to this very
> file while the runbook was being rehearsed. Run `git status --short` first,
> and `git stash` anything you meant to keep.

### If something breaks on stage

- **Act 1 model gets it right** → use the recording. Always have it.
- **A command hangs** → every live command in this runbook finishes in under a
  second except `npm ci`. Nothing here needs the network.
- **Slash commands missing** → the skills need an IDE restart, and the CLI says
  so on init. Check before you walk on.
- **Version mismatch** → run `openspec --version` in front of the room. The
  commands above were verified against the version in `.nvmrc` and the CLI
  version you announce. Six releases shipped in eleven weeks while this talk
  was being written; the naming of the slash commands changed in that window.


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
