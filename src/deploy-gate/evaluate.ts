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
   * the clock, so freeze-window behaviour is deterministic and testable.
   */
  readonly at: Date
}

export type Decision =
  | { readonly allowed: true }
  | { readonly allowed: false; readonly reason: ReasonCode }

/** The full pipeline. A deploy may only move one step to the right. */
const PROMOTION_ORDER = ['dev', 'staging', 'canary', 'prod'] as const

const REQUIRED_INDEPENDENT_APPROVALS = 2

/**
 * The timezone every freeze-window decision is resolved in.
 *
 * This is the whole point of the module. Reading the host's zone instead -
 * via getDay() or getHours() - produces code that passes review, passes on a
 * laptop set to Jakarta, and allows a Friday-evening production deploy on a
 * UTC server.
 */
const POLICY_TIME_ZONE = 'Asia/Jakarta'

type Weekday = 'Sun' | 'Mon' | 'Tue' | 'Wed' | 'Thu' | 'Fri' | 'Sat'

const FREEZE_OPENS = { weekday: 'Fri', hour: 15 } as const
const FREEZE_CLOSES = { weekday: 'Mon', hour: 9 } as const

const policyClock = new Intl.DateTimeFormat('en-US', {
  timeZone: POLICY_TIME_ZONE,
  weekday: 'short',
  hour: '2-digit',
  hourCycle: 'h23',
})

/** Resolves an instant to wall-clock weekday and hour in the policy timezone. */
function policyWallClock(at: Date): { weekday: Weekday; hour: number } {
  const parts = policyClock.formatToParts(at)
  const weekday = parts.find((part) => part.type === 'weekday')?.value
  const hour = parts.find((part) => part.type === 'hour')?.value

  if (weekday === undefined || hour === undefined) {
    throw new Error(`Could not resolve ${at.toISOString()} in ${POLICY_TIME_ZONE}`)
  }

  return { weekday: weekday as Weekday, hour: Number(hour) }
}

/** Friday 15:00 through Monday 09:00, inclusive of the open, exclusive of the close. */
function isInFreezeWindow(at: Date): boolean {
  const { weekday, hour } = policyWallClock(at)

  if (weekday === 'Sat' || weekday === 'Sun') return true
  if (weekday === FREEZE_OPENS.weekday) return hour >= FREEZE_OPENS.hour
  if (weekday === FREEZE_CLOSES.weekday) return hour < FREEZE_CLOSES.hour

  return false
}

function promotionProblem(
  from: Environment | null,
  to: Environment,
): ReasonCode | null {
  const target = PROMOTION_ORDER.indexOf(to)

  if (from === null) {
    return target === 0 ? null : 'invalid_promotion'
  }

  const current = PROMOTION_ORDER.indexOf(from)
  if (target <= current) return 'invalid_promotion'
  if (target > current + 1) return 'canary_required'

  return null
}

function approvalProblem(
  to: Environment,
  commitAuthor: string,
  approvals: readonly string[],
): ReasonCode | null {
  if (to !== 'prod') return null

  // Counted by distinct approver, so one person approving twice is still one
  // approval, and the commit author never counts toward their own quorum.
  const independent = new Set(
    approvals.filter((approver) => approver !== commitAuthor),
  )

  return independent.size >= REQUIRED_INDEPENDENT_APPROVALS
    ? null
    : 'insufficient_independent_approvals'
}

function freezeProblem(to: Environment, at: Date): ReasonCode | null {
  if (to !== 'prod') return null
  return isInFreezeWindow(at) ? 'freeze_window_active' : null
}

/**
 * Decides whether a requested deployment may proceed.
 *
 * The `??` chain below *is* the documented rule precedence: promotion order,
 * then approval quorum, then freeze window. The first rule to object supplies
 * the reason code, so a request that breaks several rules reports
 * deterministically.
 */
export function evaluate(request: DeployRequest): Decision {
  const { from, to, commitAuthor, approvals, at } = request

  const reason =
    promotionProblem(from, to) ??
    approvalProblem(to, commitAuthor, approvals) ??
    freezeProblem(to, at)

  return reason === null ? { allowed: true } : { allowed: false, reason }
}
