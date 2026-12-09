# Observability

Department: engineering
Status: Active

## Policy

Services emit structured logs, latency metrics and error rates. Logs must not contain credentials.

## Procedure and exceptions

Each service owner maintains an alert runbook and reviews alert noise monthly.

### Signals that explain service behavior

The service owner is responsible for making it possible to tell whether the service meets expectations and where it is failing. Structured logs should identify a relevant event type, service and request context using values allowed by the data handling policy. Use consistent field names across comparable paths so responders can query events without knowing each component's internal vocabulary. Emit latency metrics and error rates for important operations, including where an upstream call is slow or returns failures that are hidden from a top-level success count.

A useful dashboard connects metrics to a user path. Show the volume behind an error rate where practical: a failure in a rarely used operation may be more actionable than an aggregate percentage suggests. If an operation uses a queue, distinguish time waiting from time executing. Service owners should be able to tell whether an increase in latency comes from their own work, a dependency or a backlog.

### Protect data in telemetry

Never emit credentials. Check ordinary logging and exception paths for request headers, environment values, session tokens and copied example strings. Where correlation helps, use a permitted identifier rather than a full request or response body. Keep fields needed for diagnosis and exclude unnecessary payloads. If a credential is observed in telemetry, restrict further exposure through approved mechanisms and report it to Security; simply deleting a local line does not address copies or the credential itself. Use synthetic events when verifying log formats and dashboard examples.

### Alerts and runbooks

For each service alert, maintain an operational link that describes what it measures, how to confirm impact, what to do first and when to escalate. Distinguish symptoms that require an immediate response from signals useful only while investigating. An alert should have a clear owner and a decision attached to it. If there is no meaningful action, consider whether a dashboard or issue is a better place for the signal.

Review alert noise monthly. Look for duplicate alerts from a single failure, recurring pages without customer impact and thresholds that do not reflect how the system behaves. Investigate missing alerts alongside noisy ones. When a change suppresses or reroutes an alert, verify that meaningful failures still reach an appropriate responder and record how to recognize the new alert behavior.

### Example: a healthy API with growing queue delay

A reporting endpoint might continue to acknowledge requests while workers fall behind. The dashboard should show both request latency and time until report generation. Its runbook should help on-call separate a lack of worker capacity from a dependency error and explain when delays constitute an incident. A dashboard built only around the endpoint's response code would miss the customer problem entirely.

See [Engineering documentation](documentation.md), [On-call rotation](oncall.md), [Incident response](incidents.md) and [Data handling](../security/data.md).
