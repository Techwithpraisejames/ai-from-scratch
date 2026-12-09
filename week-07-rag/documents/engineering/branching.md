# Git workflow

Department: engineering
Status: Active

## Policy

Create short-lived feature branches from main and use pull requests to merge.

## Procedure and exceptions

Direct pushes to main are prohibited; squash merges are the default.

### Scope and branch setup

This workflow applies to engineering changes that land in the shared main branch, including application code, operational instructions and migration scripts. Start with the current main branch, then create a branch named for the specific change. If a proposed change spans multiple owners, split it into pull requests that can be reviewed and merged independently where possible. Keep unfinished or incompatible behavior behind an existing rollout control when one is available. Do not rely on a long-lived branch to keep production safe.

A short-lived branch has a defined purpose and an end: the work is merged, superseded or abandoned. Avoid combining unrelated formatting, dependency updates and behavior changes on the same branch. Such mixtures make it harder for a reviewer to identify what should be reverted if a release fails.

### Open and maintain the pull request

Open a draft when it helps others coordinate work before review. When the change is ready, describe the reason, expected behavior and any ordering constraints that affect deployment. Include verification evidence and point reviewers to companion changes, especially if another branch contains a prerequisite. A pull request is the durable record of why the branch existed, so move decisions made elsewhere into the description or comments.

If main changes during review, bring the updated base into the branch and check for conflicts that change behavior, not just conflicts marked by Git. Tell reviewers when a conflict resolution changes assumptions or introduces a material diff. Ask them to review the revised changes, and rerun required checks as appropriate. Clean working history is helpful, but do not rewrite a branch other people are actively using without coordination.

### Merge and cleanup

Use the pull request to merge only after the applicable review and checks are complete. A squash merge leaves main with a single change that can be understood on its own. Review the final commit message before merging; it should describe the resulting change, not reproduce intermediate work such as “fix comments.” Use a different merge method only when there is a clear reason to retain the underlying history, and make that reason visible to reviewers.

Delete the branch once it is no longer needed. Keep any follow-up in a tracked issue or a new branch rather than continuing unrelated work on a merged branch.

### Reverts and urgent changes

Start a rollback or hotfix branch from the revision appropriate to the change, and bring it back through a pull request. An emergency deployment window exception does not permit a direct push to main. For example, when a feature release is reverted during an incident, link the revert pull request to the incident and record which version reached production. That prevents later responders from mistaking the merge itself for a completed rollback.

See [Code review](code-review.md), [Testing standards](testing.md) and [Production deployments](deployments.md).
