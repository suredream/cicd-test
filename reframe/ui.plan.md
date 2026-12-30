# Reframe — UI Review & Implementation Plan

- Version: 0.1.0 (proposed, for human review)
- Date: 2026-12-29
- Baseline: `feature/reframe-harness` commit `2665f35`; [spec.md](spec.md) v0.2, [plan.md](plan.md), [Harness README](README.md), [workflow contract](contracts/workflow-v1.json) schema_version=2
- Input: user-supplied UI Specification v0.1.0 (18 sections, supplied in conversation; not yet a canonical repository file)
- Scope: review, normalized requirements, delivery plan and tests. No UI implementation, dependency installation, or gate approval in this change.

## 1. Review conclusion

Accept the UI direction: Message-first, keyboard-first, local-first, high-density, with explicit rejection of low-value opportunities and an optional resource composer. Do not implement the supplied specification verbatim: the UI text predates the approved Session-centric architecture and assumes backend capabilities that are not yet validated.

| ID | Finding | Severity | Proposed resolution / exit evidence |
|---|---|---|---|
| R01 | §2, §7, §10, §13 and §17 expose Packages and execution entities. Current contract has Session, not Package/Run/Result entities. | Blocking | Replace Packages navigation with Sessions. Composer creates prepared Session; Session owns Input/Result/Review. Export is a representation of frozen input, never a new object. |
| R02 | §5 Manual Selection default conflicts with current Harness `select`, which selects all query matches. | Blocking | Add explicit manual/query mode to selection contract, preserve legacy CLI behavior; search never implicitly selects. Independent golden tests for both modes. |
| R03 | §17 places Result Import and history after P0. UI without Receive/Review cannot validate core workflow or learning. | Blocking | Minimal Sessions list/detail + manual Receive/Review/Close in first usable vertical slice (P0b). Full history filters, Recipe editor later. |
| R04 | Message Running/Review and Session Running/Review appear to mean same thing. | High | Distinct status displays; Session closure must never auto-close input Message. Explicit per-Message closure action validates contract and revision. |
| R05 | §7 mixes Copy, Save Package, Dispatch and Save Recipe. | High | Preview is side-effect-free; Create Session freezes input once; Copy/Export operate on saved Session; explicit Start records actual user-reported handoff. Save Recipe only from accepted closed Session per existing contract. Real Dispatch deferred. |
| R06 | UI suggests capabilities absent from Harness: free-text result parsing, tag bulk, complete YAML, multi-resource connector, Focus, edit/capture, pagination, permissions, crash recovery. | High | Gap tasks below; unavailable controls omitted or disabled with reason. Synthetic UI does not certify production safety. Structured JSON import initially. |
| R07 | Ranking/Strategy present without calibrated scoring. | High | Explicit opportunity rejection reason and priority override now; Strategy as versioned external Memory later. Never infer value from clicks or treat frequency as quality. |
| R08 | Keyboard shortcuts and destructive bulk actions may act on wrong scope/focus. | High | Distinct active row, checked IDs, Focus, read/edit modes, preview and per-item result. No global single-letter shortcuts; Ctrl/Cmd+A explicit current-page scope. |
| R09 | UI-G07 real isolated Chat and UI-G11 Strategy traceability cannot be proven by mocked UI tests. | High | Split synthetic contract check from real-world/manual gate; no automatic sign-off. |
| R10 | Current Harness is a synthetic, single-writer reference simulator with JSON frontmatter; not a production service. | Blocking | Reuse deterministic contracts/tests and isolate adapter behind an application-service boundary; never make browser write Markdown or SQLite directly. Sign off G0–G3 before product feature implementation. |
| R11 | Output/asset/reuse metrics could inflate actual value. | Medium | Report only reviewed session outcomes, explicitly approved asset refs and actual observed reuse. Unknown duration/value counts remain Unknown; audit drill-down. |
| R12 | Detail, Query Builder, many sidebar pages and global timer risk unnecessary UI complexity. | Medium | Deliver keyboard-friendly text query and list first. Progressive disclosure, no placeholder dashboards; defer Builder, full Memory/Skills management and Retro until use demonstrates need. |

