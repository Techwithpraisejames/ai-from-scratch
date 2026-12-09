# Engineering documentation

Department: engineering
Status: Active

## Policy

Every production service needs a README, ownership contact and operational runbook.

## Procedure and exceptions

Update documentation in the same pull request as behavior changes.

### Where each item belongs

The README should let a new maintainer find the service and understand its job without reading the source tree. Describe the main inputs and outputs, how to get a safe local setup, where production behavior is monitored and which team owns the service. Link to stable documentation for shared tools instead of repeating instructions that another team maintains. Keep ownership information in a place responders can find when the original authors are unavailable. Prefer a team contact or maintained ownership reference over a single engineer's personal contact.

The operational runbook serves a different need. Write for the person who receives an alert and has not worked on the service recently. Show how to recognize a problem, where to inspect it and what information to gather before escalating. Distinguish a diagnostic observation from an action that changes production state. Identify which operations need authorization and link to the source of those rules. Keep credentials and customer data out of the documentation. If an example needs realistic input, use synthetic values or approved redacted data.

### Update the behavior and the evidence together

When a pull request changes behavior, update the relevant documentation in that same pull request. A configuration change might need a README update; a new failure condition might need a runbook update or an alert link; a contract change might need API examples. Show what is different in the deployed system, not just what a function was renamed to. If the behavior is being rolled out gradually, label which instructions apply to the old version and which apply after the change. Give readers a way to check which version they are using.

Authors write and verify the changed instructions. Reviewers should compare them to the behavior in the code and catch stale links or unsupported assumptions. When a service is transferred, update the ownership contact and runbook pointers so alerts and operational questions reach the new owner. Keep historical rationale in decision records and active instructions in the runbook; a past decision is useful context but should not be mistaken for the current procedure.

### Example: introducing retry behavior

If an integration begins retrying after a timeout, update the public API notes if callers can observe a different outcome. Update the runbook to show how to distinguish normal retries from a backlog that needs intervention. Link the metric or dashboard, explain what a growing backlog looks like and name the team to contact when the integration itself is unavailable. The pull request should contain the behavior change and both documentation updates so the support instructions are never ahead of or behind the shipped change.

See [API standards](api.md), [Architecture decisions](architecture.md), [Observability](observability.md) and [On-call rotation](oncall.md).
