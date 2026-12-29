# Validation gates
Gates have two independent dimensions: automated evidence and human sign-off.
A passing test is never an approval. All gates start unsigned. No production implementation is authorized by this harness alone.

| Gate | Automatic evidence | Human decision |
|---|---|---|
| G0 | Message/Session workflow contracts load, known valid/invalid fixtures checked | Review contract completeness, Closure Contract and state machine |
| G1 | Independent golden cases, deterministic fixtures, negative tests and mutation probes | Review coverage, test-data realism and intended scope |
| G2 | Index sync/rebuild, query/selection, batch processing and snapshot tests | Review limitations before building product components |
| G3 | Full mock selection → Session → start → receive → review → close → asset; failure/replay, task independence, Recipe reuse | Review acceptance criteria and real asset semantics |
| G4 | Isolated Session full-text input and mock consumer test only | Actual isolated Chat trial required; mock is not portability proof |
| G5 | Explicit reuse/feedback ledger and simulated evaluation only | Second real task and measured improvement required |
| G6 | Supervisor diagnostics only | Real policy, permissions, idempotent dispatch, budgets and failure injection pending |

Human approval recorded in runtime only (gate, reviewer, evidence digest, decision); it is scoped to the current automated evidence and never approves production functionality that was not tested. G4–G6 are incomplete by design. No real automation or connectors.
