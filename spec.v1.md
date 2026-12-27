# Note-centric Agent Workspace — V1 Specification
## Human-in-the-loop: a usable local workspace

- Version: 0.2.0 (proposed)
- Date: 2026-12-26
- Baseline: spec.v0.md / protocol schema_version: 1
- Runtime: VS Code GitHub Copilot + local Web UI
- Milestone: 人和 Agent 在同一份 Markdown 数据上协作；Human 可以在界面中组织 Goal、编辑 Note、准备及评审 Session。

本文仅定义 V1 相对 V0 的增量；未明确改变的 V0 契约继续有效。MUST / SHOULD / MAY 分别表示必须、建议、可选。路径、接口和技术栈为建议，待 Human 确认。

## 1. Product outcome

V0 已经证明无 UI 的 Capture → Goal → Task → Context → Session → Review → Master Note 工作闭环可行。V1 解决 Human 操作摩擦，而不是重写 V0。

Human 从 UI 捕获想法、移动卡片、维护 Goal Master Note、配置 Scope + Notes + Repo、获取 Copilot 会话提示词；Copilot 继续通过现有 Skills 直接操作 Markdown。两端互相可见，任何一端都不拥有额外的权威业务数据。

### 1.1 In scope

- 本地应用 Shell、Workspace 选择和共享 Markdown 编辑器。
- Inbox / Note List、Goal Workspace、Task Kanban、Wiki Reader（四种内置视图）。
- 数据确定性解析、校验、查询、写入及外部编辑刷新。
- Goal/Task 拖拽、Note 关联、Tags、全文搜索和 Backlinks。
- Context Draft 与 Session Package 浏览、准备流程的人工 Copilot handoff。
- 可见的基本 Session 状态与结果评审（高级 Activity Matrix 留给 V2）。
- 兼容 V0 Skills、现有文件和手工工作方式。

### 1.2 Non-goals

不实现外部 GenAI API、Agent orchestrator、自动启动 Copilot、实时 token/trace capture、多用户权限、云部署、实时协作编辑、动态第三方插件 SDK、Graph/Calendar/Activity Matrix、自研富文本编辑器。V1 仅建立内部可替换 view boundary，V3 才稳定公开 Plugin Contract。

## 2. Architecture & Repo organization

```mermaid
flowchart TD
  H[Human / local browser] --> UI[Application Shell and built-in views]
  UI --> API[Local API / application service]
  API --> K[Knowledge adapter and validators]
  API --> C[Context and session read adapter]
  K <--> B[Repo B Markdown workspace]
  C --> B
  A[Copilot + V0 Skills] <--> B
  A --> R[Target code repo / worktree]
```

Repo A 源代码、契约、系统 Skills、模板、UI；Repo B 数据、Workspace Skills、人工/Agent 会话记录。目标 Repo 保持独立。UI 不能依赖 Copilot 的内部聊天记录，也不假设能够调用 Copilot 专属接口。

建议栈：Python 3 + FastAPI、标准 YAML parser（保留格式的实现优先）、Markdown renderer + HTML sanitizer、TypeScript 或轻量 JS 前端。单进程本地服务，首版可以服务静态前端，不需要外部数据库或 Node 常驻服务。实现选择需记录 ADR，不要求迁移既有可用 V0 工具。

```text
workspace-engine/                        # Repo A
├── spec.v0.md
├── spec.v1.md
├── contracts/
├── .github/skills/
├── packages/
│   ├── knowledge/                     # Markdown IO, validation, query
│   ├── context/                       # V0 templates/read helpers
│   └── execution/                     # read session files
├── apps/
│   ├── local_api/
│   └── web/
│       ├── shell/
│       ├── components/                # shared editor, card, search
│       └── views/
│           ├── inbox/
│           ├── goal/
│           ├── kanban/
│           └── wiki/
└── tests/
    ├── fixtures/
    ├── contract/
    └── integration/
personal-workspace/                      # Repo B, same layout as V0
├── workspace.yaml
├── notes/
├── sessions/
└── .github/skills/
```

Dependency rule: views → application services → file adapters; no view-to-view private imports；knowledge 不依赖 UI、LLM 或 execution。可通过内部统一 View Registry 装载四种视图，但暂不承诺其接口是公共 SDK。

## 3. Data contract and filesystem

### 3.1 Compatibility

V0 的 Note ID、roles、goal/task namespace、relations、intake、archives 和三文件 Session 结构不发生破坏性改变；保留 schema_version: 1。

