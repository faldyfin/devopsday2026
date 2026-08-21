import { describe, expect, it } from 'vitest'
import { evaluate } from './evaluate.ts'
import { aRequest } from './deploy-request.fixture.ts'

describe('deployment decision shape', () => {
  it('T1: an allowed decision carries no reason', () => {
    const decision = evaluate(aRequest({ from: 'dev', to: 'staging', approvals: [] }))

    expect(decision).toEqual({ allowed: true })
  })

  it('T2: a rejected decision carries a stable reason code', () => {
    const decision = evaluate(aRequest({ from: 'staging', to: 'prod' }))

    expect(decision.allowed).toBe(false)
    expect(decision).toEqual({ allowed: false, reason: 'canary_required' })
  })

  it('T15: the first rule in precedence order supplies the reason', () => {
    // Breaks all three rules at once: skips canary, has only one independent
    // approval, and lands inside the Friday freeze window.
    const decision = evaluate(
      aRequest({
        from: 'staging',
        to: 'prod',
        commitAuthor: 'dinda',
        approvals: ['dinda'],
        at: new Date('2026-08-21T16:00:00+07:00'),
      }),
    )

    expect(decision).toEqual({ allowed: false, reason: 'canary_required' })
  })
})
