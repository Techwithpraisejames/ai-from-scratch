# Business continuity

Department: operations
Status: Active

## Policy

Department owners review continuity plans twice yearly and identify critical dependencies.

Continuity planning addresses loss of the people, facilities, tools, or suppliers a department depends on to keep essential work moving. A continuity plan explains what operation must continue, what can pause, who coordinates the response, and how colleagues will know which process to follow. It covers the department’s ability to operate during a disruption. The underlying engineering or security response remains with the team that owns it.

The department owner keeps the plan usable. Identify the people who can act when the normal owner is unavailable and check that the alternate can actually reach the instructions. Shared dependencies should name the team that operates them. For example, a support team can document that it depends on the identity provider, but it should not invent a recovery procedure for that system.

## Procedure and exceptions

Operations coordinates recovery exercises and records follow-up actions.

### Review dependencies and workarounds

Start with the work that would cause the most harm if interrupted. Trace what it needs: access to records, specialist staff, vendors, rooms, or another department’s approval. For each dependency, record how a disruption would be recognized, who can confirm it, and what work can continue without it. Check that the suggested workaround respects the same access and information-handling restrictions as the normal process.

The review should also identify where a fallback depends on the tool it replaces. A contact list stored only in an inaccessible workspace is not a practical fallback for that workspace. Resolve the access issue with the responsible team and record the approved alternative location, without circulating private contact details in the plan.

### Run and close a recovery exercise

Operations selects a scenario with the department owner and captures where participants make decisions. An exercise can be a discussion or a controlled walkthrough. Clearly mark the scenario as an exercise and avoid blocking live work. Participants should demonstrate how they would notify colleagues, find the current instructions, route urgent requests, and hand back work once normal operation resumes.

Each follow-up needs an owner, a clear deliverable, and a way to show it is done. If a backup contact lacks access to the guide, removing the issue from the exercise notes is not closure; the owner should update the guide and confirm the contact can retrieve it. Keep unresolved dependencies visible in the plan until a suitable fallback exists.

### Example: the office cannot open

The office owner confirms the site status, identifies bookings and visitors affected, and informs Operations. The notice describes the immediate alternative for employees and where to look for updates. Teams review work tied to the physical site and identify what can safely move elsewhere. See [Office access](office.md), [Remote work](remote-work.md), and [Internal communications](communications.md). A production outage during the same disruption still follows [Incident management](../engineering/incidents.md).
