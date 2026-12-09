# Customer feedback

Department: product
Status: Active

## Policy

Log feature requests with customer context, problem statement and impact in the product tracker.

## Procedure and exceptions

Product reviews requests weekly; submission does not guarantee delivery.

## Intake and routing

Use the product tracker when a customer describes a capability they need or a workflow the current product does not support well. Feedback can come through Support, customer interviews, surveys or account conversations. Capture the customer's goal in ordinary language before naming a solution. A customer asking for a “bulk edit button” might need to correct many records during a handoff; the desired outcome may be clearer than the first proposed interface.

If an existing feature appears broken, link the product entry to the defect rather than treating the workaround as a new feature request. Route an active service disruption through [Incident management](../engineering/incidents.md). Retain the product entry when the underlying need remains after recovery, such as clearer status information or a way to avoid repeating a manual workaround. Do not copy full private conversations into the tracker when a summary and a restricted source link will do. Follow [Data handling](../security/data.md) when attaching evidence.

## Write a request others can evaluate

Include the workflow, the type of customer affected and the circumstances in which the issue appears. Describe what the customer did, what they expected and what happened instead. Record the present workaround and its cost where known: repeated manual steps, an action that must be handed to Support or an outcome the customer cannot complete. Distinguish observed impact from assumptions. If the evidence comes from a single account, say so rather than implying a broader pattern.

Search for related requests before filing. Link corroborating reports to the existing issue when they describe the same underlying problem, while noting any important differences. Two accounts asking for exports may have different needs if one is trying to transfer records to another system and the other needs a human-readable audit record. Tagging both with similar terminology is useful for discovery; merging them is only useful when the shared problem can still be evaluated.

## Weekly review and follow-through

During weekly review, Product reads new items and corroborating reports, checks whether they are actionable and identifies questions for Support, account teams or the customer-facing owner. Useful outcomes include linking a duplicate, requesting more evidence, routing a defect or carrying a candidate into planning. Record the disposition and next owner so the next person can see whether the request needs more input or has already been considered.

For example, repeated requests for a permissions export can be grouped around the account-review task while keeping separate evidence about what information customers need and how they use it. Support can acknowledge that the problem has been documented and ask for a sample workflow; that is different from promising a date. Use [Roadmap planning](roadmap.md) for prioritization and external date approval, and [Product releases](release.md) for confirmed changes Support should communicate at launch.
