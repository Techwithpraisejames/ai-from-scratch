# Testing standards

Department: engineering
Status: Active

## Policy

New business logic requires unit tests; external service boundaries require integration tests.

## Procedure and exceptions

CI blocks merging when required checks fail. Flaky tests need a tracked remediation issue.

### Match the check to the risk

Unit tests cover business rules in isolation. Include cases that exercise meaningful differences in behavior, such as an order that can no longer be canceled after fulfillment or an invoice that should not be paid twice. Assert outcomes rather than implementation details so a safe refactor does not break the suite. Use deterministic inputs for time, randomness and similar dependencies when those values affect the decision under test.

Integration tests cover external service boundaries: databases, queues, storage and upstream or downstream APIs. Use an environment or contract fixture that represents how the dependency behaves. Verify how the boundary handles failures as well as its normal response. A stub for a business-logic unit test need not emulate the entire dependency, but it is not evidence that the live integration accepts the same payload or errors the same way. Do not use production customer records or credentials in test fixtures.

### Pull requests and CI

The author describes which behavior was tested, where the evidence appears and any important paths that could not be exercised. If a change fixes a defect, add a regression case that demonstrates the expected behavior and would have caught the original failure where practical. When changing a migration, try out the rollout and recovery steps in staging under the database policy. A release-level check can complement lower-level tests but does not replace the required unit and integration coverage.

Reviewers check that test expectations match the requirement and that fixtures do not accidentally remove the conditions that caused the bug. Check the behavior of old and new callers when a contract changes. CI enforces required checks before merging. A local pass is useful diagnostic evidence, but it does not override a failed required check. After a material revision, rerun the relevant tests and verify the required CI checks against the revised change.

### Investigate intermittent failures

A rerun can help distinguish a reproducible product defect from an intermittent test failure, but a green rerun does not explain what happened. Capture the failing step, environment and known symptoms in the tracked remediation issue. Identify an owner who can investigate whether the failure came from timing, shared state, test infrastructure or application behavior. Keep the required check in effect unless the repository's owners resolve the underlying issue through the usual review process. Removing an assertion solely to obtain a passing pipeline hides the risk rather than addressing it.

For example, an integration test may fail only when another test uses the same queue. Give each run isolated state and check that it still exercises duplicate delivery, if that is part of the queue contract. Avoid solving the interference by excluding the failure path altogether.

See [Code review](code-review.md), [Database migrations](database.md), [API standards](api.md) and [Git workflow](branching.md).
