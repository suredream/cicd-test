# Repack MVP

Topic-driven deterministic Session Composer. User-confirmed: persistent Topics with multiple sessions; selected questions may have user answers; ordered scopes; Git repository/branch scanning; no Agent result store; no AI composition. UI is two columns: topic/session navigation and editing surface, no preview, copy button at the bottom.

## Contract
Topic: stable ID, title, Markdown seed material, archive flag, reusable topic questions, sessions. Session: stable ID, title, ordered (repeatable) scopes with optional instructions and confirmation, questions with optional answers, deliverables and constraints, pinned assets. Reusable library: scope names, questions, output names, presets. Presets are copied, not live references, and omit user answers. Compilation is pure except explicitly selected pinned inline Git blob reads. Export is clipboard text, not execution. No automatic result collection.

## Batch selection and dialogs
Adding a scope selects its default question set in one operation. Scope question groups have editable mappings in the library; shared questions are deduplicated and previously deselected questions remain deselected. Scope removal does not erase answers or choices. Checkboxes and select/clear actions support multiple questions, outputs and shown Git assets, preserving selections across branches. Unchecked questions are excluded from compilation; answers stay in the saved session. Topic creation, session creation and custom text inputs use in-page dialogs rather than native browser prompts. Existing workspaces receive default scope mappings without silently changing saved session choices.

## Persistence
Topic and current Session content are atomically persisted as Markdown under `topics/<topic-slug>/`. `workspace.json` caches library data and revisions. Save updates the current `vN.md` in place; Copy first saves dirty edits and then compiles. Repeated Copy is idempotent with respect to version files. Importing a valid update derived from `vN` writes `vN+1.md` and leaves `vN.md` unchanged. Reload reconstructs the UI from Markdown and selects the highest version per Session ID. No silent overwrite on stale workspace revision. No external service or database.

## Cross-Agent update contract

`repack-update.md` is an explicit exchange artifact from a separate discussion Agent. It contains `type: repack-update`, `schema_version: 1`, `topic_id`, `session_id`, `source_version`, and a complete JSON `Target Configuration` fence. Repack rejects unknown IDs, malformed configuration, unsupported schema, and a source version that is not the current version. No Discussion Summary or Changes section is retained in the MVP.

## Gates
- Topic/session persists on reload; duplicate keeps independent configuration.
- Ordered scopes remain ordered and repeatable; answered questions become user input, unanswered questions become tasks.
- Identical inputs and pinned assets produce identical instructions.
- Git browsing uses configured roots only, read-only tracked refs; branch changes never require checkout.
- Copy bottom button compiles current inputs and reports success only after clipboard write. No preview panel.
- Invalid input / missing inline blob reports error; no false success, no secret access or auto decryption.
