import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import { mkdtemp } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const run = promisify(execFile)
const HOOK = resolve('.claude/hooks/require-green.sh')

interface HookResult {
  readonly code: number
  readonly stdout: string
}

async function callHook(options: {
  readonly testCommand: string
  readonly cwd?: string
}): Promise<HookResult> {
  const root = options.cwd ?? process.cwd()
  const child = run(HOOK, [], {
    cwd: root,
    env: {
      ...process.env,
      CLAUDE_PROJECT_DIR: root,
      REQUIRE_GREEN_TEST_CMD: options.testCommand,
    },
  })
  child.child.stdin?.end(JSON.stringify({ hook_event_name: 'Stop' }))

  try {
    const { stdout } = await child
    return { code: 0, stdout }
  } catch (error) {
    const failure = error as { code?: number; stdout?: string }
    return { code: failure.code ?? 1, stdout: failure.stdout ?? '' }
  }
}

function continueOf(stdout: string): boolean | undefined {
  if (stdout.trim() === '') return undefined
  return (JSON.parse(stdout) as { continue?: boolean }).continue
}

describe('require-green Stop hook', () => {
  it('H6: blocks the turn ending while the suite is red', async () => {
    const result = await callHook({ testCommand: 'exit 1' })

    expect(continueOf(result.stdout)).toBe(false)
    const parsed = JSON.parse(result.stdout) as { stopReason?: string }
    expect(parsed.stopReason ?? '').not.toBe('')
  })

  it('H7: lets the turn end when the suite is green', async () => {
    const result = await callHook({ testCommand: 'exit 0' })

    expect(result.code).toBe(0)
    expect(continueOf(result.stdout)).not.toBe(false)
  })

  it('H8: is inert when the repository has no tests.md', async () => {
    const emptyRepo = await mkdtemp(join(tmpdir(), 'fresh-clone-'))
    const result = await callHook({ testCommand: 'exit 1', cwd: emptyRepo })

    expect(result.code).toBe(0)
    expect(continueOf(result.stdout)).not.toBe(false)
  })
})
