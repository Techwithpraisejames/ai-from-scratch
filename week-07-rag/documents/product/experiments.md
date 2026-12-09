# Product experiments

Department: product
Status: Active

## Policy

Experiments require a hypothesis, primary metric and stopping criteria before launch.

## Procedure and exceptions

Review privacy implications and document results even when the hypothesis fails.

## Scope and ownership

Use this policy when Product varies an experience to learn whether a change produces a specific outcome. Examples include testing onboarding copy, evaluating a search interface or comparing entry points to an existing feature. A gradual exposure plan for operational safety can look similar, but it answers a different question. If a phased rollout is also being used to measure a hypothesis, document the experiment decision before exposure rather than reconstructing one from the results.

The product owner maintains the experiment record and is responsible for the final decision. Engineering confirms that exposure, assignment and event collection behave as described. The analyst or metric owner checks how the primary metric is computed and flags signals that cannot be interpreted reliably. QA verifies that people can complete both the baseline and changed flows, including error and recovery paths.

## Prepare the experiment record

State the proposed change, the customer problem and the expected effect in the cohort being studied. Describe who is eligible, how exposure is assigned, what the comparison group sees and which surfaces it affects. Specify the primary metric with its numerator, denominator and observation window where applicable. Choose stopping criteria that distinguish a planned conclusion from an early stop for customer impact, data quality problems or unexpected behavior. Secondary observations can explain a result; they do not replace the primary metric after the experiment begins.

List the events and customer attributes the analysis actually needs. Check whether the proposed tracking collects anything the normal product flow does not. Minimize data in the record, link to aggregate results where possible and consult [Data handling](../security/data.md) for classification and access. Identify any open privacy decision before launch rather than treating privacy review as a step after analysis. For a customer-facing launch, use [Product releases](release.md) for QA sign-off and the Support handoff.

## Monitor and close the record

Check that the intended audience saw the correct experience and that event instrumentation matches the analysis definition. Track interruptions and any audience, instrumentation or product changes that make the comparison harder to interpret. If stopping criteria are met, record why exposure ended and whether the evidence supports rollout, iteration or doing neither. A failed hypothesis, an inconclusive result and an invalid comparison should be recorded distinctly, along with the information that supports the conclusion.

For example, an onboarding test may aim to improve successful setup completion. If a logging issue counts retries as additional completions, the higher event count does not establish that more customers finished. Record the measurement problem and interpret the result under the stopping criteria. Link the closing decision to [Roadmap planning](roadmap.md) if it changes priority and to [Customer feedback](feedback.md) if qualitative reports help explain why people struggled.
