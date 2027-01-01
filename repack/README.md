# Repack

A local, deterministic topic-driven session composer. No model API, database, Agent execution, or result management.

## Run

Python 3.10+ and Git (only needed for asset discovery). No third-party runtime dependencies.

```bash
cd repack
python -m repack --workspace ~/.repack --repo ~/repos/cicd-test
```

Open http://127.0.0.1:8765. Repeat `--repo` for multiple local repositories; omit it for a pure text workflow. Use `--port` to choose a different port. Only already available local/remote-tracking references are scanned; fetch separately when needed.

## Use

- Create a Topic in the in-page dialog and optionally enter shared Markdown seed material.
- Create or duplicate sessions under it. Add, repeat and reorder workflow scopes; optionally request human confirmation at a step.
- Adding a scope automatically selects its full question group. Deselect individual questions or use the group controls; unselected answers are retained but not compiled. Edit per-scope groups in Library.
- Select multiple deliverables using checkboxes, plus constraints.
- Select tracked assets from configured Git repositories/branches individually or in batches of up to 200 shown files. Pin each file by commit. Reference is the default; inline is an explicit choice and requires authorization to share the content.
- Use Library to edit reusable lists; save and load presets. Presets omit user answers but retain configuration and asset refs.
- Save (Ctrl/Cmd+S) persists the current Topic and Session to Markdown. Copy instruction saves first when there are edits, then compiles and copies; repeated Copy updates the same current version instead of creating another file.
- Reload reads the Markdown files back into the UI. Import update accepts a structured `repack-update.md` from another Agent and creates the next Session version only when its `source_version` is current.

The app never checks out branches, fetches, pushes, invokes a model, or manages returned results. It runs on loopback by default. Topic and Session content is stored under `topics/<topic-slug>/`; the workspace JSON is only a cache for component-library data and revisions. Session versions are immutable across imports: ordinary Save/Copy updates the current `vN.md`, while an imported update creates `vN+1.md` and leaves the source version intact.

## Cross-Agent update file

An external discussion Agent should emit a `repack-update.md` with `type: repack-update`, `schema_version: 1`, `topic_id`, `session_id`, `source_version`, and a complete JSON `Target Configuration` fence. Repack uses the complete Target Configuration as the new version and does not retain a separate discussion summary or change proposal.

## Test

```bash
python -m unittest discover -s tests -v
node --check repack/static/app.js
node --test tests/test_selection.js
```

Optional browser smoke: `python tests/browser_smoke.py` requires Playwright and Chromium.

## Limitations

No cross-device synchronization, automatic discovery outside configured repository paths, per-question scope bindings, or automatic decryption. Recognizable encrypted envelopes are rejected for inline mode; unsupported ciphertext can still be selected as a reference. Always verify authorization before inlining private content. No secret retrieval. Do not expose the loopback local service via a public proxy.
