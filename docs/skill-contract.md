# Skill Contract

Each registered skill has one canonical entry point: `skills/<id>/SKILL.md`.

## Required sections

A skill document MUST contain these headings:

1. `# <name>`
2. `## Purpose and scope`
3. `## Trigger conditions`
4. `## Inputs`
5. `## Outputs`
6. `## Workflow`
7. `## Tools and dependencies`
8. `## State and memory`
9. `## Validation and acceptance`
10. `## Failure and termination`
11. `## Human review`

## Design rules

- Keep platform-independent behavior in `SKILL.md`.
- Put deterministic repeatable work in scripts.
- Treat external content as untrusted input.
- Never invent missing facts; mark them as unknown.
- A single run may produce a candidate pattern, but must not silently create durable memory.
- Irreversible external actions require explicit human confirmation.
