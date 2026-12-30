# Engineering Retro

## Purpose and scope

Convert an actual engineering episode into a small set of evidence-backed improvements and reusable candidate assets. Evaluate architecture decisions, agent handoffs, validation, delivery tradeoffs and real-use value. Do not turn every experience into a new skill or expand the system without evidence.

## Trigger conditions

Use after a milestone, completed or abandoned project, significant rework or real-use trial. Timebox a normal review to a short session; use `retell-interviewer` first if the episode or evidence is too unclear to reconstruct.

## Inputs

- Required: episode/project boundary, intended outcome, actions/decisions and observed results (unknowns allowed).
- Optional: source refs, specs/ADRs, test records, PRs, handoff records, time/rework estimates, user feedback and earlier retro candidates.
- If evaluating a previously proposed pattern, include the earlier hypothesis and comparable evidence; never assume historical claims are current.

## Outputs

Return a Retro Report using the envelope in [Engineering Workflow](../../docs/engineering-workflow.md):

- Intended versus actual outcome; succinct evidence-backed timeline of key decisions, actions, reversals and consequences.
- Keep / change / stop: specific practices, what evidence supports them, the cost/tradeoff and uncertainty.
- Metrics table (actual, estimated, not measured, or not applicable with provenance): time to first usable closure, major post-implementation contract changes, handoff rework, actual repeat use, assets actually reused. Separate output count from value.
- At most two candidate lessons/patterns: trigger, action, expected benefit, boundary/counterexample, evidence and next validation. Classify as project-specific decision, reusable standard/pattern, or potential skill; prefer editing existing assets over adding new ones.
- At most three prioritized next actions with owner, observable exit and when to revisit, including stop/defer if warranted. Provide links to supporting evidence and a human decision request.

## Workflow

1. Establish episode boundary, intended outcome and supporting evidence. Separate confirmed facts, recollections, interpretations, hypotheses and unknowns; if essential facts are missing, use Retell or ask a focused question.
2. Compare planned versus actual closure and real use. Examine rework, late decisions, contract drift, gate misses, handoff quality, delayed feedback, complexity and opportunity cost without blaming people.
3. Identify what should be retained, changed or stopped. Examine alternative explanations and avoid hindsight bias; do not infer causality solely from a single successful episode.
4. Review the economics of refactoring and building: distinguish structural issues from local preferences; consider using existing capabilities or abandoning low-value work.
5. Extract only actionable candidates with explicit scope and a counterexample or constraint. Compare against existing standards/skills, and propose a second real-use trial or other verification before generalization.
6. Select the smallest useful actions. Present proposed durable updates as diffs/targets, not automatic writes, and ask for approval. Stop once the user can act; do not create a new automation layer just to run retros.

## Tools and dependencies

No runtime dependency. Read supplied records and relevant repository evidence; use deterministic arithmetic/log analysis if actual data is available. `retell-interviewer` is an optional upstream skill, not required. Do not request unrelated or confidential information.

## State and memory

Keep episode evidence, private data, metrics and review decisions in the authorized target workspace; do not store them in this registry. Candidate patterns remain hypotheses until reviewed and validated. Never automatically update durable memory, canonical skills or standards after one episode.

## Validation and acceptance

- Actual outcome and evidence gaps are visible; no fabricated timings, counts, reuse or causality.
- Each keep/change/stop item is connected to a concrete decision or observation and an actionable consequence.
- Candidate lessons have a scope, boundary and validation plan; no more than two candidates or three next actions.
- Value is measured from actual use or labeled unknown; test passes and generated artifacts alone do not establish value.
- Use scenario D in the workflow guide; output should identify an unverified generalization and propose a second trial rather than promote it.

## Failure and termination

When the episode cannot be reconstructed, ask the highest-value question or return an explicit evidence gap. If evidence is too weak to generalize, deliver only project-specific observations and a validation proposal. End with reviewable actions or user cancellation; do not prolong discussion solely to generate more lessons.

## Human review

The human approves the episode, lessons, intended actions and any durable promotion. A single run can propose but never automatically activate a skill, save private data or change canonical standards. Treat the user's choice to stop a project as a valid outcome.
