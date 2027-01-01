# Repack Compose

## Purpose and scope

Compile a persisted Repack Topic and Session configuration into one deterministic, portable Session Instruction. This skill defines composition only; it does not execute an Agent session or interpret returned results.

## Trigger conditions

Use when a user has selected a Topic/Session configuration and needs an instruction to paste into another Agent environment.

## Inputs

- One Topic Markdown document or parsed Topic object.
- One current Session version.
- Ordered scopes, selected questions and answers, outputs, constraints, and pinned asset references.
- Optional permission to inline readable asset content.

## Outputs

- A Markdown instruction containing the Topic material, ordered workflow, user answers, unanswered questions, outputs, constraints, and assets.
- A deterministic validation error when required fields are missing.

## Workflow

1. Read the current Topic and Session version.
2. Preserve Scope order, including repeated scopes.
3. Include only selected questions; distinguish user answers from unanswered questions.
4. Include all selected Outputs and asset references.
5. Inline assets only when explicitly selected and readable; otherwise preserve references.
6. Emit the same instruction for the same inputs and pinned asset revisions.

## Tools and dependencies

No model API is required. The Repack compiler and read-only Git asset reader are sufficient.

## State and memory

Read-only with respect to Topic versions. Copying an instruction does not create a new version. If the UI has unsaved changes, the caller must persist the current version before compilation.

## Validation and acceptance

- Missing seed material, scope, or output fails clearly.
- Scope order and repeated scopes are preserved.
- Deselected questions are excluded.
- References include repository, ref, commit, and path.
- Identical inputs produce byte-identical Markdown.

## Failure and termination

Stop on invalid configuration, unavailable inline content, encrypted content, or missing required references. Never invent missing fields and never claim that an Agent was run.

## Human review

The user reviews and sends the generated instruction to the target Agent. Repack does not approve or execute it.
