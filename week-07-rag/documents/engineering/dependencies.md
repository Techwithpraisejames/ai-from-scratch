# Dependency management

Department: engineering
Status: Active

## Policy

Critical dependency vulnerabilities must be remediated within 48 hours of confirmation.

## Procedure and exceptions

Pin application dependencies and review automated update pull requests weekly.

### Pinning and reproducibility

The owning engineering team keeps its dependency declarations and lockfiles aligned. Pin the version the application actually resolves, not just the direct package labels written in its manifest. Update the manifest and lockfile together where the package manager uses both. A deploy, build or recovery should not silently pick up a different release because a dependency range changed underneath it. Include generated dependency metadata with the change when the repository uses it to reproduce builds.

A transitive dependency is still part of the service. When reviewing a transitive update, identify which direct dependency brings it in and inspect the resolved graph. Prefer a supported upstream change when available. If an override is used to reach a safe version, document why, how the service was verified and what would allow the override to be removed.

### Routine review

During the weekly review of automated pull requests, check the proposed release notes, removed functionality and any changes to build or runtime behavior. Prioritize updates that resolve real exposure, keep the application supported or unblock another planned change. Do not merge unrelated major changes as a batch merely to clear an update queue. Grouping small related updates can be useful when they are verified together and the failure, if any, can still be attributed.

Record why an update is deferred if the reason is not obvious from the pull request. A compatibility constraint needs an owner and a follow-up, otherwise the next review will repeat the same investigation. Review dependency changes through the normal pull-request process and exercise a representative service path after changing packages that affect it.

### Confirmed critical vulnerability

Determine whether the affected version is present in the shipped service by inspecting the resolved dependency tree and deployed build, not just the manifest. Record the affected service, evidence supporting confirmation and the owning engineer. Confirmation starts the 48-hour remediation window; the next weekly review does not reset it. Choose a maintained fixed version or remove the affected dependency as appropriate. If a patch is blocked, involve the service owner and Security promptly, document what can reduce exposure meanwhile and keep the remediation deadline visible. A mitigation should not be described as a permanent fix unless it actually removes the exposure.

For example, if a library flagged in an alert appears only in a developer tool, first establish whether the production artifact includes it and treat build-time exposure separately. If the vulnerable code is in the deployed service, verify the corrected artifact as well as the lockfile. Merging a change does not update a running service by itself.

See [Testing standards](testing.md), [Code review](code-review.md), [Production deployments](deployments.md) and [Vendor security reviews](../security/vendors.md).
