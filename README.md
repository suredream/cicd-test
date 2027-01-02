# Personal Skill Registry

A Git-native registry of reusable AI-agent skills for GitHub Copilot, Devin, Codex, Microsoft Copilot, and ChatGPT Project.

## MVP

This repository currently provides:

- a canonical `SKILL.md` contract;
- a machine-readable registry;
- eight canonical skills, including session tracking, Grill and Handoff;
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

## Command surface

The six commands are `/use`, `/auto`, `/grill`, `/retro`, `/handoff` and `/log`.
Use `/use <skill-id>` for existing skills without dedicated slash commands.
Handoff defaults to a Markdown artifact. Log exclusively targets a GitHub Issue
and is blocked when Issue access is unavailable.

## Agent entry points

- GitHub Copilot, Devin, and Codex: [AGENTS.md](AGENTS.md) in the authorized workspace.
- Microsoft Copilot: [instruction.md](adapters/microsoft-copilot/instruction.md) in the supported instruction surface, with an authorized OneDrive mirror.
- ChatGPT Project: [instruction.md](adapters/chatgpt/instruction.md) in Project Instructions.

A checkout without the authorized MDCRYPT key can validate registry structure and guide links, but the protected guide content test is explicitly skipped until a decrypted checkout is available. Do not decrypt or publish protected content for CI.

Repository validation does not prove that a client auto-loads AGENTS.md.
Open a fresh session in each target, ask which registry source and commands
are available without naming them, then run /use on a read-only skill and
/handoff on a synthetic task. Verify path/source, Markdown file receipt or
explicit fallback, and absence of unauthorized writes. Test /log only using
an approved synthetic Issue destination. Verify that Microsoft Copilot reports
/log blocked. Record actual results separately; never claim a live test
passed based on static checks.
