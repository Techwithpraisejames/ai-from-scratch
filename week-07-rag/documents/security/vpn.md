# VPN access

Department: security
Status: Active

## Policy

Connect to the company VPN before accessing private services. Enroll a managed device and enable multifactor authentication.

## Procedure and exceptions

Report connection failures to IT; never share VPN credentials.

## Before connecting

Use the company VPN for services that are reachable only on the private network. This policy governs the connection to that network. Application permissions are separate, so a successful VPN session does not grant access to every internal application or production system. Confirm that you are using an enrolled managed device and your own company account. Select the company configuration supplied by IT and complete multifactor authentication when prompted. Do not approve an authentication prompt you did not initiate.

Use [device security](devices.md) to check the device’s configuration if enrollment fails. An unmanaged device should not become the fallback for a broken VPN session. If another suitable managed device is available to you, follow the same enrollment and sign-in requirements. Do not ask a colleague to sign in for you or share a VPN account while troubleshooting.

## Connecting to a private service

Open the approved VPN client and confirm that it reports a connection before opening the internal address. Check that you are using the documented service link and the right company identity. Some services also require a role or a separate application sign-in. Follow the service owner’s access process for those permissions, and follow [production access](production-access.md) for production roles. If you are granted a private service login, the VPN requirement still applies while you use it.

When leaving the device unattended, lock the screen rather than relying on the VPN to protect an open session. Follow the normal device and data controls while connected. The VPN does not turn an unapproved folder, messaging channel, or external destination into an acceptable home for restricted data.

## Reporting connection failures

Open an IT ticket when the VPN fails to connect. Include the approximate time, device identifier, operating-system version, the VPN client message, and whether the issue affects the connection itself or only a particular internal service. Note whether the issue appeared after a device change, update, or move to another network. Remove credentials and sensitive URLs or customer details from screenshots before sharing them. Do not paste passwords or multifactor codes into the report.

For example, a teammate signs in to the VPN but cannot open a private dashboard. If the VPN client is connected and other private services are reachable, capture the dashboard’s authorization message for its owner rather than requesting broader VPN access. If the client cannot connect at all, report it to IT. An unexpected prompt following a message about expiring access should be handled using [phishing reporting](phishing.md). The [remote work policy](../operations/remote-work.md) describes the broader work arrangement; approved remote work does not waive the connectivity or device requirements for private services.
