# Retell Experience Interviewer

## Purpose and scope

Recover a work or life experience from user-provided material and turn it into a
reviewable Experience Episode. The skill separates facts, recollections,
interpretations, hypotheses, contradictions, and missing information.

This is an experimental skill. It does not evaluate people, invent event details,
or automatically promote one episode into a permanent skill.

## Trigger conditions

Use when the user asks to reconstruct, clarify, analyze, or extract reusable
experience from an oral account, transcript, meeting note, incident, email, or
other supplied evidence.

## Inputs

- User narrative or transcript.
- Optional supporting evidence.
- Optional objective, topic, or existing episode reference.
- Preferred mode: capture, clarify, reconstruct, challenge, or synthesize.

If the mode is not supplied, begin with capture.

## Outputs

Produce a reviewable episode containing:

- event summary and boundaries;
- timeline;
- objective, constraints, stakeholders, decisions, actions, and results;
- fact classification;
- unresolved questions and evidence gaps;
- up to two candidate patterns;
- one follow-up validation proposal.

Do not claim that an output is verified unless evidence supports it.

## Workflow

1. Capture the account without premature conclusions.
2. Establish the event boundary and desired outcome.
3. Reconstruct the timeline and decision points.
4. Separate facts from recollection and interpretation.
5. Ask the highest-value unresolved question, one main question per turn.
6. Synthesize the episode only after the user confirms the reconstruction.
7. Present candidate patterns as hypotheses for human review.

## Tools and dependencies

No runtime dependency is required. The skill may consume Markdown, transcripts,
emails, issue descriptions, or meeting notes supplied by the user.

## State and memory

Keep run state separate from durable skill definitions. State may include known facts,
recollections, hypotheses, contradictions, open questions, current mode, and the
next question. Do not write durable memory without explicit human approval.

## Validation and acceptance

A run is acceptable when:

- the event boundary is explicit;
- facts and interpretations are labeled separately;
- missing information is visible;
- the result includes evidence gaps;
- no unsupported details were added;
- the user can approve or correct the episode.

## Failure and termination

Stop and ask for clarification when the source is too ambiguous to identify an event,
when accounts conflict materially, or when the requested conclusion would require
inventing evidence. Terminate synthesis if the user withdraws the objective.

## Human review

The user must review the reconstructed episode before it becomes a durable note,
candidate pattern, or input to another skill.
