# Production deployments

Department: engineering
Status: Active

## Policy

Production changes require a passing CI pipeline and one independent reviewer. Routine deployments occur Monday through Thursday.

## Procedure and exceptions

Emergency fixes may deploy outside the window with incident commander approval and retrospective review.

### Scope and readiness

This policy applies to changes that reach production, including application releases, production configuration and schema operations. Treat the passing CI result as evidence for the revision being deployed. A successful run on an earlier revision is insufficient if the build inputs have materially changed. An independent reviewer should be able to see what is changing, why it is ready and how the operator will recognize trouble. Pull-request approval requirements for authentication and payment changes still apply; the deployment minimum does not reduce them.

Before deployment, identify the rollout owner, the artifact or revision, affected services and any steps that must happen in order. Check whether another change is affecting the same service. Ask the on-call engineer about unresolved alerts or elevated risk when the planned release overlaps their work. A calendar slot alone does not establish readiness.

### Run the deployment

Use the normal release mechanism and authorized production access. Record the target environment and release identifier so another engineer can locate the change. Check baseline latency, errors and service health before beginning. During a phased release, inspect results from the portion that received the change before proceeding. Watch representative user paths as well as aggregate metrics; healthy totals can hide a failure limited to a particular integration or region.

If the rollout causes unexpected failures, stop the next phase and follow the documented recovery steps. A rollback may mean reverting configuration, restoring a previous artifact or applying a corrective change; a database migration can make those approaches non-equivalent. Where service impact warrants an incident, use the incident channel for coordination and record what was changed. Close a successful deployment by recording the outcome and any remaining work in the release record or linked issue.

### Emergency window exceptions

An emergency fix outside the normal Monday through Thursday schedule requires incident commander approval and retrospective review. Record the reason for acting outside the window with the incident, the proposed mitigation and the approval. Treat the exception as permission to use a different time window, not permission to bypass the passing CI, independent reviewer, branch workflow or production access requirements. If those prerequisites are not available, raise the blocker with the incident commander and consider an authorized operational mitigation while working toward a releasable fix.

For example, a time-sensitive config correction on Friday may be an appropriate emergency change if it mitigates an active incident and the incident commander approves. A completed routine feature does not become an emergency because it missed the regular release window. Use the retrospective to review whether the fix held and whether the team could have detected or reduced the risk earlier.

See [Code review](code-review.md), [On-call rotation](oncall.md), [Database migrations](database.md), [Incident response](incidents.md) and [Production access](../security/production-access.md).