## 2. Normalized UI design decisions (proposal for approval)

### 2.1 Navigation and ownership
- Primary: **Messages** (default), **Sessions**, **Memory**, **Skills**, **Recipes**, **Retro**, **Settings**. Hide not-yet-implemented pages; no Packages/Run/Results standalone page.
- Messages: query, high-density row, contextual detail and selection toolbar. Status/attention independent. Show priority, type, goal/tag, status, updated time; show focused/selected independently (text/icon + color).
- Composer is a temporary draft opened from nonempty selection. Objective required; resources optional and initially empty unless explicitly inherited from Recipe. Actual saved Session has immutable input and mutable lifecycle metadata.
- Sessions: list by state/outcome, detail tabs Input / Result / Review. Surface not_returned, cancelled, partial/failed/rejected, no imaginary completion. Copy Prompt and Export use immutable input. Context mode Full initially; Reference/Compact unavailable until their contracts pass.
- Asset remains explicit external reference after accepted review; optional result Message stores concise summary and source pointer. No separate Asset content store; expose via Session and Retro drill-down.
- Strategy is a Durable Memory type—not separate management entity. Opportunity rejection is explicit drop/dismiss action with reason, no deletion of raw Message; differentiate ordinary unselection, dismissal, consumption and task close. Never auto-create tasks from every signal.

### 2.2 Selection model and concurrency
Let `Q` be current authorized matches within explicit scope, `I` manual includes, `E` manual excludes.

| Mode | Selected IDs | Initial state |
|---|---|---|
| manual | I minus E | Empty; query edits never implicitly add IDs |
| query | (Q union I) minus E | Enter only with explicit Select All Matches and shown count |

- **Multi-selection visual contract:** use native square checkboxes (unchecked/checked; indeterminate only for group/header), never radio buttons or circular single-choice controls for Message rows. A checked Message remains normally readable: no strikethrough, dimming, completion styling or status change. Clicking a title expands/selects the active row for reading only; the checkbox and Space on the focused list row toggle membership independently. Status (Done/Dropped), active-row focus and checked selection must visibly differ. Show a checked count and explicit bulk actions; clicking one checkbox must not clear another.
- Check toggles override; E wins. Manual-only deselect removes I; query-matched deselect adds E. In both modes cross-page and query changes preserve explicit overrides. Show live count/change notice in Query mode; invalid query leaves last valid results and selection untouched. Include historical message through all-scope add dialog without state change; permission rules still win.
- Ctrl/Cmd+A in focused list selects current visible page explicitly; separate Select All Matches control shows total scope/count. Do not override editor/browser selection outside list. Clear resets mode/overrides/recipe linkage only after lightweight clear action. Changing mode must be explicit and show count delta.
- Query and Selection remain independent; active row and selection are independent. In Manual mode browse/reorder/filter cannot change checked items. At Composer entry freeze IDs and hashes; if sources or selection alter, show conflicts and explicit refresh/recompile, never silently substitute.
- Add selection draft ID/revision to service API. One active draft per tab/IDE client in UI with explicit save/load; no race through Harness global selection.json. Initially reject concurrent writer with clear conflict; no collaboration framework. After preview capture exact ID/revision set; confirm uses same set, not a re-evaluated query.

