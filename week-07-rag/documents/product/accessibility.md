# Accessibility

Department: product
Status: Active

## Policy

New customer-facing interfaces target WCAG 2.2 AA. Test keyboard navigation and screen-reader labels.

## Procedure and exceptions

Critical accessibility defects block release until resolved or formally waived.

## Scope and responsibility

This policy applies to new customer-facing pages, forms, navigation, account settings and controls introduced through feature flags. Review the complete task the customer is trying to finish, including entry points, validation, confirmations and recovery from errors. Using an existing design-system component does not establish that the assembled view is accessible. A component can behave correctly in isolation but lose its label, focus order or contrast in a new layout.

The product owner writes accessibility acceptance criteria with Design and Engineering. Design specifies reading order, focus behavior and how to communicate status or errors. Engineering implements those behaviors in the actual interface. QA verifies the integrated flow and records evidence in the release ticket, including the build reviewed and the steps used. Product tracks unresolved findings through release review.

## Review a customer flow

Start with a task, such as creating an account or changing notification preferences. Complete the task using the keyboard alone. Check that focus stays visible, moves through controls in a logical order and returns somewhere useful when a dialog closes. Verify that hidden or disabled controls do not create dead ends. Check whether a customer can find, understand and correct an invalid form input without using a pointer.

Use a screen reader to confirm that controls announce a useful name, role and state. Check that a status change can be discovered without moving around the whole page and that error messages identify the affected field. Inspect labels in context: a list of buttons that all say “Edit” may be ambiguous if the screen reader does not announce what each button edits. Use automated results to identify additional checks, but keep the hands-on evidence for the tasks QA actually completed.

## Defects and the release decision

Describe a defect in terms of the blocked or degraded task. Include the relevant page and state, how to reproduce the issue, what a customer encounters and the expected behavior. A fix is ready for sign-off after QA repeats the affected task on the corrected build. If a critical defect cannot be resolved for the planned release, route it through formal waiver review. Record the affected experience, decision, scope and follow-up in the release record. A workaround supplied in a comment or a defect moved to the backlog is not a waiver.

For example, a settings dialog may show a valid Save button while trapping keyboard focus in its help panel. Document the unreachable Save action and verify the complete save-and-close flow after the fix. Link the evidence to [Product releases](release.md) for the QA handoff. Use [Customer feedback](feedback.md) for related reports after launch, with a link back to the defect so duplicate reports add evidence without hiding the original issue.
