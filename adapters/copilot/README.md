# GitHub Copilot adapter

Copilot should discover skills from `registry.yaml`, open the registered
`SKILL.md`, and use repository scripts for deterministic validation.

Suggested local check:

```bash
python3 scripts/validate_registry.py
```

Keep platform-specific prompts here; do not duplicate the canonical skill logic.