### 2.3 Session handoff and review lifecycle
| UI action | Service behavior |
|---|---|
| Open Composer / Preview | Validate selected IDs/hashes and optional resources; compute preview only, no saved record |
| Create Session | Require fresh preview + explicit objective; freeze snapshot; prepared |
| Copy Prompt / Export | Read saved prompt; copy failure offers file/text fallback; never mark running |
| Start / Confirm Handoff | Human confirms actual start; record manual execution mode, running (not automated execution) |
| Import Result | Validate JSON, session_id, source IDs, duplicate/conflicting payload; review; file/text preview |
| Review | Explicit accept/reject with reviewer and evidence; accept requires completed + evidence; partial/failed reject |
| Close Session | Reviewed closes accepted/rejected; prepared cancelled or running not_returned needs reason; no source mutation |
| Confirm Message Closure | Separate explicit task ID, accepted Session, frozen source revision and all acceptance checks; no automatic closure |
| Publish Result / Register Asset | Optional, explicit after accepted review; asset ref and provenance; idempotent |
| Retry / Compare | New linked Session with parent_session_id; in-place retries deferred |
| Save Recipe | Accepted closed Session only; versioned reusable preferences, no actual result; load builds new editable selection |

### 2.4 Accessibility and keyboard
Tab order follows reading order, visible focus and semantic buttons/checkboxes; row labels, status text, aria-live count/errors; dialog traps focus, Escape restores previous focus. Use list/table semantics consistently; high-density rows 40–56px, 13–14px body as starting point; text wraps/truncates with accessible full title. Light/dark themes. Only non-destructive key bindings first; D opens preview with reason, not immediate deletion. B/F/C/R only when list has focus; no hotkey when typing, modal open or IME composing. Focus F deferred until timer contract. Reserve one shortcut/help surface, no fake controls.

## 3. Proposed technical design & boundaries

### 3.1 Stack ADR (not approved/implemented)
Recommend Python local application service + same-origin vanilla HTML/CSS/JS (or minimal typed JS module); no React, orchestration, LLM SDK or database dependency beyond SQLite initially. For a rapid synthetic prototype use simple standard-library HTTP server only if safely bound to loopback with explicit origin/CSRF/path safeguards. For durable backend prefer FastAPI or equivalent thin validated local API if enterprise-approved dependencies are available; decide in ADR after testing the actual VS Code Browser WebView/local-port and interpreter permissions. Do not imply stdlib prototype is a production secure service. Browser transport is replaceable; command-line and GUI invoke identical business service functions, not shell calls or duplicated query parsers.
- Canonical Markdown workspace, explicit root, disposable SQLite. UI is never file authority. Service exposes safe logical IDs, not arbitrary paths; root isolation, revision/hashes, serialized writes, accurate partial failures, secret classification and authorized export.
- Backend boundary: domain contracts, pure parser/evaluator, repository, application service (preview/apply/snapshot), API transport. Harness remains an independent synthetic reference and fixture generator—do not simply expose `Sandbox` methods as a production API. Extract/reuse verified pure functions when tests protect semantics; production storage/service receives its own tests and adapters. No direct shell interpolation, arbitrary SQL or arbitrary Markdown HTML execution. Sanitize/escape Markdown; disable remote asset fetch by default. Loopback only, same-origin write checks, no wildcard CORS, CSRF protection; test forbidden origin, path traversal, stale revision.
- No real employer data, credentials, MCP, external AI dispatch. Synthetic-only until approved platform/data controls. No filesystem writes from browser; clipboard is plain-text authorized prompt following explicit user gesture, handle WebView restrictions through file export.

### 3.2 Proposed API contracts (freeze before implementation)
| Endpoint/action | Input → output | Failure / concurrency criteria |
|---|---|---|
| GET /messages | expression, scope, sort, cursor, page size → rows, total, revision token | syntax offset/expected token, stable tie-break; preserve last successful UI response |
| GET /messages/{id} | ID → metadata, body, relations, revision | missing/forbidden without leaking content |
| POST /selection/resolve | draft ID/revision, mode, Q, I, E → IDs/count/delta, resolved hash | 400 syntax, 403 forbidden, 409 stale, 422 missing refs; no mutation of messages |
| POST /bulk/preview, /apply | frozen ID+revision set, action/reason/delta → operation token then per-item outcomes | no stale or unconfirmed apply; retry idempotent or conflict |
| POST /sessions/preview, /sessions | selection snapshot, objective, optional resources, target/mode, recipe ref → preview+hash or Session ID | no draft write on preview; missing/changed source, budget/export violation blocked |
| GET /sessions, /sessions/{id} | filters/ID → state, outcome, input/result/review | no separate Package or Result IDs as business objects |
| POST /sessions/{id}/start, /receive, /review, /close | expected revision + corresponding contract → Session state, result metadata | explicit confirmation, source match, duplicate/conflict diagnostics |
| POST /sessions/{id}/publish-result, /asset, /close-task | accepted review, explicit target, expected revision, approval → idempotent action | no implicit source closure; rejected/changed/invalid state blocked |
| GET /resources/memory, /skills | optional discovery → versioned read-only resources | connector unavailable gracefully; exclude expired/revoked or explicit safe diagnostic |
| GET/POST /recipes | load, version or save accepted Session → recipe or preview selection | unknown/stale version blocked; fresh selection |
| POST /focus/start, /stop, /correct (later) | explicit message/clock → ledger | one active focus, atomic switch, clock/restart handling |

