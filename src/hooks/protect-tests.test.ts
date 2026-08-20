import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import { mkdtemp, symlink } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'

const run = promisify(execFile)
const HOOK = '.claude/hooks/protect-tests.sh'

interface HookResult {
  readonly code: number
  readonly stdout: string
}

async function callHook(
  filePath: string,
  options: { readonly env?: NodeJS.ProcessEnv } = {},
): Promise<HookResult> {
  const payload = JSON.stringify({
    hook_event_name: 'PreToolUse',
    tool_name: 'Edit',
    tool_input: { file_path: filePath },
  })

  const child = run(HOOK, [], {
    env: { ...process.env, CLAUDE_PROJECT_DIR: process.cwd(), ...options.env },
  })
  child.child.stdin?.end(payload)

  try {
    const { stdout } = await child
    return { code: 0, stdout }
  } catch (error) {
    const failure = error as { code?: number; stdout?: string }
    return { code: failure.code ?? 1, stdout: failure.stdout ?? '' }
  }
}

function decisionOf(stdout: string): string | undefined {
  if (stdout.trim() === '') return undefined
  const parsed = JSON.parse(stdout) as {
    hookSpecificOutput?: { permissionDecision?: string; permissionDecisionReason?: string }
  }
  return parsed.hookSpecificOutput?.permissionDecision
}

describe('protect-tests PreToolUse hook', () => {
  it('H1: denies an edit to a test file cited in a coverage matrix', async () => {
    const result = await callHook('src/deploy-gate/evaluate.promotion.test.ts')

    expect(result.code).toBe(0)
    expect(decisionOf(result.stdout)).toBe('deny')
  })

  it('H2: allows an edit to a source file', async () => {
    const result = await callHook('src/deploy-gate/evaluate.ts')

    expect(result.code).toBe(0)
    expect(decisionOf(result.stdout)).not.toBe('deny')
  })

  it('H3: allows an edit to a test file no matrix cites', async () => {
    const result = await callHook('src/scratch/experiment.test.ts')

    expect(result.code).toBe(0)
    expect(decisionOf(result.stdout)).not.toBe('deny')
  })

  it('H4: the denial reason names the spec as the thing to change', async () => {
    const result = await callHook('src/deploy-gate/evaluate.promotion.test.ts')
    const parsed = JSON.parse(result.stdout) as {
      hookSpecificOutput: { permissionDecisionReason: string }
    }

    expect(parsed.hookSpecificOutput.permissionDecisionReason.toLowerCase()).toContain('spec')
  })

  it('H5: falls back to a blocking exit code when jq is absent', async () => {
    // A PATH holding bash but not jq. Emptying PATH entirely would only prove
    // that `env bash` cannot start, which is a different failure.
    const shellOnly = await mkdtemp(join(tmpdir(), 'no-jq-'))
    await symlink(process.env.SHELL_PATH ?? '/bin/bash', join(shellOnly, 'bash'))

    const result = await callHook('src/deploy-gate/evaluate.promotion.test.ts', {
      env: { PATH: shellOnly },
    })

    // exit 2 blocks in Claude Code. exit 1 does not - the action would proceed.
    expect(result.code).toBe(2)
  })
})
