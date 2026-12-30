# Architecture Design

## Purpose and scope

Turn a problem into the smallest viable, reviewable architecture and a staged delivery proposal. Prioritize high-impact, hard-to-reverse decisions, data contracts, an end-to-end workflow and measurable value. Do not implement features, choose unnecessary infrastructure, or automate orchestration by default.

## Trigger conditions

Use for a new project, a significant architecture change, or a structural problem found during delivery. For a small reversible change, prefer a short decision note or normal implementation instead.

## Inputs

- Required: problem, intended user/outcome, and known constraints (or mark missing).
- If an existing project: repository/ref, applicable AGENTS.md, canonical specs, current implementation/tests, and relevant prior decisions. Inspect the current baseline; distinguish source evidence from user recollection.
- Optional: sample inputs, expected outputs, existing standards/patterns, cost/time budget, platform constraints, and prior review or validation findings.

## Outputs

Return a Design Proposal using the envelope in [Engineering Workflow](../../docs/engineering-workflow.md), with:

- Problem, value hypothesis, non-goals, existing capabilities to reuse, and explicit assumptions/unknowns.
- Smallest domain model: identity, ownership, lifecycle, relationships and invariants; justify each new entity by independent identity, behavior or lifecycle.
- Data and interface contracts: representative valid/invalid examples, required fields, revisions, compatibility, persistence authority and error semantics. Use schema when useful, not as ceremony.
- One end-to-end use case with input, state transitions, outcome, review, failure/retry and recovery; identify side effects and approval boundaries.
- High-impact decisions (ADR: context, alternatives including doing nothing, decision/proposal, consequences); list what can be deferred and why.
- A minimal walking skeleton, then ranked vertical slices with demonstrable exits, dependencies, rollback/rework triggers and candidate acceptance criteria.
- Open questions, proposed next step and explicit review request; handoff to `architecture-critic` or `validation-design`.

## Workflow

1. Inspect the baseline and existing standards; if unavailable, state limits and avoid presenting a speculative design as compatible.
2. Clarify the intended outcome, scope and success measure. Ask the highest-value blocking question rather than inventing requirements.
3. Compare reuse, no-build, and smallest-build options. Remove entities, transitions, services and dependencies without demonstrated value.
4. Model authoritative data, identity, state machine and closure before UI or implementation detail. Test the paper design against a happy path and at least one meaningful failure.
5. Rank decisions by impact and reversibility. Resolve costly ambiguities or explicitly mark blockers; defer low-impact choices.
6. Define a minimal end-to-end skeleton that can test the riskiest assumption early. Plan feature slices only after the core contracts; do not defer real feedback until all design is complete.
7. Specify candidate gates, representative examples and a real-use success criterion. Request independent critique and validation; revise contracts, plans and tests together when decisions change.
8. Stop at a reviewable proposal; do not silently approve it or authorize implementation.

## Tools and dependencies

No mandatory runtime. Read relevant Markdown, repository history, code and tests using available Git/file tools. Use deterministic schema/contract tooling only where it already exists or is justified. The workflow guide is the handoff convention, not an execution dependency.

## State and memory

Keep proposal/run state outside this canonical skill. Record source revisions, assumptions, open decisions and artifacts. Put approved architecture decisions in the target project's canonical docs; do not write durable memory, overwrite approved specs or commit sensitive material without authorization.

## Validation and acceptance

- A user outcome, non-goals and at least one measurable real-use criterion are explicit.
- Each new domain entity is justified; data authority, lifecycle and compatibility are clear.
- A representative valid and invalid scenario exercise the core contract; closure, failure and review are accounted for.
- The walking skeleton reaches an observable outcome; slices are vertical and reviewable, not disconnected layers.
- Blocking unknowns are visible; no unsupported implementation or approval claim; the handoff identifies its baseline and next reviewer.
- For evaluation, use scenario A in the workflow guide; do not count a syntactically valid proposal as product proof.

## Failure and termination

If the desired outcome or source baseline cannot be established, return a blocked/conditional proposal with the minimum clarifications needed. If an irreconcilable contract is found, stop slice planning until a human resolves it. End after delivering the proposal and handoff, or when the user cancels. Avoid repeated redesign without new evidence.

## Human review

Human review is required for scope, high-impact ADRs, breaking changes, gate thresholds and readiness to implement. The agent may recommend, never self-approve. Explicitly distinguish confirmed decisions, proposals and unresolved issues.
