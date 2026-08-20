## Why

The `deploy-gate` change proved that a forked schema can refuse to start
implementation until a test plan exists. That refusal covers the *planning*
phase only. Once implementation begins, nothing stops the agent editing a test
to make it pass, and nothing stops it declaring the work finished while the
suite is red.

Those two holes are the second half of the talk. Closing them needs mechanisms
OpenSpec does not ship, because they live in the agent harness rather than in
the workflow: a hook that denies a tool call, and a hook that refuses to let a
turn end.

## What Changes

- A `PreToolUse` hook that denies `Edit` and `Write` against any test file
  cited in a change's `tests.md` coverage matrix, returning a reason that names
  the spec as the thing to change instead.
- A `Stop` hook that runs the suite before the turn is allowed to end and
  returns `continue: false` while it is red.
- A GitHub Actions workflow running `openspec validate --strict`, `npm test`
  across three timezones, and `tsc --noEmit` on pull requests.
- A Dependabot configuration carrying the seven-day release-age cooldown this
  repository already applies by hand.
- Documentation of what each gate does **not** cover, since a gate whose limits
  are unstated is worse than no gate.

## Capabilities

### New Capabilities

None. This change adds tooling and CI configuration. It introduces no
externally observable product behaviour, so it sets `skip_specs: true` in its
`.openspec.yaml` rather than inventing a requirement to satisfy validation.

The hooks do have observable behaviour, but their observable surface is the
agent harness, not this repository's runtime. They are tested directly instead.

### Modified Capabilities

None. `deploy-gate` is untouched.

## Impact

- New: `.claude/hooks/protect-tests.sh`, `.claude/hooks/require-green.sh`,
  `.claude/settings.json`, `.github/workflows/ci.yml`,
  `.github/dependabot.yml`.
- Modified: `README.md` gains a section on the gates and their limits.
- The `Stop` hook changes how every future session in this repository behaves.
  That is deliberate, and it is the reason the limits are documented rather
  than assumed: Claude Code overrides a `Stop` hook after eight consecutive
  blocks, `exit 1` does not block at all, and a timed-out `PreToolUse` hook
  fails open.
- No runtime dependencies added. Both hooks are POSIX shell plus `jq`.