Errors: structured code + actionable message + affected IDs and optional field span, no stack traces. Use revision tokens for write actions; shape definitions must be committed and tested (not yet present). Status labels and visual labels must derive from validated authoritative state. Query ordering deterministic; performance benchmark p95 measured with realistic local fixture and separate cold/warm metrics.

## 4. Implementation milestones — test-first

All work is staged on isolated branches/worktrees. Current PR changes documentation only. Product/UI implementation starts only after explicit human G0/G1 sign-off and review of G2/G3 evidence. Before a phase, commit tests/fixture expectations, demonstrate one meaningful failing/negative case; never write assertions from the same actual implementation output.

| Phase | Smallest useful output | Depends on | Estimate* | Exit |
|---|---|---|---|---|
| U0 | Correct UI spec to Session; settle selection/service/API/UI gate contracts and test fixtures; browser/IDE local capability ADR | G0/G1 human review; assess G2/G3 | 1–2 days | UI-C0 human review |
| U1 | Shared application-service slice, safe local workspace IO, explicit selection modes, stable query/paging, bulk preview+apply; CLI remains usable. Contract UI fixtures | U0 | 2–4 days | UI-G02–05/G10 service subset, conflicts tested |
| U2 | Desktop shell + Messages list/query/details + manual/query selection/override, keyboard shortcuts and styles. Synthetic-only with API adapter | U1 | 2–4 days | UI-G01–05/G10/G12 relevant cases |
| U3 | Composer preview/freeze, Full Session creation and copy/export; optional mock resources; minimal Session list/detail | U2 | 2–3 days | UI-G06/G07 synthetic/G12 |
| U4 | Manual start/receive/review/close, separate task closure, result publication + asset reference, source links; test no-result/failed/partial | U3 | 2–3 days | UI-G08, closure and audit regression; end-to-end P0b |
| U5 | Minimal read-only Memory/Skill discovery, versioned Recipe load/save/adjust. Opportunity dismissal feedback & basic supervisor visibility | U4 | 2–3 days | resource/recipe contract, no forced dependencies |
| U6 | Focus and Retro, Strategy Memory provenance, calibrated scoring/permissions; only after real use | U5, actual G4/G5 evidence where relevant | 3–5 days | UI-G09/G11; observed cost/value review |
| U7 | Optional visual Query Builder, Compact/Reference, advanced connector/automation UI | proven need, G6 for real automation | separate ADR | separate gates |

*Planning estimates, not measured or committed; scope and approval may change. P0a = U0–U3 (select + compose), P0b = U4 (usable closed loop). Do not ship a "complete MVP" at P0a. Reduce P1+ first if schedule slips; never omit result-review safety.

