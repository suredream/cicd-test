# Personal Skill Registry

A Git-native registry of reusable AI-agent skills for GitHub Copilot, Devin, and ChatGPT Agent / Codex.

## MVP

This repository currently provides:

- a canonical `SKILL.md` contract;
- a machine-readable registry;
- an experimental Retell interviewer skill;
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
