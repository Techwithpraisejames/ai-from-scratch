# Database migrations

Department: engineering
Status: Active

## Policy

Schema changes must be backward compatible during rollout. Back up data before destructive operations.

## Procedure and exceptions

Test migrations in staging and document rollback or recovery steps.

### Plan a compatible rollout

The owning engineer is responsible for checking compatibility with every application version that can still reach the database, including background workers. Treat a deploy and a migration as separate steps even when they use the same release pipeline. During a rolling deployment, an old worker may finish a queued task after a new instance begins writing data. Verify that both can interpret the state they encounter.

For a column replacement, add the new column without removing the old one. Deploy application behavior that reads the intended representation while tolerating rows that have not yet been migrated. Backfill in controlled batches and reconcile the result before retiring old reads or writes. The removal is a separate destructive operation: confirm that old binaries and support tools no longer depend on the column and that a backup exists before removing it.

### Migration plan

In the pull request, describe the current schema, the proposed changes and the order in which they reach production. Identify expected locks, data volume and indicators that would make the operator pause. Give the database owner a way to distinguish progress from a stalled migration. For an interruptible operation, record how to resume without processing the same data incorrectly. Include validation queries or checks that compare expected and actual outcomes without exposing sensitive row contents.

Use staging to exercise the planned order against representative data. Check success, partial completion and recovery; a clean run against an empty database is not enough to establish safety for a populated one. Where practical, rehearse rollback with the prior application version. A transactional schema operation and a long-running backfill can fail in different ways, so verify both where relevant.

### Backup, rollback and recovery

Before a destructive operation, confirm that the backup includes the affected data and that the operator knows how to restore it under the service's access controls. Record the backup reference in the rollout notes rather than copying it to an unapproved location. A restore can overwrite legitimate writes made after the backup. The recovery plan should account for those writes and state who decides whether to restore, repair forward or isolate the affected path.

If a migration behaves unexpectedly, stop further rollout where possible and compare observed database state with the assumptions in the plan. Never assume that reversing the migration script reverses its data effects. If customers are affected, use the incident process for mitigation and updates. Limited permissions during an incident still follow Security's production access process.

See [Production deployments](deployments.md), [Incident response](incidents.md), [Data handling](../security/data.md) and [Production access](../security/production-access.md).
