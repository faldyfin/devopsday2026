import { describe, expect, it } from 'vitest'
import { evaluate } from './evaluate.ts'
import { aRequest } from './deploy-request.fixture.ts'

describe('production approval quorum', () => {
  it('T7: two independent approvals allow the deploy', () => {
    const decision = evaluate(
      aRequest({ commitAuthor: 'dinda', approvals: ['bagas', 'sari'] }),
    )

    expect(decision.allowed).toBe(true)
  })

  it('T8: an approval from the commit author does not count', () => {
    // Two approvals are present, so a naive length check passes.
    const decision = evaluate(
      aRequest({ commitAuthor: 'dinda', approvals: ['dinda', 'bagas'] }),
    )

    expect(decision).toEqual({
      allowed: false,
      reason: 'insufficient_independent_approvals',
    })
  })

  it('T9: a single independent approval is rejected', () => {
    const decision = evaluate(
      aRequest({ commitAuthor: 'dinda', approvals: ['bagas'] }),
    )

    expect(decision).toEqual({
      allowed: false,
      reason: 'insufficient_independent_approvals',
    })
  })

  it('T10: staging does not require approvals', () => {
    const decision = evaluate(
      aRequest({ from: 'dev', to: 'staging', approvals: [] }),
    )

    expect(decision.allowed).toBe(true)
  })
})
