# Handoff

## Purpose and scope
Transfer only the context required for another agent or new conversation to resume a task. The handoff is a portable snapshot, not a transcript, retrospective, Issue log or instruction to execute downstream work.

## Trigger conditions
Use `/handoff [target]` or `/use handoff` to prepare a handoff immediately from the visible task context. Target is optional.

## Inputs
Visible session history, current objective, confirmed decisions, authorized repository/branch/revision and artifact references, verification evidence, remaining work and constraints. Ask only for a missing input essential to resumption; label other unknowns.

## Outputs
Default: one Markdown file named `session.handoff.md` (use a clearly distinguishable name rather than overwrite unrelated files). Include:
- Goal and status.
- Confirmed requirements and decisions; proposals and unknowns separately.
- Relevant authorized source references and baseline.
- Completed work and actual verification results, including not-run tests.
- Remaining tasks, blockers, constraints and acceptance criteria.
- Recommended next action for the receiving agent.

Use a verified workspace/file-generation tool or downloadable file when available. If Markdown file creation is unsupported, return complete Markdown inline for the user to save and explicitly state that no file was created. Do not substitute DOCX unless requested.

## Workflow
1. Establish session boundary and intended recipient; collect only necessary evidence.
2. Separate confirmed results from plans and unknowns. Do not reconstruct unavailable history.
3. Remove secrets, confidential material not authorized for the recipient, private data, and protected plaintext not permitted at the output destination. If the boundary is uncertain, ask or omit.
4. Assemble the minimal self-contained Markdown package. Use references instead of copying large artifacts.
5. If writing is supported and authorized, create a file in the designated workspace; verify it exists and report its actual path or download link. Otherwise return the inline Markdown fallback.
6. Stop after the package is ready; do not send, push, invoke another agent or run the next task unless separately authorized.

## Tools and dependencies
No mandatory runtime. Authorized workspace/file-generation capability is required only for the file output. Respect repository encryption and destination policies.

## State and memory
A handoff is a point-in-time snapshot. Do not overwrite unrelated artifacts or write durable memory automatically. Preserve actual source revision when available.

## Validation and acceptance
The receiving agent can identify the goal, baseline, constraints, evidence, next action and measurable exit without the original chat. No invented results, secrets or unapproved external transfers. File receipt must be verified.

## Failure and termination
If a required input or authorized destination is missing, report the gap; deliver safe partial or inline content where useful. Never claim an unavailable file or successful transfer.

## Human review
The user reviews the package and decides where to send it. The command authorizes only preparation and supported file generation within the allowed workspace, not external publication.
