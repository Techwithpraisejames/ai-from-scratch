# Code review

Department: engineering
Status: Active

## Policy

Pull requests require one approval; changes to authentication or payments require two.

## Procedure and exceptions

Authors must resolve blocking comments and rerun tests after material changes.

### What approval covers

Review is an independent check of the change that will be merged. It covers whether the implementation matches the described intent, how failures affect users and whether verification is proportionate to the change. For authentication or payment changes, the higher approval requirement applies even if the patch is small. Examples include modifying session validity, moving an ownership check or changing how payment status affects access. Purely cosmetic edits near that code need to be evaluated by actual impact rather than by the directory alone.

A reviewer should indicate that they are approving the change, not just acknowledging discussion. Approval belongs to the revision reviewed. If key behavior changes afterward, ask reviewers to inspect the relevant revision instead of assuming an earlier sign-off covers it. Deployment readiness and access authorization remain separate from the pull-request review.

### Author checklist

Explain the problem and summarize the behavior before and after the patch. Include verification results, likely failure modes and any manual steps required to deploy or recover. Highlight generated files, migrations or large mechanical changes so reviewers know where to focus. Link to any change in service contracts or operating assumptions. Do not attach restricted production records as reproduction evidence; use redacted or synthetic examples and describe the omitted details.

Respond to each blocking comment with the change made or the reason for disagreement. When a decision cannot be settled in the thread, involve the owning team and record the outcome in the pull request. Mark a discussion resolved once the underlying concern has been addressed. After a material edit, rerun tests and update stale verification notes before asking for another approval.

### Reviewer checklist

Trace the most important path from entry point to state change and check what happens when the operation fails partway through. Check boundary conditions and caller assumptions, especially when a public contract or a data migration changes. Read the relevant tests rather than relying only on a green result. When testing relies on an external dependency, check that mocks have not hidden the actual contract.

Label comments that prevent approval and give a concrete reason. Distinguish those from optional suggestions. Small style differences should not block a change unless they affect maintainability or an established project convention. Do not approve work merely because another reviewer is familiar with the area.

### Example: retrying an invoice payment

A change that affects when a payment is attempted again requires two approvals. The author should show how the system behaves when an external response is delayed or a delivery is duplicated. Reviewers should check that the customer-visible result agrees with the recorded payment state. If a reviewer asks for a behavior change, verify the revised flow before merge.

See [Git workflow](branching.md), [Testing standards](testing.md) and [Production deployments](deployments.md).
