# Validation Design

## Purpose and scope

Design independent, reproducible validation that tests the architecture, implementation and actual usefulness. Produce a small test-first harness plan, concrete fixtures and evidence gates. Do not confuse passing synthetic checks with production readiness or user approval.

## Trigger conditions

Use before building a walking skeleton or significant slice, when a data contract changes, or when existing evidence fails a gate. For small reversible changes, reuse existing tests and add only targeted regression cases.

## Inputs

- Required: intended outcome and original acceptance goals, proposed/current contracts and workflow, available baseline/ref.
- Optional: critique findings, existing test harness, fixture examples, real-use scenarios (sanitized), platform capability limits, performance/safety targets and known failure modes.
- Clarify which evidence must exist before feature work, which depends on implementation, and which requires actual human or platform use.

## Outputs

Return a Validation Plan using the envelope in [Engineering Workflow](../../docs/engineering-workflow.md):

- Contract/requirement-to-test traceability: stable case ID, contract/revision, setup/input, action, exact expected behavior/oracle, and evidence collection method.
- Minimal deterministic fixtures (valid, invalid and boundary), independent golden outcomes and representative failure/replay/recovery cases; separate generated volume data from hand-reviewed goldens. Mark unneeded cases as not applicable with justification.
- Gate table: criterion, prerequisite, reproducible command or manual procedure, threshold/oracle, evidence location, automated status, human sign-off status, blocker and owner.
- Walking-skeleton and slice regression plan; test data privacy, scope, known platform limitations, and a genuine real-use before/after value check.
- If explicitly asked and repository access permits, implement a dependency-light harness, run commands, record exact results and failures; otherwise provide executable examples/proposals and mark them not run.

## Workflow

1. Inspect original outcomes and baseline, then derive expected use cases and failure oracles independently before comparing with implementation. Reuse existing validators and fixtures.
2. Map core invariants to checks: contract/schema validity, identity/source-of-truth, state transitions, closure/review, errors, idempotence and recovery as relevant. Test negative behavior, not only happy paths.
3. Construct smallest useful synthetic fixture set with fixed seeds/clock when necessary and independently specified expected results. Do not calculate goldens using the same implementation under test. Add mutation/negative probes that demonstrate tests can fail.
4. Define three evidence layers: contract correctness, engineering workflow correctness, and real-use value. Choose thresholds from stated goals or propose and label them; avoid invented measurements.
5. Sequence gates: core contracts/fixtures first, skeleton e2e next, slice-specific checks at each increment, then real use. Specify stop/rework triggers and distinguish mock evidence from real platform/permission/integration evidence.
6. If implementing a harness, keep deterministic operations in scripts and reuse project tooling. Run applicable checks, record command, environment, baseline, counts and outcomes; record unavailable checks and regressions honestly.
7. Return results and unresolved issues. A passed automated check never grants human sign-off; changed contracts invalidate affected evidence until revalidated.

## Tools and dependencies

No mandatory runtime for planning. Prefer existing project test tools, deterministic scripts, schemas and local synthetic fixtures. Use external systems only when authorized and necessary; never use confidential employer/user data as committed fixtures.

## State and memory

Keep fixtures, test artifacts and reproducible evidence in the target project's designated locations; keep run state and private evidence out of canonical skill definitions. Record actual revision, environment and evidence provenance. Preserve gate sign-offs separately from automated outcomes.

## Validation and acceptance

- Core requirements are mapped to named cases with concrete expected results; at least one happy path and an independent meaningful negative case exist.
- Gates contain measurable criteria and reproducible procedures; unattended automated status and human review are independent.
- A real-use outcome and measurement plan are present; mock tests cannot certify platform portability, integration or productivity.
- If execution occurred, report actual commands and results; otherwise mark `not-run`/`blocked`, not `pass`.
- Use scenario C in the workflow guide for a manual behavior trial; structural registry validation alone does not establish this skill's behavior.

## Failure and termination

If contracts are contradictory or an oracle is undefined, block the affected gate and hand the issue back to design. If tools, data or permissions are missing, record the limitation and propose the smallest feasible alternative without overstating coverage. Stop at a reviewable plan/evidence report or cancellation; no production feature implementation unless separately authorized.

## Human review

Human approval is required for coverage sufficiency, threshold decisions, risk acceptance and gate progression; sign-off must name the reviewed revision/evidence. Never waive a failed check without a documented, authorized decision.
