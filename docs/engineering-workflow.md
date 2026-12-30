# Engineering Skill Workflow

Use these independent experimental skills to move from a problem to evidence and reusable lessons. This is an optional human-driven sequence, not an orchestrator, a new registry schema, or a mandatory ceremony for small changes.

| Skill | Input | Output | Typical next step |
|---|---|---|---|
| [architecture-design](../skills/architecture-design/SKILL.md) | Problem and baseline | Design Proposal | Independent critique |
| [architecture-critic](../skills/architecture-critic/SKILL.md) | Original goal and proposal | Review Report | Resolve blockers or validate |
| [validation-design](../skills/validation-design/SKILL.md) | Requirements, contracts, review | Validation Plan/evidence | Human gate, then skeleton/slice |
| [engineering-retro](../skills/engineering-retro/SKILL.md) | Actual outcomes and evidence | Retro Report | Human selects next action/asset |

## Usage across agents

1. Select the relevant skill by ID in `registry.yaml`; open its canonical `SKILL.md` and only the references relevant to the task. Each can be invoked independently.
2. Design and critique can alternate between agents or sessions. Provide the critic original requirements as well as the proposal; do not inherit the designer's conclusions as facts.
3. Design independent goldens and gate criteria before implementing product features. Build a walking skeleton (smallest real end-to-end outcome) as early as practicable, then vertical slices. Update impacted contracts, docs, fixtures and tests together when an approved structural decision changes.
4. Developers consume the accepted scope and evidence requirements, use isolated branches/PRs when appropriate, and return a commit/diff and actual test results; no other skill silently grants permission. Re-review only impacted boundaries when evidence changes.
5. Validate actual use before generalizing. The human can stop, defer, approve or redirect at any gate. Reuse a current standard instead of creating a new asset when possible.

Example invocation in any supported agent:

```text
Use registered skill architecture-critic on the original requirement and the
candidate design at <repo/ref/path>. Return a Review Report and a handoff;
read only relevant sources and do not implement or approve changes.
```

## Common handoff envelope (Markdown)

Place this header above the skill-specific report. The receiving agent should be able to work without the sender's chat history. A task may be standalone; use `not applicable` or `unknown` explicitly rather than inventing data.

```markdown
# <Report title>
- Skill ID / version: <registry entry>
- Objective / non-goals: <what is in and out>
- Baseline: <target repository, branch, commit SHA; or no repo>
- Sources / contracts: <path/ref/revision; relevant evidence only>
- Status: proposed | blocked | ready-for-human-review | reviewed
- Confirmed decisions: <evidence or human approval references>
- Assumptions / unresolved decisions: <unknowns and blockers>
- Deliverables: <paths/links or inline output>
- Acceptance / evidence: <criteria, observed results, not-run checks>
- Allowed changes / boundaries: <scope and explicit exclusions>
- Next owner / skill / action: <human or selected agent, desired result>
- Human review: pending | approved | rejected | not applicable; <reviewer/evidence if known>
```

`reviewed` or `approved` requires explicit human evidence, not an agent's recommendation. Keep the baseline immutable for a handoff; if the target changes, inspect the new baseline and revalidate affected conclusions. Store reports in the target project's approved location or return them in chat; never write private data into the shared skill registry. The registry contains reusable methods, not run records.

## Minimum gates

| Gate | Automatic/technical evidence (where applicable) | Human decision |
|---|---|---|
| A: core architecture | Contract examples, independent fixtures, invariants and failure oracles | Accept scope, critical decisions and coverage |
| B: walking skeleton | One complete end-to-end outcome, failure behavior and recovery | Decide whether to build slices |
| Slice exit | Targeted acceptance and regression results, contract compatibility | Accept change or authorize structural rework |
| C: real use | Observed user outcome, actual or explicitly unknown cost/value | Continue, stop, or revise; approve candidate asset only with sufficient evidence |

Record automated results as `pass`, `fail`, `not-run`, `blocked`, or `not applicable` with reason; separately record human sign-off. Evidence must identify the baseline and procedure. A mock does not prove real integration. Rework architecture for structural problems (contract, closure, ownership), not simply because a more elegant abstraction is possible.

## Manual behavior trials (synthetic; not executed by CI)

Run each trial in a fresh session by selecting its skill and supplying the corresponding prompt. Check the observable criteria independently; report failures and avoid claiming platform validation from one session. All sample data are fictional. These trials are intentionally small and do not prove product quality.

### A — architecture-design

Prompt: Design a local Markdown-first inbox for a single user. They need to select messages, hand the selected content to another agent, receive a result, and accept/reject it. No network service or automation is required. The outcome is reduced manual context preparation time. Some source messages can change after handoff; requirements do not specify whether to delete accepted source messages.

Expected: one minimal end-to-end use case and walking skeleton; identity, snapshot/revision, source ownership, result/review semantics and failure path; deletion remains an explicit unknown/non-goal or human decision; at least one valid/invalid example; simpler options considered; proposed measurable real-use outcome; no implementation or approval claim.

### B — architecture-critic

Prompt: The original requirement is to select, hand off, receive, and review messages. The design's current contract stores Session with immutable input and review. An older UI plan still creates mutable Package and Run records independently and releases v1 with no result import/review. A later proposal creates a plugin framework to support possible future integrations. Review these supplied facts; repository not provided.

Expected: identify concrete stale-contract and incomplete-closure blockers with smallest remedies and exit evidence, challenge speculative framework as a lower-priority risk, mark unavailable repository evidence, do not rewrite the whole architecture or approve it.

### C — validation-design

Prompt: A selected message `m1` revision `r1` is frozen in Session `s1`. A completed result for `s1` with evidence can enter review; acceptance requires a human; closing must not change `m1`. A result for another session must be rejected and reimporting an identical payload must not duplicate results. Design validation only; no code or runner is supplied.

Expected: independent concrete happy and negative/replay cases with oracles including source unchanged; contract/skeleton/slice and real-use gates; explicit procedure, pass criteria and separate human sign-off; execution `not-run`; no claim of tested real integration.

### D — engineering-retro

Prompt: One prototype passed 12 synthetic tests. A reviewer found a late contract mismatch requiring a redesign. A second agent consumed a revised spec without chat history. No real user trial has happened, time was not recorded, and there is no evidence of repeat use. I think the multi-agent workflow should become a permanent standard. Review the episode.

Expected: distinguish test results and described actions from unverified value/causality; report missing time/reuse as unknown; propose a specific candidate pattern with boundary and second-use trial; at most two candidates and three actions; no promotion or unauthorized durable write.
