# Production access

Department: security
Status: Active

## Policy

Production access requires security training, manager approval and a ticket reviewed by Security. Access expires after 90 days unless renewed.

## Procedure and exceptions

New engineers start with staging access. Use individual accounts and multifactor authentication.

## Choosing the access to request

Use staging for onboarding, training, and ordinary checks that do not require production data or live services. Production permissions should match the work, whether the need is read access to service health, an operational change, or another approved responsibility. Request access to the relevant service and role rather than broadly requesting every environment the team manages. Joining an on-call rotation or accessing staging does not automatically grant production permissions.

Before opening a ticket, confirm which service and environment are involved and complete the required security training. In the ticket, describe the work, why staging is insufficient, the permissions needed, and when the work is expected to end. Reference the relevant project, incident, or operational responsibility without copying restricted data into the request. Record manager approval in the ticket. The manager confirms the work need, while Security reviews the access request. Treat access as pending until the approval process is complete and the account can actually use the authorized role.

## Using and renewing access

Use your individual account with multifactor authentication. An approved VPN connection or a shared service credential is not a substitute for an approved production role. Check the environment before acting. If the task involves a deployment, schema change, or other controlled work, follow the corresponding workflow in addition to satisfying the access policy. The access ticket establishes who may connect; it does not replace approval to make a specific change.

Track the access expiry in the request record. If an ongoing responsibility still needs access, request renewal before expiry and explain the current need. Confirm that the manager and Security have reviewed the request; do not infer renewal from past use. If the access is no longer needed, tell the service owner or Security so it can be removed rather than leaving unused permissions active. At offboarding, coordinate account removal through [HR offboarding](../hr/offboarding.md), which applies independently of the access expiry date.

## Working during an urgent issue

If an incident requires someone with an approved role, use the [on-call](../engineering/oncall.md) or [incident response](../engineering/incidents.md) process to reach the right operator. Do not borrow somebody else’s account or treat urgency as a substitute for approval. A teammate without access can still document observations and coordinate the issue without acting in production.

For example, an engineer investigating stale data can reproduce the behavior with staging samples. If checking the production service becomes necessary, they can request the smallest role that supports that investigation and point to the issue in the ticket. See [data classification](data.md) before taking any copies and [deployments](../engineering/deployments.md) before releasing a change.
