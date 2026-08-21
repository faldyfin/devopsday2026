import { describe, expect, it } from 'vitest'
import { evaluate } from './evaluate.ts'
import { aRequest } from './deploy-request.fixture.ts'

describe('environment promotion order', () => {
  it('T3: deploying to dev needs no predecessor', () => {
    const decision = evaluate(aRequest({ from: null, to: 'dev', approvals: [] }))

    expect(decision.allowed).toBe(true)
  })

  it.each([
    { from: 'dev', to: 'staging' },
    { from: 'staging', to: 'canary' },
    { from: 'canary', to: 'prod' },
  ] as const)('T4: promotion $from -> $to is allowed', ({ from, to }) => {
    const decision = evaluate(aRequest({ from, to }))

    expect(decision.allowed).toBe(true)
  })

  it('T5: skipping canary is rejected', () => {
    const decision = evaluate(aRequest({ from: 'staging', to: 'prod' }))

    expect(decision).toEqual({ allowed: false, reason: 'canary_required' })
  })

  it('T6: promoting backwards is rejected', () => {
    const decision = evaluate(aRequest({ from: 'prod', to: 'staging' }))

    expect(decision).toEqual({ allowed: false, reason: 'invalid_promotion' })
  })
})