- Goal 自身还是 Master Note；不存在另一个 Goal 数据表。
- Task/Page 还是 Note role；增加 role 不复制内容。
- Goal membership 由 member Note 的 belongs_to 关系计算；不在 Goal 保存第二份成员清单。
- 系统可读取未知字段/角色，对未知版本只读并报错，不擅自降级覆盖。
- V1 不要求把既有 Note 改名或重新组织文件，不要求批量 migration。
- V0 Skills 写入的文件在下次 reload/refresh 后可见。

### 3.2 Store operations

| Operation | Semantics |
|---|---|
| get(id) | Return Note + raw source + relative path + revision |
| list/filter | Return stable ordered projection; include validation metadata |
| create(note) | Validate ID and path; refuse collision |
| patch_metadata(id, revision, patch) | Preserve unknown metadata/body; validate full result |
| save_raw(id, revision, raw) | Advanced editing; preserve ID and validate, confirm significant semantic change |
| archive(id, revision) | Soft archive; goal archive flag and goal status consistent |
| link/unlink | Modify relation on source Note, preserve all other relations |

Revision = SHA-256 of actual file bytes; transport as opaque string. Before write: read/check expected revision, validate, write temp file in same directory, atomic replace where supported. Service serializes its own writes; external editor is not required to honor lock, so this is best-effort conflict detection, not a guarantee against simultaneous uncontrolled writes. Warn/reload if external changes detected; preserve conflict copies and never blindly overwrite. Human owns edits to active Master Note; execution agents own new Notes and their logs.

Frontmatter round-trip MUST preserve unknown keys and Markdown body. Semantic patch preserves unrelated fields; if serializer cannot preserve comments/format exactly, preview the diff and disclose rather than silently destructive reformat. Raw editor permits changes subject to validation; rejected drafts remain available to the user. Existing invalid external files are shown with diagnostics, not erased or silently fixed.

### 3.3 Local query and cache

Load Note metadata, body, relations and Session summaries from workspace. Start with memory index and file mtime/hash based refresh, with explicit rescan button; caches rebuildable. Do not use a database as source of truth. Exclude hidden/ignored engine state and attachments from full-text unless explicitly selected. Stable queries use AND across fields, OR inside explicit lists; sorting ties break by id. Default archive excluded. Search across title/body/tags/roles, optionally Goal filter; exact ID lookup. Backlinks from reverse relation projection.

If files are duplicated by ID, report ambiguity, do not choose one. Missing relation is visible; write/prepare behavior follows V0. Protect against path traversal and symlink escape when resolving workspace files. No arbitrary file browser for target repo in V1.

## 4. Local application API (proposed V1 internal contract)

This is local deterministic application API, not model API, and does not replace Copilot Skills. Keep it narrow.

| Endpoint (illustrative) | Purpose |
|---|---|
| GET /api/workspace | selected workspace metadata and capabilities |
| GET /api/notes | filter role, goal, tag, status, q, archive, sort |
| GET /api/notes/{id} | document, references, raw, revision |
| POST /api/notes | create a Note; server generates ID/timestamps if absent |
| PATCH /api/notes/{id} | allowed typed metadata operations |
| PUT /api/notes/{id}/raw | advanced Markdown editor save |
| POST /api/notes/{id}/archive | soft archive; optional restoration |
| GET /api/goals/{id}/members | reverse membership view |
| GET /api/sessions | summary list, filter by goal/task/status |
| GET /api/sessions/{id} | status, prompt, log, result |
| POST /api/context/validate | deterministic readiness and missing refs, no AI |
| POST /api/rescan | explicit refresh, diagnostics |

All mutation payloads for existing Notes include expected_revision. Example:

```json
{
  "expected_revision": "sha256:<observed digest>",
  "ops": [
    {
      "op": "add_relation",
      "type": "belongs_to",
      "target": "n-22222222-2222-4222-8222-222222222222"
    }
  ]
}
```

Error codes: 400 malformed, 404 unknown id, 409 revision/duplicate conflict, 422 validation, 403 prohibited path or action. Errors include code/message and field diagnostics; never return credentials or unfiltered stack trace. Writes return updated object/revision. Bulk multi-file mutations are out of scope; a partial compound action must report exactly which operations occurred.

## 5. User interface

### 5.1 Application Shell

Desktop-first, lightweight, responsive enough for a narrow window. Left navigation: Inbox, Goals, Tasks, Wiki, Search; project header displays active workspace/Goal. Main panel uses lists/cards/boards/readers; common detail drawer or editor opens selected Note and can navigate its relations. Workspace switching explicit; dirty editor prompts before switch.

Navigation route identifies stable Note/Goal IDs, not card index. Empty, loading, error, stale, permission/conflict states visible; keyboard-accessible actions mirror all drag operations.

### 5.2 Inbox / Notes

