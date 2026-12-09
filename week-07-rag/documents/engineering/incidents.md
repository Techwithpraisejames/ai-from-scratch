# Incident response

Department: engineering
Status: Active

## Policy

Severity 1 incidents require acknowledgment within five minutes and updates every 30 minutes.

## Procedure and exceptions

The incident commander coordinates mitigation; a blameless review is due within five working days.

### Open the incident

An incident begins when there is a credible interruption, serious degradation or risk to a production service that needs coordinated action. The person who detects it records the start time, affected user experience and evidence available. For Severity 1, send acknowledgment within five minutes even if the diagnosis is incomplete. Acknowledgment should say who is responding and where the response is being coordinated. It does not require knowing the root cause.

Use the designated incident channel or record as the shared timeline. Keep technical actions and decisions there, with restricted evidence stored separately and referenced only as appropriate. Label suspected causes as hypotheses. The primary on-call engineer may start triage, but once the incident commander is assigned, responders follow the commander's coordination and avoid contradictory production changes.

### Assign responsibilities and communicate

The incident commander sets mitigation priorities, assigns owners and checks that someone is recording decisions. An engineer handling a technical action should state the intended effect, the conditions for stopping and when results are expected. Another responder can keep a timeline and update stakeholders so the technical owner can concentrate on recovery. If the people performing these roles change, identify the new owners in the incident record.

For Severity 1, issue an update every 30 minutes even when the root cause is still unknown. State the current impact, the mitigation underway and what will be checked next. Do not promise restoration times without evidence. External messages should follow the responsible team's communication process and should omit credentials and unnecessary customer details. Use a consistent incident record so teams do not mistake an internal status change for an external announcement.

### Stabilize and review

Prioritize reducing impact before pursuing the full explanation. An emergency deployment outside the normal window must follow the deployment policy, including incident commander approval and retrospective review. Record the production revision or operational action and its observed effect. Check affected user paths and service indicators before declaring recovery; a falling error rate alone may not show that queued work or failed transactions were recovered.

Within five working days, complete the blameless review for Severity 1. Reconstruct what happened, which conditions made it possible, how it was detected and which actions improved or delayed recovery. Assign owners to substantive follow-ups and link any change to alerts, runbooks or architecture assumptions. The review should make it easier for the next team to respond rather than assign fault to whoever was on call.

For example, if high checkout errors coincide with a rollout, identify the affected revisions and user paths before choosing a mitigation. Keep reporting impact on schedule while the technical owner investigates whether the correlation is causal.

See [On-call rotation](oncall.md), [Observability](observability.md) and [Production deployments](deployments.md).