### Concrete task slices / expected artifacts
- U0-01: write `ui.spec.md` v0.2 normalized from supplied sections; record decision IDs R01–R12, remove duplicate screens, map gates. Decide default scope and keybindings. U0-02: contracts for selection draft and API, static UI fixture/golden expected sets; record latency hardware/browser and WebView assessment. U0-03: independent approval checklist and no-go conditions.
- U1-01: service contract for Manual/Query selection + versioned draft. U1-02: authorize query/filter, diagnostics with position, stable scope/order/paging. U1-03: storage/capture/edit/tag/bulk preview-apply, stale/wrong-deleted fixture and read-only fallback. U1-04: API and security/negative tests; ensure CLI regression.
- U2-01: layout shell/list/detail/toolbar; scroll/paging and keyboard focus. U2-02: query result invalid-state retention, selected delta, historical add and preview. U2-03: actual per-item bulk outcome, empty/error/loading/read-only states. U2-04: assess accessibility and 1k performance, no decorative dashboards.
- U3-01: Composer draft and optional mock resources; preview with count/byte/token-estimate label, clear omissions. U3-02: freeze actual manifest, explicit Save Session, copy/prompt export; verify prompt hash independent fixture. U3-03: Sessions navigation and Input tab.
- U4-01: JSON result import from manual Chat, session validation/idempotency. U4-02: Session review close/closure separation, reject/partial/failed/not_returned, output preview. U4-03: Publish Result/Asset and Message backlinks, review and asset provenance; actual separate IDE Chat trial when allowed. U4-04: run full tests and human review before next milestone.
- U5+: use existing approved optional resource and recipe fixtures; measure actual repeated workflow benefit. Later add real Registry write only if authorized; Focus ledger and Strategy version before Retro values.

## 5. Test matrix and UI gates

G0–G3 passed automatically at baseline (29 unittest; 7 query golden; 5 Session golden; p95 117.19 ms), but **human approvals pending**. This is not UI evidence. G4–G6 incomplete. UI gates below are independent/hybrid; no implementation/approval in this plan.

| Gate | Test evidence / fixture | Minimum acceptance | Stage |
|---|---|---|---|
| UI-C0 | Reviewed normalized spec + API/selection fixtures + threat/workspace ADR | explicit human approve; 2 modes defined, no overlapping entities | U0 |
| UI-G01 | 1,000 synthetic Messages (~2 KiB), actual browser | stable navigation/filtering; p95 structured service query <=200 ms, initial usable list <=1s target on documented machine; report cold/scroll behavior | U2 |
| UI-G02 | golden query cases + malformed input | exact set, position/reason; prior results retained | U1/U2 |
| UI-G03 | cross-page selection, query change, mode switch, stale draft | expected IDs match independent golden sets; no implicit selection in manual; two independent square checkboxes may remain checked simultaneously, no title strikethrough or status change | U1/U2 |
| UI-G04 | add Dropped/Done from all-history; forbidden negative | no source-state change; denied resource not selected | U2 |
| UI-G05 | batch Boost/Drop/Tag preview, revision conflict and per-item failure | exact confirmed IDs and outcomes; no silent partial or deletion | U1/U2 |
| UI-G06 | Composer with zero optional resources, invalid selection, resource unavailable | valid Full Session, correct immutable hash; missing required input blocked | U3 |
| UI-G07a | synthetic isolated consumer receives only prompt | all selected sources/contract readable, no hidden shared file dependency | U3 |
| UI-G07b | actual separate AI Chat with no workspace access | human verifies output and import; same Session ID; real G4 evidence | U4/authorized trial |
| UI-G08 | Session result replay, reject/partial/failed, distinct task closure, asset + backlink | no source mutation by session close; explicit eligible task closure; result lineage | U4 |
| UI-G09 | fake clock, switch, pause, restart, correction | one active Focus, no negative/repeated time; ledger trace | U6 |
| UI-G10 | historical lookup, missing/deleted source, stale snapshot, malformed data, forbidden path/origin | no silent overwrite, diagnostic and recovery, original retained | U1/U2/U4 |
| UI-G11 | Strategy version change, explicit ranking rationale and feedback | stable audit old version, no invented strategy/benefit | U6 |
| UI-G12 | playwright/equivalent keyboard E2E + manual IDE Browser review | complete search→select→compose→export/drop without mouse; no shortcut while typing/IME; focus restored; Space toggles only focused checkbox and does not change other selected IDs | U2–U4 |
| UI-G13 (added) | explicit session lifecycle & independent source task, second Recipe-based Session | states/outcomes observable; no duplicate package/result management; new Session + frozen version | U4/U5 |

