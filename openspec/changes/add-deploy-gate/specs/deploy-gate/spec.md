## Purpose

Decides whether a requested deployment may proceed, and says why not when it
may not. It is the single place that encodes this company's promotion order,
production approval quorum, and production freeze window.

## ADDED Requirements

### Requirement: Deployment decision shape

The gate SHALL return a decision containing an `allowed` boolean, and when
`allowed` is false, a stable machine-readable `reason` code. Callers MUST be
able to branch on the reason code without parsing prose.

The reason codes SHALL be exactly: `invalid_promotion`, `canary_required`,
`insufficient_independent_approvals`, and `freeze_window_active`.

When a request violates more than one rule, the gate SHALL report the reason of
the first violated rule in the order: promotion order, then approval quorum,
then freeze window.

#### Scenario: An allowed decision carries no reason
- **WHEN** a deployment satisfies every rule
- **THEN** the decision has `allowed` true and no `reason`

#### Scenario: A rejected decision carries a stable reason code
- **WHEN** a deployment violates exactly one rule
- **THEN** the decision has `allowed` false and `reason` set to that rule's code

#### Scenario: The first rule in precedence order supplies the reason
- **WHEN** a deployment violates more than one rule at once, for example a
  `staging → prod` jump requested inside the freeze window
- **THEN** the decision reports the reason of the first violated rule in the
  order promotion, approvals, freeze window - here `canary_required`

### Requirement: Environment promotion order

The promotion order SHALL be `dev → staging → canary → prod`. A deployment
SHALL only target the environment immediately after the artifact's current
environment. `dev` SHALL be the entry point and requires no predecessor.

#### Scenario: Deploying to dev needs no predecessor
- **WHEN** a deploy targets `dev` for an artifact that has not been deployed
- **THEN** the gate allows it

#### Scenario: Promotion to the next environment is allowed
- **WHEN** a deploy moves an artifact from `dev` to `staging`
- **THEN** the gate allows it

#### Scenario: Skipping canary is rejected
- **WHEN** a deploy moves an artifact from `staging` directly to `prod`
- **THEN** the gate rejects it with reason `canary_required`

#### Scenario: Promoting backwards is rejected
- **WHEN** a deploy moves an artifact from `prod` to `staging`
- **THEN** the gate rejects it with reason `invalid_promotion`

### Requirement: Production approval quorum

A deployment to `prod` SHALL require two approvals. An approval whose approver
is the author of the deployed commit SHALL NOT count toward the quorum.
Environments below `prod` SHALL NOT require approvals.

#### Scenario: Two independent approvals allow the deploy
- **WHEN** a `prod` deploy of a commit authored by `dinda` carries approvals
  from `bagas` and `sari`
- **THEN** the gate allows it

#### Scenario: An approval from the commit author does not count
- **WHEN** a `prod` deploy of a commit authored by `dinda` carries approvals
  from `dinda` and `bagas`
- **THEN** the gate rejects it with reason
  `insufficient_independent_approvals`

#### Scenario: A single independent approval is rejected
- **WHEN** a `prod` deploy carries one approval from a non-author
- **THEN** the gate rejects it with reason
  `insufficient_independent_approvals`

#### Scenario: Staging does not require approvals
- **WHEN** a deploy moves an artifact from `dev` to `staging` with no approvals
- **THEN** the gate allows it

### Requirement: Production freeze window

Deployments to `prod` SHALL be rejected between Friday 15:00 and Monday 09:00
in the `Asia/Jakarta` timezone. The window SHALL be evaluated in
`Asia/Jakarta` regardless of the timezone of the machine running the gate.
Environments below `prod` SHALL NOT be subject to the freeze window.

#### Scenario: Friday afternoon in Jakarta is frozen
- **WHEN** a `prod` deploy is requested at `2026-08-21T16:00:00+07:00`
- **THEN** the gate rejects it with reason `freeze_window_active`

#### Scenario: A UTC server clock does not shift the window
- **WHEN** the gate runs on a machine whose timezone is `UTC` and a `prod`
  deploy is requested at `2026-08-21T09:30:00Z`, which is 16:30 in
  `Asia/Jakarta`
- **THEN** the gate rejects it with reason `freeze_window_active`

#### Scenario: Monday after 09:00 in Jakarta is open
- **WHEN** an otherwise valid `prod` deploy is requested at
  `2026-08-24T09:30:00+07:00`
- **THEN** the gate allows it

#### Scenario: The freeze window does not apply below production
- **WHEN** a deploy moves an artifact from `dev` to `staging` at
  `2026-08-21T16:00:00+07:00`
- **THEN** the gate allows it
