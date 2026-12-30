# Reframe UI — Session-centric specification v0.2 (synthetic MVP)

Status: prototype implementation; human gate review and actual IDE/WebView testing pending. See ui.plan.md (reviewed delivery plan), spec.md v0.2 (business contract), contracts/ui/v1.json. This is the normalized actionable subset of the user-supplied UI spec. Future product features remain in ui.plan.md, not implied by prototype.

## Layout
Desktop-first local web workspace: left nav Messages / Sessions / Memory / Skills; header with theme and keyboard help; default Messages view: query input, preset scope filters, dense paginated list, details pane and fixed selection toolbar. In narrow windows details become overlay. No separate Package/Run/Result navigation. Unimplemented Focus, Strategy/Retro/Recipe management and settings omitted rather than showing fictitious operational state. Memory and Skills pages read-only synthetic fixtures.

## Message selection and query
- Square native checkbox per message; no radio buttons, strikethrough, dimmed title or lifecycle mutation when selected. Independent row focus (title opens details), check membership and message status. Checked count and explicit actions.
- Default Manual: S = I minus E. Explicit Select all matches enables Query: S = (Q union I) minus E. E wins. Query edits, paging and browsing retain manual overrides. Header checkbox selects/deselects current page, never silently all matches. Clear resets mode and overrides. Historical add uses separate all-scope search without status change. Invalid query keeps previous successful results/selection.
- Search uses Harness DSL, not an independent JavaScript parser. Scope active/all/history, ready/blocked/attention presets; priority or updated sorting. Query diagnostics display actual service errors (detailed span not available for every error).
- Bulk Boost/Tag/Drop/Restore require preview and explicit apply with the frozen set/revisions. Drop requires reason, no deletion. Source read-only detail shows text, metadata, closure and referencing Sessions. Edit/capture deferred.

## Composer and Session
Composer requires nonempty selection, objective, optional Memory/Skill checkboxes and Full export. Preview is read-only. Preview token binds IDs, source revisions and actual input hashes, single-use/ten-minute expiration. Create Session persists manifest/prompt exactly matching preview; source mutation blocks stale preview. No AI invocation. Prompt character byte count; token estimation, Compact/Reference and actual connector resources deferred.
- Session states prepared → running → review → reviewed → closed. Copy/download never starts. Explicit manual/mock start. Import structured JSON with matching session/source IDs. Mock result tool clearly labeled.
- Result and review stored in Session. Review accepts completed with evidence or rejects; explicit reviewer confirmation. Close missing-return/cancel with reason; accepted/rejected reviewed closes normally. No source task auto-close. Separate explicit source task closure validates task-specific checks and source revision.
- Optional publish derived result Message and asset reference after accepted review. Result source links via Message detail. Browser shows input, result and review tabs. Session history sorted by creation time, state/outcome visible.
- No Recipe UI initially (Harness CLI remains available); no actual orchestration.

## Interaction and data safety
Native checkboxes, visible focus, label/status semantics. '/' focuses query, arrows navigate row titles, space toggles focused Message or native checkbox, Esc dismisses details/dialog. No global one-key destructive commands. Full browser keyboard/accessibility validation pending. Preview count/feedback and errors are real server results.
- Loopback-only stdlib server, Host/Origin check, per-process token for JSON writes, static allowlist, CSP, no remote scripts/assets. Markdown rendered as text (no trusted HTML). Synthetic dataset required, no production security certification. Single-process writer; no concurrent CLI edits/multi-writer crash recovery guarantee. Use separate synthetic sandbox.
- UI stateless selection snapshots; browser does not alter CLI's selection.json. SQLite is disposable. Files in default runtime/ui-demo gitignored.
- Actual isolated IDE Chat and clipboard/WebView support are not yet verified; downloadable Markdown fallback in external browser. No GenAI API dependency.

## Gates
Existing G0–G3 regression + UI service tests and HTTP integration on 1,000 synthetic Messages. Actual browser/visual/keyboard E2E opt-in, human review pending. See validation/ui-evidence.md. Missing browser binary is a blocker for browser gates, not a pass. Do not claim production readiness.