- Capture title/body/source, optional tags; default roles [note], intake.status inbox.
- Search, filter, select, inspect and edit Notes in place.
- Organize via drag to Goal or explicit Add to Goal action; triage separately sets intake.status processed after successful action.
- Archive preserves content; source remains accessible.
- Tasks are not auto-created from every idea; create task role/Note only upon Human commitment.

### 5.3 Goal Workspace

Goal list shows title/status and member count. Detail screen:

```text
Goal: Build Workspace
┌────────────────────────────────────────────────┐
│ Master Note (pinned / always visible)           │
│ Objective | Scope | Current decisions | Review  │
├──────────────────────┬─────────────────────────┤
│ Related Notes        │ Task board              │
│ research / ideas     │ ready / doing / review  │
│ decisions / findings │                         │
├──────────────────────┴─────────────────────────┤
│ Sessions and outcomes   |   Prepare context    │
└────────────────────────────────────────────────┘
```

Master Note is same ID as Goal. Add/Move/Remove membership does not copy or delete Note. A drag between Goal containers must explicitly distinguish Add (default, preserve other memberships) versus Move (remove specified source only); view outside one Goal must not infer a source. Drop rejected if invalid or stale.

Goal status change follows V0, completion needs explicit review of success criteria. Archived Goal's members preserved.

### 5.4 Task Kanban

Filter roles contains task; optionally active Goal. Columns: draft, ready, in_progress, blocked, review, done; cancelled hidden by default. Drag updates task.status only, not Session status.

- ready: valid scope/objective/acceptance, notes, target repo plan.
- in_progress: requires acknowledged execution start; show referenced Session or external/manual evidence.
- blocked: require reason; save as Task body note or linked Note without inventing a Session event.
- review: require result/evidence or explicit external work evidence.
- done: explicit review acceptance, not automatic due to completed Session.
- cancelled: explicit action with reason, preserve previous work.

For reopening completed work create follow-up Task or explicit reviewed reopen (revision history); don't silently change history. Unsupported transitions rejected with explanation. No arbitrary persistent card order required (stable sort by status/title/id); if custom ranking later needed define canonical property then.

### 5.5 Wiki Reader

Filter roles contains page, default groups by tag/title or active Goal. Render sanitized Markdown; navigate by ID, show backlinks and related Notes. Goal's Master Note is directly readable here when tagged with page role. Preview shares exact Markdown content, not duplicate copy. page.visibility shareable is not publication permission. Export a selected document manually (copy/download) with preview and scope confirmation; do not implicitly include referenced private Notes/logs.

### 5.6 Shared Markdown editor

Source + preview, frontmatter inspect, Save/Cancel, validation errors and dirty marker. Preserve source on opening. Save is explicit, no stale autosave overwrite. Revision conflict shows current and draft, allows retry after review. Render relative attachments only within authorized B; escape raw HTML and block JS execution, unsafe links and arbitrary remote resource loading by default.

## 6. Context preparation and Human–Copilot bridge

### 6.1 User workflow

1. Select Goal and Task Note.
2. Edit Scope: objective, read/write paths, constraints, non-goals, acceptance.
3. Select explicit Note references; preview primary Master Note and task context; show required source IDs, missing refs and sizes.
4. Select repo ID and proposed branch/worktree; Human confirms real target (UI V1 need not inspect or create branch).
5. Save Task through Note store; click Prepare with Copilot.
6. UI generates **handoff request** (not final execution prompt) for engine-prepare containing Task ID, chosen Goal, Repo, Scope, Notes and requested Skill.
7. Human copies/attaches request in Copilot local planning session; engine-prepare writes V0 prompt/log/result files.
8. UI rescan discovers prepared Session; show prompt and Copy/Open action. Human manually opens or chooses VS Code worktree Session and attaches actual prompt.
9. Copilot engine-record writes milestone logs and result; UI shows last known status.
10. Human reviews results and either applies approved Note edits or uses engine-review Skill.

No duplicate generator that competes with V0 engine-prepare. UI can prevalidate structure but Copilot performs semantic selection and final prompt composition. Missing runtime or Skill produces actionable guidance.

### 6.2 Session status display

Basic list: session id, primary goal/task, status from log frontmatter, actor/repo/worktree, last observed update, result availability. Do not label absence of updates as actual process failure or live execution. Display "last recorded" timestamp. Prompt read-only after execution; log/result read-only in V1 UI (agent or authorized review flow edits via Skills). V2 adds richer recording/actions and activity exploration.

## 7. Skill updates

Retain all five V0 System Skills plus workflow-dev-iteration. Update documentation to teach coexistence with UI revision/check and external edits. No LLM API.

