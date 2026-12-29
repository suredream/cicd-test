# Reframe Validation Harness v0.1

This is a **synthetic, no-UI, single-process validation sandbox**, not the production Reframe application. Design and gates remain subject to human review. It uses Python standard library, unittest, SQLite and just; no model API or package install is required for Python commands.

## Start

From the repository root:

```sh
cd reframe
just seed 100
just db-init
just dataset-validate
just dataset-evaluate
just query 'status IN (new,ready) AND tag NOT IN (duplicate)'
just test
just scenario
just benchmark
just gate G0
```

Without just, use `python -m harness.cli --help`, `python -m unittest discover -v` and replace recipes with the corresponding `python -m harness.cli ...` calls. All output is JSON except unittest. Default runtime is `reframe/runtime/` (gitignored). `--root /path/to/new-synthetic-sandbox` before the subcommand selects an independent sandbox. Seed refuses an existing dataset; use another root. `db-reset` deletes only the disposable SQLite index, never Markdown.

## Working session

```sh
just select 'status:ready AND tag:portable'
# Copy actual UUIDs from output; include/exclude use those IDs.
just selected
just boost 10          # preview only
just apply boost "" 10 # explicit apply
# Re-select after any source mutation to freeze fresh revisions.
just select 'status:ready AND tag:portable'
just compose "Review portable Skill Registry adapters"
# Copy package ID into the mock-result command (or export prompt.md to approved Chat).
python -m harness.cli mock-result cp-UUID > /tmp/reframe-result.json
just receive /tmp/reframe-result.json
# Copy result ID into these examples:
just review result-ID accept YOUR_NAME
just asset result-ID synthetic:registry-design YOUR_NAME
just evaluate
just supervisor
```

`select` persists query and manual overrides; clear selection and overrides with `just selection-reset`. `query` does not change selection. `bulk` previews; `--apply` commits within the sandbox. Use `--scope all` on query/select for dropped/history records, e.g. `python -m harness.cli select "status:dismissed" --scope all`. To restore a drop, select only messages dropped by this harness. `compose` can optionally accept `--memory memory-01 --skill skill-01`. A full package contains selected Markdown and closure checks; only synthetic classification is exportable. Package hash checks detect prompt tampering, not signatures or adversarial manifest edits.

The mock result never executes a real agent. For a permitted real-AI trial, copy only the synthetic prompt into a separate Chat, request result JSON per the prompt, save as a local file and use receive; explicitly inspect evidence and acceptance checks before review. Do not ingest enterprise secrets or real private material into this repository.

## Data and authority

- Messages (including linked result, review and asset records) are canonical Markdown. Frontmatter uses **JSON syntax, a valid YAML subset**, to avoid external YAML dependencies. Ordinary YAML frontmatter is intentionally not supported by this harness.
- SQLite holds only message ID, hash, metadata and body. Incremental sync scans file hashes; changed rows are upserted and missing rows removed. Full rebuild produces the same index. It is not a durable business database.
- Selection, package manifest, result, review, asset registration and event ledger use local JSON records. Runtime is single-user/single-process; no crash recovery, cross-file transaction or parallel writer guarantee.
- Seed creates 100 message files by default (8 hand-authored golden records + deterministic randomized registry cases), 20 Memory, 10 Skills, 50 MCP event cases, 15 context scenario inputs, 30 result scenario inputs, 100 feedback cases and 4 invalid-message cases. MCP cases are **data only**, not actual intake implementation; context/result cases are scenario descriptions, not 45 executed packages/results. Performance seed uses 1,000 approximately 2 KiB messages.
- Static expected selections live in fixtures/golden/selection.json and are not derived from the Query evaluator. dataset-evaluate reports exact match, precision and recall on this small known set.
- Query supports a deterministic subset of the spec; no FTS index, permission adapter, generalized ranking, full YAML round-trip, arbitrary SQL or real dispatch. Sorting uses priority then ID; dates use UTC defaults. No real Focus, Recipe registry, automation policies or external Memory/Skill adapter. Mock reviews log simulated status transitions; they do not assert an actual external run.
- Asset refs and reuse events are synthetic; resource reuse is observed as recorded feedback, not verified actual cost savings.

## Gates

`just gate G0` through `G3` return automatic results but human approval is pending. To register a genuine review, after inspecting evidence:

```sh
python -m harness.cli gate G0 --approve --reviewer YOUR_NAME
python -m harness.cli gate G1 --approve --reviewer YOUR_NAME
```

Each subsequent approval requires the preceding approval on the current code/contract evidence digest. G4–G6 remain incomplete, without real cross-Chat trial, measured reuse and real automation tests. The simulator is independent of future production development and its passing tests do not certify product behavior. See validation/gates.md, test-cases.md and benchmark.md.