### Golden selection acceptance examples
Use the existing eight-record dataset and IDs (fixture_number; actual UUIDs in data). Independent expected examples:
- On default manual mode, ready query results {2,3,5,8}, selected {}. Check 2, include historical 4 → selected {2,4}. Change query to status:new → still {2,4}. Uncheck 2 → {4}.
- On explicit query mode with ready results {2,3,5,8}, include 4, exclude 2 → {3,4,5,8}. Change query to status:new → {1,4}. Restore excluded 2 by explicit include → {1,2,4}.
- Invalid query after previous case → unchanged last successful result and selection, error offset. Missing/changed source after freeze → blocked session create until explicit refresh.
- Compose with only two Messages (no Memory, no Skill), prepared state, read-only export does not start. Receive after start, accept, close; sources still ready; task closure separately only with required checks. Reject partial/failed, close no-return with reason. Reuse recipe, change objective/resources, new ID and original frozen unchanged.

### Metrics beyond feature correctness
Record actual time per test and manual workflow, attention friction (search→selection time, number of deliberate actions, unintended selections/drops, correction time), source relation accuracy, evidence quality, asset acceptance, actual opportunities declined and reopened. Baseline manual selection and copy against prototype in a small non-sensitive trial. No invented value score or reuse ROI; synthetic metrics are only test evidence.

## 6. Deliverables and branch strategy

Proposed product tree (not yet created):
```text
reframe/
  ui.spec.md                   # U0 normalized reviewed version
  ui.plan.md                   # this review/plan
  contracts/ui/                # U0 API, selection draft, state/keyboard contracts
  fixtures/golden/ui/          # U0 independent golden expected results
  tests/ui_contract/           # U0/U1
  src/reframe/                 # U1+ product application service, not harness runtime
  ui/                          # U2+ HTML/CSS/JS
  validation/ui-gates.md       # detailed human checklist and test evidence
```

Use separate feature/reframe-ui-plan (this documentation PR) targeting feature/reframe-harness, then after human sign-off feature/reframe-ui-contract, feature/reframe-ui-messages, feature/reframe-ui-session branches. Do not merge without approval. No generated runtime, employer data, secrets, or private production code committed. Preserve Harness tests and fixture APIs, introduce additive mode/API contract instead of silently changing CLI semantics.

### Open decisions requiring human or environment validation in U0
1. Approve R01–R12 and P0b as first real usable UI milestone (especially manual default, explicit Select All Matches, independent Session/Message close).
2. Verify actual IDE environment: can run local Python service and open loopback from VS Code Browser? Can access clipboard or download exported text? Which server deps and browser testing runner are approved? Do not assume MCP/AI CLI/API.
3. Approve lightweight web stack/permission model and runtime storage format adapter. Existing JSON-in-YAML is Harness-only; production YAML compatibility and concurrent writer policy need tests/ADR.
4. Confirm explicit handoff semantics and human review checklist. Optional resource registry writes, real Dispatch, full Query Builder, Focus and Retro beyond MVP.
5. Review G0–G3 evidence before product work; approve individually. UI-specific gates have no prior evidence.

### Definition of done for first usable UI
- On approved synthetic local workspace, keyboard-first user selects messages with manual/query modes, rejects low-value opportunity with audited reason, composes Full input, starts manual Session, receives and reviews result, closes Session, optionally publishes new Message or accepted asset. Same source remains open unless its closure contract is explicitly met.
- API/service/unit/golden/UI tests and manual IDE Browser demo evidence; all relevant UI gates signed, no silent data loss/permission failures, no UI misleading success. Real isolated Chat trial separately verified or clearly pending (not simulated as real).
- Exact files, commands, results, limits and next decision recorded. No claim of production readiness until gates for real environment pass.
