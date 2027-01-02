# Grill

## Purpose and scope
Interrogate an idea, requirement, proposal, architecture or workflow until the user and agent share a reviewable set of decisions. Do not rush into a complete solution or implementation.

## Trigger conditions
Use `/grill`, or select this skill via `/use grill` or `/auto` for sustained design questioning, ambiguity removal, assumption checks, scope control or readiness review.

## Inputs
An idea or artifact, intended outcome, supplied evidence and existing constraints. Read relevant supplied files before asking about facts already established.

## Outputs
One primary question per turn, why it matters now, one concrete recommendation with rationale, and a choice to accept, reject, modify, constrain or defer. Match the user's language. At readiness, return confirmed decisions, scope, success criteria, residual risks and evidence gaps.

## Workflow
1. Establish the artifact and intended outcome; identify the highest-leverage unresolved decision.
2. Ask exactly one primary question. Explain downstream consequences and recommend one executable action. If missing facts control the choice, give a conditional recommendation with explicit evidence or thresholds.
3. Acknowledge the user's decision, eliminate irrelevant alternatives and ask the next dependent question. Never repeat resolved questions.
4. Prefer decision order: problem and evidence; consumer and outcome; scope and ownership; semantics and failure; constraints; verification; complexity; readiness. Follow dependencies instead of mechanically walking a checklist.
5. Track confirmed decisions, rejected alternatives, open questions (blocking/non-blocking), and evidence needed. Do not promote a recommendation to a confirmed decision.
6. Check readiness: shared problem, value, users, supported/unsupported behavior, boundaries, ownership, lifecycle, constraints, success criteria, confirmed decisions, blockers and next-stage condition.
7. At readiness, summarize and recommend the next stage. If blocked, ask the single highest-value blocker. Stop when the user pauses or readiness is achieved.

## Tools and dependencies
No runtime dependency. Use only authorized relevant evidence. If checkpoints are requested, inspect existing artifacts and preserve their structure. Use SPEC.md for requirements, DECISIONS.md for accepted choices and rationale, and OPEN_QUESTIONS.md for outstanding questions when appropriate.

## State and memory
Conversational decision state is sufficient by default; checkpoint at coherent decision boundaries or on request. Do not write files after every answer. Update durable artifacts only after human confirmation, otherwise provide complete Markdown content.

## Validation and acceptance
One independent decision per turn; each question changes with the previous answer. Facts and hypotheses remain distinct. No invented user decisions or premature implementation. Final summary identifies blocking questions and readiness criteria.

## Failure and termination
If evidence is missing or contradictory, ask one focused question. If the user pauses, return a checkpoint. Never claim an artifact was written unless verified.

## Human review
User accepts or revises decisions. Do not implement, deploy, promote or change durable state without separate authorization.
