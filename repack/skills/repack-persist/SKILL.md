# Repack Persist

## Purpose and scope

Persist a Repack Topic and its current Session configuration as Markdown, reload the Markdown back into the UI, and keep ordinary saves idempotent.

## Trigger conditions

Use when the user clicks Save, when Copy is requested with dirty edits, or when the user explicitly reloads from Markdown.

## Inputs

- A validated Topic and current Session configuration.
- Workspace root containing `topics/<topic-slug>/topic.md` and `sessions/<session-slug>.vN.md`.
- For reload, the Markdown files on disk.

## Outputs

- Updated `topic.md` and current `session...vN.md` files.
- A reloaded Topic/Session object when requested.

## Workflow

1. Validate the Topic and Session schema.
2. Write Topic seed material and a Session index to `topic.md`.
3. Write the full current configuration to the current `vN.md` file.
4. Use atomic temporary-file replacement.
5. On reload, select the highest version for each Session ID and reconstruct the UI state.
6. Do not create a new version for Save or repeated Copy.

## Tools and dependencies

Python standard library only. Markdown files are the durable Topic/Session authority; workspace JSON may cache library data and revision metadata.

## State and memory

Save updates the current version in place. It does not append discussion history and does not create a new version. Unsaved browser edits are not durable until Save or Copy.

## Validation and acceptance

- A saved Topic can be reloaded into the same fields.
- Repeated Save/Copy keeps the same version filename.
- Old version files remain untouched.
- Partial writes cannot replace a valid existing Markdown file.
- Invalid or malformed Markdown is rejected without clearing the current UI.

## Failure and termination

Stop on schema errors, stale workspace revisions, invalid paths, or write failures. Report the failure and preserve the last valid version.

## Human review

The user decides when to Save, Reload, or discard unsaved edits. Reload must confirm before discarding dirty UI state.
