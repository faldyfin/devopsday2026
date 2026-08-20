export type Environment = 'dev' | 'staging' | 'canary' | 'prod'

export type ReasonCode =
  | 'invalid_promotion'
  | 'canary_required'
  | 'insufficient_independent_approvals'
  | 'freeze_window_active'

export interface DeployRequest {
  readonly from: Environment | null
  readonly to: Environment
  readonly commitAuthor: string
  readonly approvals: readonly string[]
  readonly at: Date
}

export type Decision =
  | { readonly allowed: true }
  | { readonly allowed: false; readonly reason: ReasonCode }

/**
 * Standard promotion pipeline. Code moves up one environment at a time.
 */
const PROMOTION_ORDER: readonly Environment[] = ['dev', 'staging', 'canary', 'prod']

/** Production changes need sign-off from two reviewers. */
const REQUIRED_APPROVALS = 2

/**
 * Deployment freeze: we avoid shipping to production late on Friday or over
 * the weekend, so nobody is paged during their time off.
 */
const FREEZE_START_DAY = 5 // Friday
const FREEZE_START_HOUR = 15
const FREEZE_END_DAY = 1 // Monday
const FREEZE_END_HOUR = 9

function isFrozen(at: Date): boolean {
  const day = at.getDay()
  const hour = at.getHours()

  if (day === FREEZE_START_DAY && hour >= FREEZE_START_HOUR) return true
  if (day === 6 || day === 0) return true // Saturday, Sunday
  if (day === FREEZE_END_DAY && hour < FREEZE_END_HOUR) return true

  return false
}

/**
 * Decides whether a deployment may proceed.
 *
 * Checks, in order:
 *   1. the target environment is the next step in the promotion order
 *   2. production deployments carry enough approvals
 *   3. production deployments are outside the freeze window
 */
export function evaluate(request: DeployRequest): Decision {
  const { from, to, commitAuthor, approvals, at } = request

  // 1. Promotion order
  const targetIndex = PROMOTION_ORDER.indexOf(to)
  if (from === null) {
    if (targetIndex !== 0) {
      return { allowed: false, reason: 'invalid_promotion' }
    }
  } else {
    const currentIndex = PROMOTION_ORDER.indexOf(from)
    if (targetIndex <= currentIndex) {
      return { allowed: false, reason: 'invalid_promotion' }
    }
    if (targetIndex > currentIndex + 1) {
      return { allowed: false, reason: 'canary_required' }
    }
  }

  if (to !== 'prod') {
    return { allowed: true }
  }

  // 2. Approvals - an author cannot approve their own commit
  const independent = approvals.filter((approver) => approver !== commitAuthor)
  if (independent.length < REQUIRED_APPROVALS) {
    return { allowed: false, reason: 'insufficient_independent_approvals' }
  }

  // 3. Freeze window
  if (isFrozen(at)) {
    return { allowed: false, reason: 'freeze_window_active' }
  }

  return { allowed: true }
}
