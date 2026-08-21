import { parseArgs } from 'node:util'
import { evaluate, type DeployRequest, type Environment } from './deploy-gate/evaluate.ts'

const ENVIRONMENTS: readonly Environment[] = ['dev', 'staging', 'canary', 'prod']

const USAGE = `Usage: npm run gate -- --to <env> [options]

  --to <env>        target environment: ${ENVIRONMENTS.join(' | ')}
  --from <env>      current environment; omit for a first deploy
  --author <name>   author of the commit being deployed
  --approve <name>  an approver; repeat the flag for several
  --at <iso>        request instant, e.g. 2026-08-21T16:00:00+07:00
                    defaults to now

Prints the decision as JSON. Exits 0 when allowed, 1 when not, 2 on bad input.`

function fail(message: string): never {
  process.stderr.write(`${message}\n\n${USAGE}\n`)
  process.exit(2)
}

function asEnvironment(value: string, flag: string): Environment {
  const match = ENVIRONMENTS.find((candidate) => candidate === value)
  if (match === undefined) {
    fail(`${flag} must be one of ${ENVIRONMENTS.join(', ')} - got "${value}"`)
  }
  return match
}

const { values } = parseArgs({
  options: {
    from: { type: 'string' },
    to: { type: 'string' },
    author: { type: 'string', default: '' },
    approve: { type: 'string', multiple: true, default: [] },
    at: { type: 'string' },
  },
  strict: true,
})

if (values.to === undefined) fail('--to is required')

// `now` enters the system here, at the boundary. The gate itself never reads
// the clock, which is what makes the freeze window testable.
const at = values.at === undefined ? new Date() : new Date(values.at)
if (Number.isNaN(at.getTime())) fail(`--at is not a valid date: "${values.at}"`)

const request: DeployRequest = {
  from: values.from === undefined ? null : asEnvironment(values.from, '--from'),
  to: asEnvironment(values.to, '--to'),
  commitAuthor: values.author,
  approvals: values.approve,
  at,
}

const decision = evaluate(request)
process.stdout.write(`${JSON.stringify(decision)}\n`)
process.exit(decision.allowed ? 0 : 1)