- capture: optionally use existing Note created in UI; do not duplicate.
- organize: same relations as UI.
- prepare: accepts handoff request and validates saved Task against actual context.
- record: writes own Session directory; UI rescan picks up files.
- review: uses evidence shown in UI; approved updates to Master Note.
- workspace workflow-dev-iteration: Human can alternate UI and Copilot safely.

Skills should not depend on HTTP endpoints to run, because V0 must remain usable when local service is off.

## 8. Security and resilience

Bind service to loopback by default, reject unsafe origin/host and use CSRF/origin checks for writes as appropriate; no public network deployment. User expressly selects workspace root, normalize and check file containment; resolve repo IDs without accepting arbitrary path writes. Secrets and internal session context remain private. No external assets/analytics by default. Do not read all target repo code into app state. Logging of application errors must omit Note contents by default.

Recovery: missing files produce warnings, cache can be reset and rebuilt, parse failures do not prevent other valid Notes from showing. Existing data never silently migrated. A service crash during atomic replacement must leave original or complete new file where filesystem guarantees allow; inspect remaining temporary files rather than auto-deleting user data.

## 9. Development slices & Agent scopes

| Slice | Deliverable | Gate |
|---|---|---|
| V1-S1 | Store/parser, API read/list, simple Inbox/editor | note read/edit round trip |
| V1-S2 | Goal workspace + membership interactions + pinned Master | one note across two goals; no duplication |
| V1-S3 | Task Kanban + shared search/backlinks + Wiki reader | valid state transition & render |
| V1-S4 | Context preparation UI + Session list/result review | V0 handoff works from UI |
| V1-S5 | conflict handling, external refresh, end-to-end dogfood | all high-priority acceptance cases |

Architect changes contract first. Core Agent owns packages/ and API, UI Agent owns apps/web/views and components, integration agent tests contracts and workflow. Use separate worktrees, mock service responses only until actual contract available; integrate in small increments. No public plugin API yet.

## 10. Acceptance

| ID | Scenario | Expected |
|---|---|---|
| V1-01 | Open real V0 workspace | Notes, roles, goals, sessions displayed without migration |
| V1-02 | Capture in UI; open in VS Code | valid Markdown with unique ID; Skill can edit |
| V1-03 | Preserve unknown YAML fields/body | metadata change does not lose unrelated content |
| V1-04 | External direct edit | rescan shows current file; no silent overwrite |
| V1-05 | Stale editor | 409 or conflict notice, draft preserved |
| V1-06 | Add Note to two Goals | single file, both memberships visible |
| V1-07 | Move across Goals | explicit choice moves only intended membership |
| V1-08 | Pin Master Note | same Goal ID and Wiki content, no duplicate |
| V1-09 | Kanban drag and keyboard action | equivalent status update; invalid transition rejected |
| V1-10 | Session completed vs Task done | separate status; done requires acceptance |
| V1-11 | Search & backlinks | filter across notes, links resolved, missing refs surfaced |
| V1-12 | Context preparation | only selected refs/primary goal reach handoff; missing refs diagnosed |
| V1-13 | Manual Copilot session | real V0 prompt/log/result discovered after rescan |
| V1-14 | Render malicious Markdown | no script execution or unauthorized local reads |
| V1-15 | Archive goal | members and history preserved |
| V1-16 | App service off | V0 workflow still works through Copilot |
| V1-17 | UI export | selected document only; no auto-publication |
| V1-18 | Restart/cache rebuild | same canonical data and visible states |

Definition of Done: all applicable cases verified, one real workflow using UI for capture/organization and Copilot for execution/record, results reviewed and master updated. Run automated parser/contract/API tests and actual UI end-to-end smoke tests where available; distinguish verification from implementation claims. Known limitations documented. No migration to proprietary database.

## 11. Success metrics and exit gate

Baseline V0 compared with V1: time to capture/organize, number of manual copy steps, context preparation time, stale edit/conflict frequency, actual workflow cycles completed. Measure during real dogfooding; no invented metrics.

Proceed to V2 when basic UI work is stable and multiple parallel Agent sessions genuinely create observability needs. Do not delay V2 for visual polish unrelated to workflow.

## 12. Proposed decisions and first Copilot request

Proposed defaults: local Web UI (not VS Code extension), deterministic local API, built-in views, no automatic Copilot invocation; V0 Skills remain portable. User can choose other frontend stack before implementation.

```text
Read spec.v0.md and spec.v1.md. Verify the V0 workflow and compatibility.
Implement only V1-S1: read/write Markdown store with revision validation,
read/list API, and a basic Inbox/editor against a copied fixture workspace.
Do not build a public plugin SDK, automatic Copilot integration or database.
Keep existing Skills functional. Add contract and round-trip tests, report
known concurrency limitations, and stop for review before V1-S2.
```
