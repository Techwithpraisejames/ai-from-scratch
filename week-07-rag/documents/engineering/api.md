# API standards

Department: engineering
Status: Active

## Policy

Public APIs use versioned routes and consistent error responses. Breaking changes require 90 days notice.

## Procedure and exceptions

Document authentication, pagination and rate limits before release.

### Scope and compatibility

The owning team is responsible for the contract clients see, including status codes, response bodies and how clients resume a list operation. Apply versioning to public routes even if the service currently has only one consumer. Internal routes that are exposed through a partner integration should be treated as public contracts for that integration. The purpose of a version is to let clients upgrade on their own schedule, without having to coordinate a deployment with the service team.

An additive change is safe only when supported clients can continue with their existing requests and parsing assumptions. Removing a property, narrowing an accepted value or turning an optional field into a required one is a breaking change. An error code may also be part of the contract if client logic branches on it. If the team cannot establish compatibility, plan the change as breaking rather than calling it additive on the strength of a staging smoke test.

### Before releasing an endpoint

1. Identify the intended consumers, the owning team and any clients that rely on the old route. Bring the proposed contract and rollout order to code review.
2. Document the authentication scheme, required permissions and failure responses. Distinguish a request without valid authentication from an authenticated request that lacks access. Use a consistent error shape that clients can parse without reading a human message.
3. For list routes, show how to start and continue a request, identify the end of results and handle a cursor that is no longer usable. Describe the stable ordering needed to make page boundaries meaningful. State how rate limits are exposed and which responses warrant a retry. Avoid implying that retrying an operation that changes state is always safe.
4. Exercise both success and failure paths at the service boundary. Include an example request and response with synthetic values and no live tokens or customer identifiers.

### Deprecation and migration

For a breaking change, the owner publishes the affected routes, replacement behavior, migration instructions and intended retirement date with the required notice. Give consumers a way to compare old and new requests. Track adoption against the old version before removal, and communicate any changed retirement plan through the same release channels. A notice in the source repository alone is unlikely to reach external consumers.

For example, if a client filters orders by a status that will be retired, the migration guide should show the equivalent filter on the new version. Test whether the new results cover the same cases, including empty pages and retryable failures, before recommending migration.

See [Testing standards](testing.md), [Engineering documentation](documentation.md) and the [Product release process](../product/release.md).
