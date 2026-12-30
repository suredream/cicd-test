# Reframe Validation Harness v0.2 — Session-centric

Synthetic, no-UI, single-process validation sandbox: Python standard library, unittest, SQLite, just. No AI API or agent CLI required. Markdown is authoritative; SQLite is disposable.

## Start
```sh
cd reframe
just seed 100
just db-init
just dataset-validate
just dataset-evaluate
just test
just scenario
just gate G0
```
Without just: `python -m harness.cli --help`, `python -m unittest discover -v`. Default runtime is gitignored `reframe/runtime/`. Use `python -m harness.cli --root /path/to/new-sandbox ...` for an independent sandbox. Legacy package/result/run/review directories are rejected without changing data; use a fresh root. No migration is implemented.

## Ad-hoc Session
```sh
just select 'status:ready AND tag:portable'
just selected
just compose "Review portable Skill Registry adapters"
# Copy session ID from output (s-UUID).
just start s-UUID mock
just mock-result s-UUID > /tmp/reframe-result.json
just receive s-UUID /tmp/reframe-result.json
just review s-UUID accept YOUR_NAME
just close s-UUID
just publish-result s-UUID
just asset s-UUID synthetic:registry-design YOUR_NAME
just sessions
just supervisor
```
For actual IDE Chat, use `just start s-UUID manual`, read `runtime/sessions/s-UUID/prompt.md` in Chat, save its output as JSON, and receive it. No automatic dispatch. Mock commands are synthetic only. To close a source task explicitly, use `just close-task s-UUID m-UUID YOUR_NAME` only after confirming its complete acceptance contract. Session review/close does **not** close source tasks. Partial/failed results can be rejected then closed; running sessions without returned result may close with an explicit reason; prepared ones may be cancelled with a reason. For new independent attempts use `compose --parent-session s-UUID`; in-place retry is deferred.

## Recipe reuse and selection
```sh
just save-recipe s-UUID registry-review
just load-recipe registry-review
just include m-UUID
just compose "Adjusted review objective"
```
Recipe versions are saved only from accepted closed sessions. Loading freezes recipe version/hash, evaluates the recipe against current data, and populates the selection. You may adjust query, manual overrides, objective, and resources. Empty objective inherits recipe default. Optional `--memory`, `--skill`, `--no-memory`, `--no-skill` can be passed to the Python compose CLI; reset selection to detach recipe. Saving again creates a new version. Recipe contains no results.

`query` does not change selection; `select` freezes IDs and revisions; `just selection-reset` clears selection and recipe linkage. Bulk commands preview by default; explicit apply commits. `db-reset` only deletes SQLite, not Markdown.

## Storage and limits
```text
runtime/
  messages/*.md
  recipes/<name>/vN.yaml
  sessions/s-UUID/
    manifest.yaml
    prompt.md
    result.md          # when received, includes review
  assets/*.json
  ledger/*.json
  reframe.db
```
YAML-named files contain JSON (valid YAML subset), and Markdown frontmatter uses JSON syntax. No ordinary YAML parser. Session result is canonical inside result.md; optional derived result Message contains summary and source pointer, not the whole output. Asset registration is a reference, not an asset content store. Manifest includes frozen input snapshot hashes and mutable lifecycle metadata. Hashes detect accidental changes, not malicious rewrites. No independent Package/Run/Result/Review records or directories. Single writer, no crash recovery or atomic multi-file guarantee; real platform integration, Focus, automatic dispatch and real cost savings unresolved.

Seed generates 100 messages plus 20 Memory, 10 Skills, 50 MCP event cases, 15 context scenario inputs, 30 result scenario inputs, 100 feedback and 4 invalid cases. Case descriptions are not executed sessions. Golden selection and session cases are independently specified. Performance seed uses 1,000 ~2 KiB messages.

## Gates
`just gate G0` through `G3` report independent automated evidence and human sign-off status. Inspect output before personally approving, e.g. `python -m harness.cli gate G0 --approve --reviewer YOUR_NAME`. Approval requires prior gate sign-off on the same evidence digest. G4–G6 require real portability/reuse/automation tests. No automatic approval or production development.

## Synthetic browser UI prototype

```sh
cd reframe
python -m ui.server --port 8765 --count 1000
# or, if just is installed:
just ui 8765 1000
```
Open **http://127.0.0.1:8765/** in your browser or approved IDE Browser. A separate synthetic `runtime/ui-demo/` is seeded on first run; existing workspace is retained. `--root /path/to/empty-synthetic-sandbox` chooses an independent sandbox. Keep only one writer (don't modify the same runtime through CLI simultaneously). Stop server with Ctrl+C. No AI API, packages, internet or agent CLI needed.

Messages defaults to Manual Selection with independent square checkboxes. Use Select all matches explicitly for query mode. Use Composer → Preview → Create Session; copy prompt/export once prepared, explicitly start manual/mock, import result JSON, review/close, optionally publish Result or register asset. Task closure is separate. The test-only mock output does not execute an agent.

Tests: `python -m unittest discover -v` (Harness + UI service + HTTP); `node --check ui/app.js` if Node available. Optional actual browser E2E: `python -m tests.ui_browser` requires Playwright plus installed Chromium (`CHROMIUM_PATH` may point to browser). See [UI spec](ui.spec.md) and [UI evidence](validation/ui-evidence.md). The browser E2E and visual/IDE validation remain pending, not production certified.
