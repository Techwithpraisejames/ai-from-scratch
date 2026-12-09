# On-call rotation

Department: engineering
Status: Active

## Policy

Primary on-call shifts last seven days; a secondary engineer provides backup.

## Procedure and exceptions

Handoffs include active incidents, risky deployments and unresolved alerts.

### Coverage and role boundaries

The rotation gives each supported service an accountable first responder. The primary reads pages, confirms impact and starts diagnosis or escalation. The secondary is the backup when the primary is unavailable or when a response needs another engineer. Both should know where the runbooks, dashboards and ownership contacts are before taking a shift. The on-call assignment does not grant production access by itself; arrange authorized access through Security if the service needs it.

Keep the published schedule current when engineers exchange shifts. The engineer requesting a change should confirm that the replacement has accepted it and that both primary and secondary coverage are visible. If a gap cannot be resolved with the scheduled engineers, raise it with the owning team before it becomes an uncovered period. A message proposing coverage is not the same as a confirmed handoff.

### Handoff routine

The outgoing primary hands over active incidents, risky deployments and unresolved alerts at the change of shift. For an incident, include the incident record, current impact, command ownership, mitigations attempted and the next expected communication. For a deployment, name the revision, what would trigger a pause or rollback and who owns the rollout. For an unresolved alert, explain what was checked and what remains uncertain; a dashboard link without context leaves the next person repeating triage.

Use the team's handoff record to capture those items where the incoming primary and secondary can see them. The incoming primary checks that ownership is clear and asks about outstanding decisions. If an incident is still active, transfer only the roles that are changing, and announce role changes in the incident record. The rotation handoff does not replace the incident commander or restart the incident update schedule.

### During the shift

When paged, use the alert's runbook to distinguish a service symptom from a single noisy observation. If the service appears affected or diagnosis exceeds the responder's context, ask the secondary or owning team for help. Escalate using the incident procedure when the situation requires coordinated mitigation. Record actions as they happen. For recurring alerts that are not an incident, capture the evidence in an issue so the service owner can review the underlying problem rather than repeatedly dismissing the page.

### Example: handing over a risky release

The outgoing primary knows a release is waiting for the database team to finish a backfill. The handoff should link the rollout and migration plans, identify who will confirm completion and state what symptoms would indicate the new application is seeing stale data. The incoming primary can then continue watching without assuming the pending rollout is already deployed or the backfill is complete.

See [Incident response](incidents.md), [Observability](observability.md), [Production deployments](deployments.md) and [Production access](../security/production-access.md).
