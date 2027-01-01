# Repack Import Update

## Purpose and scope

Import a structured Markdown result produced by a separate Agent discussion and generate the next immutable Repack Session version.

## Trigger conditions

Use when the user selects or pastes a `repack-update.md` file created by an external discussion Agent.

## Inputs

- Current Topic and Session Markdown state.
- A structured `repack-update.md` with `type: repack-update`, `schema_version: 1`, `topic_id`, `session_id`, and `source_version`.
- A `# Target Configuration` JSON fence containing the complete replacement Session configuration.

## Outputs

- A new Session Markdown file with version `source_version + 1`.
- The previous version remains unchanged.
- The UI switches to the new version after successful import.

## Workflow

1. Validate the update metadata and target configuration.
2. Locate the exact Topic and Session IDs.
3. Require `source_version` to equal the current Session version.
4. Replace the current configuration with the complete Target Configuration.
5. Set `version` to the next integer and `derived_from` to `source_version`.
6. Atomically write the new version and update the Topic index.

## Tools and dependencies

Python standard library and the Repack Markdown store. No LLM call is made during import.

## State and memory

The update file is an explicit cross-Agent artifact. Repack does not read chat history and does not retain a separate Discussion Summary or Changes section.

## Validation and acceptance

- Only the exact current source version can be imported.
- `v1` remains unchanged after creating `v2`.
- A second import based on `v1` fails once `v2` is current.
- The new version contains the complete target configuration.
- Invalid update files produce no partial version.

## Failure and termination

Stop on unknown IDs, malformed metadata, unsupported schema, stale source version, invalid configuration, or write failure. Never merge conflicting versions automatically.

## Human review

The user initiates import and reviews the resulting version. The skill applies the Target Configuration directly as requested; it does not create an intermediate approval proposal.
