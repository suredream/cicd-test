# Repack MVP

Topic-driven deterministic Session Composer. User-confirmed: persistent Topics with multiple sessions; selected questions may have user answers; ordered scopes; Git repository/branch scanning; no Agent result store; no AI composition. UI is two columns: topic/session navigation and editing surface, no preview, copy button at the bottom.

## Contract
Topic: stable ID, title, Markdown seed material, archive flag, reusable topic questions, sessions. Session: stable ID, title, ordered (repeatable) scopes with optional instructions and confirmation, questions with optional answers, deliverables and constraints, pinned assets. Reusable library: scope names, questions, output names, presets. Presets are copied, not live references, and omit user answers. Compilation is pure except explicitly selected pinned inline Git blob reads. Export is clipboard text, not execution. No automatic result collection.

## Persistence
Atomic local workspace JSON, revision check, explicit save, outside source tree by default. Markdown content is stored as text in JSON for the MVP. No migration of existing project data. No silent overwrite on stale revision. No external service or database.

## Gates
- Topic/session persists on reload; duplicate keeps independent configuration.
- Ordered scopes remain ordered and repeatable; answered questions become user input, unanswered questions become tasks.
- Identical inputs and pinned assets produce identical instructions.
- Git browsing uses configured roots only, read-only tracked refs; branch changes never require checkout.
- Copy bottom button compiles current inputs and reports success only after clipboard write. No preview panel.
- Invalid input / missing inline blob reports error; no false success, no secret access or auto decryption.
