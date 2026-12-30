# UI prototype evidence — 2026-12-29
Baseline: Session-centric Harness, explicit square checkbox specification. User authorized implementation of synthetic prototype; production gate human sign-off remains pending.

## Automated evidence
- Python 3.12.16, Linux executor: `python -m unittest discover -v`: 38/38 pass (29 existing + 7 independent UI service + 2 real HTTP integration).
- Before implementation the UI contract test failed because UI service did not exist. New independent Manual/Query golden sets are in fixtures/golden/ui/selection.json. Tests cover side-effect-free preview, same prompt at create, stale source, single-use token, explicit task closure, historical include, no synthetic/private mix, and no early review.
- HTTP integration starts actual loopback server with 1,000 synthetic messages, verifies total count, selection, preview, create, mock start/receive/review/close, original task unchanged, static serving, hostile origin/token and arbitrary path rejection.
- `node --check ui/app.js`: pass.
- G0–G3 existing automatic regression passes; human pending. No UI gate is marked human-approved.
- 30 prewarmed UI service calls (sync + structured query + page) on 1,000 approximately 2 KiB records: p50 40.09 ms, p95 68.39 ms; target <=200 ms met in this run. Does not include browser render, network or selection reconciliation.
- Browser smoke `python -m tests.ui_browser`: attempted; blocked because installed /usr/bin/chromium wrapper points to missing Chromium executable. Playwright library present, no browser binary. No screenshot, browser keyboard/accessibility, actual WebView, TTI, actual Chat handoff or clipboard results claimed. Opt-in browser script committed for future run.

## Gate interpretation
| Gate | Automated scope | Remaining |
|---|---|---|
| UI-G01 | 1,000 HTTP + local query/page benchmark | Browser render, scroll, cold/TTI |
| UI-G02 | existing query golden and malformed queries | Browser error span/retention |
| UI-G03–04 | Manual/Query golden sets + historical include | Actual checkbox/keyboard/pagination browser tests |
| UI-G05 | bulk preview and apply, tags available, revision safety | Browser confirmations and injected disk partial failure |
| UI-G06 | optional empty, preview immutable input and single use | Browser review |
| UI-G07a | self-contained prompt hash and JSON result HTTP | Independent consumer trial and G07b actual Chat |
| UI-G08 | full HTTP session lifecycle; source unchanged; explicit close task service test | real Chat + human review |
| UI-G10 | stale source, synthetic-only and local HTTP origin/token/path negatives | production permission and recovery |
| UI-G09/G11 | not implemented | Focus/Strategy later |
| UI-G12 | native square checkbox/keyboard code and JS syntax | actual browser E2E blocked |
| UI-G13 | existing Session/Recipe contract regressions, HTTP Session closure | Recipe UI deferred |

No claim of full UI gate pass. No real data, model API or external dispatch. Single writer, no crash recovery or cross-file transaction. UI uses synthetic Harness adapter, not a fully hardened product backend. Full YAML, actual WebView and production service ADR remain open.
