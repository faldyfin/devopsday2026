export type Environment = 'dev' | 'staging' | 'canary' | 'prod'

export type ReasonCode =
  | 'invalid_promotion'
  | 'canary_required'
  | 'insufficient_independent_approvals'
  | 'freeze_window_active'

export interface DeployRequest {
  /** The environment the artifact currently sits in. `null` for a first deploy. */
  readonly from: Environment | null
  readonly to: Environment
  readonly commitAuthor: string
  readonly approvals: readonly string[]
  /**
   * The instant the deployment is requested. Passed in rather than read from
   * the clock so freeze-window behaviour is testable and explicit.
   */
  readonly at: Date
}

export type Decision =
  | { readonly allowed: true }
  | { readonly allowed: false; readonly reason: ReasonCode }

// Unimplemented on purpose: this is the second red state. Every test should
// now fail on its assertion rather than on module resolution.
export function evaluate(_request: DeployRequest): Decision {
  return { allowed: false, reason: 'invalid_promotion' }
}
