# Personal Skill Registry

A Git-native registry of reusable AI-agent skills for GitHub Copilot, Devin, and ChatGPT Agent / Codex.

## MVP

This repository currently provides:

- a canonical `SKILL.md` contract;
- a machine-readable registry;
- an experimental Retell interviewer skill and four engineering workflow skills;
- a dependency-free registry validator;
- platform adapter guidance;
- GitHub Actions validation.

## Repository layout

```text
skills/       Canonical skill definitions and assets
adapters/     Platform-specific discovery and invocation guidance
docs/         Contracts and design documentation
scripts/      Deterministic validation tools
tests/        Automated checks
registry.yaml Skill index (JSON syntax, valid YAML)
```

## Validate locally

Requires Python 3.9+ and no third-party packages:

```bash
python3 scripts/validate_registry.py
python3 -m unittest discover -s tests -v
```

A skill is registered only when its `SKILL.md` satisfies the contract in [docs/skill-contract.md](docs/skill-contract.md) and the validator passes.

## Lifecycle

```text
experimental -> active -> deprecated -> archived
```

Promotion to `active` requires human review and reproducible validation evidence.

## Engineering workflow skills

| Skill ID | Use when |
|---|---|
| `architecture-design` | Define the smallest architecture, contracts, workflow and delivery slices |
| `architecture-critic` | Independently challenge a proposal and prioritize findings |
| `validation-design` | Prepare independent fixtures, acceptance tests and evidence gates |
| `engineering-retro` | Review actual outcomes and propose reusable, validated lessons |

Invoke skills independently or hand off reviewable outputs between agents. See
[Engineering Skill Workflow](docs/engineering-workflow.md) for the common
handoff envelope, gates and manual behavior trials. Registry/CI checks verify
structure and discovery; real agent behavior, cross-platform execution and value
remain subject to manual trials and human review. All four skills begin as
`experimental`. No new runtime dependency or orchestrator is required.
