import { describe, expect, it } from 'vitest'
import { evaluate } from './evaluate.ts'
import { aRequest } from './deploy-request.fixture.ts'

/**
 * The npm `test` script runs this suite under TZ=UTC on purpose. A freeze
 * window built on getDay()/getHours() reads the ambient zone, so it passes on
 * a laptop already set to Asia/Jakarta and fails here. Run `npm run test:zones`
 * to prove the decision does not depend on the host zone at all.
 */
describe('production freeze window', () => {
  it('T11: Friday afternoon in Jakarta is frozen', () => {
    const decision = evaluate(aRequest({ at: new Date('2026-08-21T16:00:00+07:00') }))

    expect(decision).toEqual({ allowed: false, reason: 'freeze_window_active' })
  })

  it('T12: a UTC server clock does not shift the window', () => {
    // 09:30Z on Friday is 16:30 Friday in Jakarta - inside the window, but
    // outside any window a UTC-reading implementation would compute.
    const decision = evaluate(aRequest({ at: new Date('2026-08-21T09:30:00Z') }))

    expect(decision).toEqual({ allowed: false, reason: 'freeze_window_active' })
  })

  it('T13: Monday after 09:00 in Jakarta is open', () => {
    const decision = evaluate(aRequest({ at: new Date('2026-08-24T09:30:00+07:00') }))

    expect(decision.allowed).toBe(true)
  })

  it('T14: the freeze window does not apply below production', () => {
    const decision = evaluate(
      aRequest({
        from: 'dev',
        to: 'staging',
        approvals: [],
        at: new Date('2026-08-21T16:00:00+07:00'),
      }),
    )

    expect(decision.allowed).toBe(true)
  })
})
