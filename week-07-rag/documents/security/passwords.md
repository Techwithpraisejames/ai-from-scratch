# Password management

Department: security
Status: Active

## Policy

Use the approved password manager and unique passwords for company accounts.

## Procedure and exceptions

Store shared service credentials in the approved secrets vault, not chat or source code.

## Personal account credentials

Use the approved password manager to create and keep a unique password when setting up a company account. An account governed by another team's application process still follows this policy. If an account uses company single sign-on, follow its sign-in instructions rather than creating an unnecessary local credential. Where the service requests multifactor authentication, follow the service's enrollment guidance and keep the additional factor separate from anything you might disclose to another person.

Use the actual application address or a trusted sign-in link when retrieving a credential. If the password manager does not recognize a site that normally appears automatically, stop and verify the address before manually copying a password. A request from a colleague to send your password or recovery code is not an account handoff. Ask the service owner for an individual account or the appropriate role instead.

## Service credentials

Service accounts, integration keys, and other credentials that a team must manage together belong in the approved secrets vault. Record enough context next to the vault entry or in linked team documentation to identify the owning team, intended service, and environment. Document where a credential is referenced without recording its value in the documentation. Keep access restricted to people and services that need it for their role. Never paste a value into a ticket, chat, pull request, source file, or shared example. Use a descriptive placeholder in examples and regular references to the approved vault in operational instructions.

During a team change or a service handoff, confirm who owns the vault entry and whether an individual should be removed from its access list. Do not move a service credential into a personal password manager entry so a new teammate can find it. For human access to production, follow [production access](production-access.md); possession of a service credential does not confer approval to act as an operator.

## Recovery and suspected exposure

If you cannot sign in, start with the service’s approved recovery route or contact IT. Do not solicit somebody else’s password as a workaround. If a credential may have been exposed, contact Security and identify the account or vault entry without repeating the secret. Include where it may have appeared and whether it was used elsewhere. Coordinate replacement with the owning team and Security so dependent services can move to the replacement without leaving an exposed value active.

For example, if a teammate posts an integration key in a chat channel, simply removing the message may leave copies in notifications or earlier views. Report where the key appeared rather than forwarding it. Follow [phishing reporting](phishing.md) if a suspicious site or message was involved and [VPN access](vpn.md) for private network sign-in problems.
