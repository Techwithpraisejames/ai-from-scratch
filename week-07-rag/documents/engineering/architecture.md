# Architecture decisions

Department: engineering
Status: Active

## Policy

Material architectural changes require an architecture decision record describing alternatives and tradeoffs.

## Procedure and exceptions

The owning team reviews the record before implementation and revisits it when assumptions change.

### When the record is needed

An architecture decision record (ADR) is for a decision that is costly to undo or changes how multiple parts of a system are expected to work together. Examples include a different persistence model, a new component on a critical path or a change in ownership of a shared interface. A refactor that keeps the same behavior and constraints can usually be explained in its pull request. If the refactor changes failure modes for callers or transfers operating responsibility to another team, document that decision in an ADR.

### What to write

Start with the problem, affected services and conditions that limit the options. State the assumptions that matter, such as which system is authoritative, whether callers can tolerate delay and who can operate the solution. Separate requirements from preferences. Include alternatives that could actually solve the problem, including keeping the current design when it is viable. Describe the maintenance and migration costs of each, not just the cost of initial implementation.

Record the chosen design, the reasoning and the consequences the team accepts. Explain how a proposed migration can be paused or reversed, or what recovery looks like if it cannot be reversed. Identify unresolved questions and name the role responsible for following up. Link to any interface proposals, rollout plans or service documentation rather than copying details that will change independently.

### Review process

The proposing engineer drafts the record and sends it to the owning team before implementation. Bring in downstream maintainers when their contracts or support duties change. An owning team review should establish the decision and record material objections; it does not replace code review, vendor review or authorization for production access. If a proposal is not ready, capture the evidence needed to decide rather than recording a tentative preference as an accepted decision.

Keep accepted records discoverable from the service README or the service's design notes. When an assumption changes, add a dated follow-up or a superseding ADR with a link to the earlier decision. Preserve the original rationale so an engineer responding to an incident can see why a dependency or safeguard exists. Update the runbook if the new decision changes diagnosis or recovery.

### Example: introducing asynchronous work

A team considering a queue for report generation should compare keeping synchronous requests, a queued worker and any viable existing shared service. The record should explain what clients see when work is delayed, what happens when a job is delivered more than once, and who handles work that cannot be completed. If a downstream service later needs an immediate result, reopen the relevant assumption rather than silently changing the accepted contract.

See [Engineering documentation](documentation.md), [Database migrations](database.md) and [Data handling](../security/data.md).
