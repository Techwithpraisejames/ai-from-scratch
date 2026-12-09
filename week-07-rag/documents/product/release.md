# Product releases

Department: product
Status: Active

## Policy

Release owners prepare notes and obtain QA sign-off before customer-facing launch.

## Procedure and exceptions

Support receives release notes at least two working days before planned launches.

## What counts as a launch

This policy applies when a new or changed capability becomes available to customers. Examples include enabling a feature flag for an external cohort, changing a visible default or retiring an existing workflow. An internal rollout or production deployment that keeps the change hidden is a separate engineering event. Follow [Production deployments](../engineering/deployments.md) for the mechanics and authorization of deployment; follow this policy for customer readiness when the feature becomes visible.

The release owner coordinates the launch record, notes, evidence and handoffs. Engineering identifies the production change and how to pause or revert exposure. QA verifies the customer scenarios and records its sign-off against the reviewed build and scope. Support uses the notes to prepare guidance and routes unfamiliar reports back to the designated release contact.

## Prepare notes and request sign-off

Describe what is changing, who is affected, whether customers need to take action and what remains unchanged. Include availability limits, known issues and any account settings that determine who sees the feature. Provide a short example that Support can use to identify expected behavior. Link internal instructions and evidence in the launch record, keeping confidential details out of customer-facing copy.

QA sign-off should identify the build or configuration reviewed and the main customer flows covered. Include relevant regressions, fallbacks and differences between enabled and disabled states. Use [Accessibility](accessibility.md) for coverage and handling of critical accessibility defects. A material change to the launch scope or behavior after review should be surfaced to QA and Support so they can confirm whether the existing evidence and notes still apply.

## Handoff and launch check

Send Support the notes with the planned launch timing and the person to contact with questions. If a planned date moves forward, check the two-working-day handoff against the new date rather than assuming the original schedule still satisfies it. Record unresolved support questions and update notes when an answer changes how agents should advise customers. If external communications include a delivery date, consult [Roadmap planning](roadmap.md) for product lead approval.

At launch, confirm that the actual audience and behavior match the record. Check early Support reports and the expected customer flow. If the team needs to pause, narrow or reverse customer exposure, make the decision visible to everyone who received the original handoff and revise the notes to match the current state. Route an active production disruption through [Incident management](../engineering/incidents.md) alongside the launch communication.

For example, Engineering can ship disabled billing controls to production ahead of a planned rollout. Before enabling them for customers, the release owner shares notes with Support within the required lead time and confirms QA sign-off on the enabled flow. Shipping the disabled code does not count as either the support handoff or the QA sign-off.
