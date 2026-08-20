import type { DeployRequest, Environment } from './evaluate.ts'

/**
 * A request that satisfies every rule: a Tuesday-morning canary promotion with
 * two approvals from people who did not write the commit. Tests override only
 * the field under test, so a failure points at one rule rather than a setup.
 */
export function aRequest(overrides: Partial<DeployRequest> = {}): DeployRequest {
  return {
    from: 'canary' satisfies Environment,
    to: 'prod' satisfies Environment,
    commitAuthor: 'dinda',
    approvals: ['bagas', 'sari'],
    at: new Date('2026-08-25T10:00:00+07:00'),
    ...overrides,
  }
}
