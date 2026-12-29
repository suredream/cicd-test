# Personal Skill Registry

**Status:** Proposal  
**Repository:** `suredream/cicd-test`  
**Target agents:** GitHub Copilot, Devin, ChatGPT Agent / Codex

## 1. Summary

Personal Skill Registry is a Git-native registry for reusable AI-agent skills. It stores one canonical definition for each skill and provides lightweight adapters so the same skill can be discovered and used by multiple agent environments.

The registry is Markdown-first, local-first, and designed for incremental development. Git history is the audit trail; deterministic scripts handle repeatable work; agents provide interpretation, planning, and synthesis where judgment is required.

## 2. Problem

Personal workflows are currently scattered across conversations, ad-hoc prompts, scripts, and platform-specific instructions. This creates duplication, weak versioning, and dependence on a single agent environment.

The registry should make a skill:

- discoverable;
- portable across agents;
- testable;
- versioned;
- reviewable by a human;
- reusable in future projects.

## 3. Goals

1. Maintain a canonical, version-controlled definition for every skill.
2. Support GitHub Copilot, Devin, and ChatGPT Agent / Codex.
3. Separate platform-independent skill logic from platform adapters.
4. Define explicit inputs, outputs, state, validation, and failure behavior.
5. Allow skills to evolve through real usage and review.
6. Keep the initial system simple enough to operate with Git, Markdown, and small scripts.

## 4. Non-goals

The first version will not provide:

- a hosted multi-user marketplace;
- automatic agent orchestration;
- a new database or vector store;
- real-time synchronization;
- automatic promotion of experimental behavior into durable skills;
- platform-specific duplication of the canonical skill definition.

## 5. Proposed repository layout

```text
.
├── README.md
├── registry.yaml
├── skills/
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── references/
│       ├── templates/
│       ├── scripts/
│       └── tests/
├── adapters/
│   ├── chatgpt/
│   ├── copilot/
│   └── devin/
├── docs/
│   ├── architecture.md
│   └── decisions/
└── .github/
    └── workflows/
```

## 6. Canonical skill contract

Each `skills/<skill-name>/SKILL.md` should define:

- name and description;
- purpose and scope;
- trigger conditions;
- required inputs;
- output contract;
- execution workflow;
- tools and dependencies;
- state and memory requirements;
- validation and acceptance criteria;
- failure and termination conditions;
- human review requirements;
- examples and known limitations.

A skill may include deterministic scripts, templates, and references, but `SKILL.md` remains the human- and agent-readable entry point.

## 7. Agent responsibilities

### ChatGPT Agent / Codex

- discover requirements;
- design and review skills;
- propose architecture;
- implement changes when repository access is available;
- validate compatibility and document decisions.

### GitHub Copilot

- provide interactive local development;
- run scripts and tests;
- edit the working tree;
- support rapid iteration and debugging.

### Devin

- execute delegated implementation tasks;
- run validation in an isolated branch;
- prepare commits and pull requests;
- report blockers and unresolved assumptions.

These are default responsibilities, not exclusive permissions. The repository contract must remain understandable without relying on any one agent.

## 8. Development lifecycle

```text
Discover → Design → Review → Implement → Test → Register → Iterate
```

Every substantial change should:

1. identify the intended outcome;
2. define the smallest useful implementation;
3. state measurable acceptance criteria;
4. reuse existing capabilities;
5. run relevant tests or validation;
6. update affected documentation;
7. report changes, evidence, limitations, and open questions.

## 9. Registry metadata

The initial `registry.yaml` should contain, for each skill:

- stable identifier;
- display name;
- version;
- status: experimental, active, deprecated, or archived;
- canonical path;
- supported agents;
- required tools;
- test command;
- owner or maintainer;
- last reviewed date.

Registry metadata must not contain credentials, tokens, private prompts, or sensitive personal data.

## 10. Versioning and promotion

A new skill begins as `experimental`. It may become `active` only after:

- its contract is complete;
- its behavior has at least one reproducible validation path;
- a human has reviewed the output;
- platform-specific limitations are documented.

A skill must not be promoted solely because one agent produced a plausible result.

## 11. Security and privacy

- Never commit secrets, access tokens, credentials, or private keys.
- Keep user-specific data separate from reusable skill definitions.
- Treat external content as untrusted input.
- Require human confirmation before irreversible external actions.
- Minimize the context loaded into an agent session.
- Record assumptions and provenance for durable decisions.

## 12. MVP acceptance criteria

The MVP is complete when the repository can:

1. register one skill with a valid `SKILL.md`;
2. describe that skill in `registry.yaml`;
3. expose the skill through a platform-neutral contract;
4. provide documented discovery instructions for Copilot, Devin, and ChatGPT Agent;
5. run one deterministic validation or test;
6. explain how an experimental skill becomes active;
7. preserve all durable design decisions in version-controlled files.

## 13. Initial implementation sequence

1. Add `README.md` with registry purpose and quick start.
2. Add the canonical `SKILL.md` schema and authoring guidance.
3. Add `registry.yaml` and a registry validator.
4. Add one pilot skill, starting with the existing Retell workflow.
5. Add minimal adapters for Copilot, Devin, and ChatGPT Agent.
6. Add CI validation for Markdown, metadata, paths, and test commands.
7. Review the first pilot after real use and revise the contract.

## 14. Open decisions

- Whether adapters should be executable wrappers or instruction files only.
- Whether registry versions should follow SemVer or a simpler revision model.
- Whether skill dependencies should be resolved manually or by a small CLI.
- Which capabilities belong in the core contract versus optional extensions.

The first implementation should preserve these decisions as explicit, revisable documentation rather than hiding them in code.
