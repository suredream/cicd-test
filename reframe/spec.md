# Reframe — 产品与技术规格

- 版本：0.2.0
- 日期：2026-12-29
- 状态：Session-centric 设计基线；Harness 已验证子集，正式产品待实现
- 仓库：suredream/cicd-test
- 适用环境：GitHub Copilot、Devin、ChatGPT Agent / Codex，以及没有共享数据通路的独立 AI Chat
- 配套：[plan.md](plan.md)

本文定义 Reframe 的产品范围、数据与行为契约、交互、自动化、安全及验收。MUST 表示必须；SHOULD 表示建议；MAY 表示可选。代码、标识符与协议字段使用英文。本文中的示例均为合成数据。未标记为已确认的技术选型、阈值与实施安排均是待验证的设计决策，而非已上线功能。

## 1. 产品定义

Reframe 是面向单人的 Message-driven Context Workspace：把人、Agent、MCP、Automation 产生的信号、任务、结果和决策统一收进一个高密度、可检索、可组合的消息池，通过选择 Message、按需补充 Memory 和 Skill、编译可移植 Context Package、回收结果及提炼资产完成闭环。

核心目标是降低管理摩擦，提升单位人类注意力所产生的实际价值，而不是追求任务吞吐量。它替代 Kanban 作为日常工作入口，但不重建 AI Runtime，不承担知识库与 Skill Registry 的权威职责。

### 1.1 已确认的产品决策

| ID | 决策 |
|---|---|
| D01 | 主界面以 Message 的高密度检索、筛选、选择、组合、操作为主，不以 Kanban 为核心。 |
| D02 | Message 是统一业务对象；Goal 只是分类标签，无独立 Goal 实体、Master Note 或状态机。 |
| D03 | 原始 Message 保留；重要阶段以独立关联 Message 记录；Drop/消费后默认隐藏但长期可查。 |
| D04 | 支持人通过 Skill 手工加入，以及 MCP/Automation 自动生成。 |
| D05 | Human 和 Skill 均可调整优先级、批量 Drop；手工 Include/Exclude 可覆盖查询筛选结果。 |
| D06 | Context Composer 在选定 Message 后进入；Memory 和 Skill 的管理位于独立页面，在 Composer 中均为可选资源。 |
| D07 | 支持文件名引用、精选内容、完整内容导出，尤其支持完全隔离、无法访问源仓库的 Chat。 |
| D08 | Agent 结果可手工粘贴、写回 Markdown，或由 Automation 获取；阶段结果关联回源 Message。 |
| D09 | 切换当前 Focus Message 时自动切换计时；复盘时间、资产、排序误差、Goal 去留。 |
| D10 | 低风险动作可以自动执行，其他任务由人批准；人可快速授权或拒绝。 |
| D11 | Markdown-first、Git-native、Local-first；跨平台可移植，初期不要求数据库或编排框架。 |

### 1.2 范围与非目标

首个可用闭环：手工 Capture → 查询/组合 → Context Composer → 复制完整 Prompt → 外部 Chat → 手工 Import Result → 关联/消费 → Focus/Retro。MCP 连接器、语义排序、自动执行与资产提炼按计划递增。

非目标：复制已有 Kanban、企业级项目管理、多人协作权限系统、模型托管、实时 Agent 监控平台、通用自动化 DAG、全文知识库同步、复杂图数据库、自动更新长期认知、自动跨安全域传输数据。

## 2. 用户体验与信息架构

### 2.1 导航

- Messages（默认）：主工作区，搜索栏、快速过滤、排序、选择篮、消息详情；历史与 Drop 可检索。
- Memory：独立页面，浏览、搜索、引用、审核候选记忆、查看来源及失效；外部知识库为权威时仅编辑本地引用/状态或通过明确授权的适配器编辑。
- Skills：独立页面，浏览 Registry 中的 Skill、版本、平台兼容性、使用说明、授权范围；不复制或自动修改 canonical SKILL.md。
- Sessions：浏览一次实际工作的 Input、Result、Review、状态、来源及资产；无独立 Packages/Runs 页面。
- Retro：时间投入、Asset、筛选误差、Goal 标签趋势；策略管理可以作为此页入口。

### 2.2 Messages 页面（核心界面）

```text
┌ Reframe / Workspace                         Focus 00:23:12 ┐
│ Messages | Memory | Skills | Packages | Retro             │
├ Query: goal:registry AND status IN (new,ready) [Search]  ┤
│ Recent | Needs attention | All history | Dropped          │
│ Sort: Value ▾    match 24 / selected 5 / manual +1 -2     │
├───────────────────────────────────────────────────────────┤
│ □ [92] [decision] Registry 设计评审   registry · approval │
│ ☑ [85] [task]     调用追踪规格       registry · ready    │
│ ☑ [73] [signal]   索引性能信号       registry · new      │
│     展开：正文、来源、关系、证据、反馈、可用操作             │
│ ...                                                       │
├ Selection basket: 5      [Add outside query] [Clear]      │
│ [Boost] [Lower] [Drop] [Tag] [Copy names] [Compose]        │
└───────────────────────────────────────────────────────────┘
```

行显示标题、类型、Goal、状态、优先级、时间、关键标签；避免默认显示完整正文。详情按需展开，支持编辑、恢复、Copy Context、设置 Focus、查看相关 Message/Result/Asset。鼠标和键盘均可完成主要流程；建议 / 聚焦搜索、Space 切换选中、Enter 展开，快捷键不得与文本输入冲突。支持列表虚拟化或分页（必要时），查询不因打开详情而重载全部正文。可视化组件不得混淆勾选、展开、Focus、消费和运行等不同动作。

默认呈现近期活跃消息并依据价值排序，明确显示全部历史入口。授权、重大阻塞和风险单独置顶，不因低分消失。可切换时间排序。选中状态在查询变化时保留；用户可以显式清空、复查差异。详情显示过滤原因、选择来源（query/manual include/manual exclude）、评分理由。

### 2.3 Context Composer（创建 Session）

由 Messages 的 Compose 操作进入，初始只包含选择的 Message。主要区域是 Objective（任务目标）、Message Set（顺序、内容级别、增删）、Output Contract（预期格式、证据和验收）。

可折叠区：
- Memory（optional）：默认不注入任何记忆，可以搜索、选择或查看推荐；每条可取消、预览其版本及来源。
- Skill（optional）：默认不要求任何 Skill；可选一个 Primary Skill 及若干明确兼容的 Supporting Skills；未选择时使用用户 Objective 和通用 Result Contract；提示权限、依赖、平台可用性与指令冲突。

禁止为了进入 Composer 而强制选择 Memory 或 Skill。包可以只包含 Message+Objective。提供 Reference / Compact / Full 三种模式、选择目标环境、内容预览、字节/估算 token 数、敏感内容检查、缺失引用提示。Copy Prompt、Copy Filenames、Export Markdown 是不同操作。退出未保存编辑时提示；生成固定快照后，不因源文件变化而改写 Session 输入。

### 2.4 典型流程

1. 手工 Capture 或接收外部事件；自动归一化、去重、标签建议。
2. 在 Messages 页面搜索状态+tag；对被过滤消息使用 Add outside query 插入选择篮，对不需要的候选手动排除。
3. 选择多个 Message → Compose → 填 Objective → 可选 Memory/Skill → 选择导出模式。
4. 在隔离 Chat 中粘贴 Full/Compact Prompt（或上传导出文件）；若使用仅引用的模式，确认执行方具有相同数据访问权限。
5. 将返回结果粘贴或由适配器导入，生成关联 Result Message；校验和人工验收。
6. 必要时通过 Distill/Retell 产生 Candidate Asset/Memory；确认后发布到其权威 Registry；普通消息消费后隐藏。
7. 在不同 Message 之间切换 Focus；Retro 评估时间、价值、产出，提出策略调整建议。

## 3. 系统架构及边界

```mermaid
flowchart TD
  H[Human UI or Skill] --> IN[Intake]
  MCP[MCP adapters] --> IN
  AUTO[Automation adapters] --> IN
  IN --> STORE[Message Store]
  STORE --> Q[Query and Selection]
  STORE --> R[Attention Engine]
  R --> Q
  Q --> C[Context Composer]
  MR[Memory Registry] -->|optional refs| C
  SR[Skill Registry] -->|optional refs| C
  C --> P[Session / immutable input]
  P --> A[Human or external Agent]
  A --> RX[Result Intake]
  RX --> STORE
  RX --> V[Review and Distill]
  V --> AS[External Asset Store]
  V --> MR
  STORE --> L[Event Ledger]
  C --> L
  RX --> L
  L --> F[Retro and feedback]
  F -->|reviewed policy| R
```

组件职责：
- Store：解析、验证、按 ID 读写 Markdown、引用校验、冲突检测。唯一内容权威。
- Intake：输入归一化、来源标识、幂等、校验；必要时请求人工补充。
- Query/Selection：确定性解析与匹配、查询覆盖、排序和选择快照。
- Attention：规则评分、可选语义评估、人工覆盖、排序解释；不是权限管理器。
- Context：组装资源、依赖检查、内容模式、版本冻结、导出、预览。
- Connectors：发现/读取 Memory 与 Skill；外部来源权限按原系统执行。
- Dispatch/Receive：用户授权后交接，接收结果、验证并关联；不要求拥有外部 Agent 的启动 API。
- Ledger/Retro：关键状态、选择策略变更、执行、Focus 及反馈的事件记录；报告引用可核验依据。

Repo A（本仓库）维护规格、代码、契约、测试、Skill 和适配器；Repo B/用户工作区保存消息、索引配置、包、账本。本仓库不得纳入真实个人数据、企业机密、凭据、模型输出中的敏感信息。目标代码 Repo 保持独立。外部知识/Skill Registry 分别拥有自己的 canonical 文件。

## 4. Message 数据协议

UTF-8 Markdown + YAML frontmatter，文件名为稳定 m-UUID.md；标题可变而 ID 不变。时间 RFC 3339 含时区。读取时保留未知字段；schema_version 未知时拒绝写入并提示迁移，不静默丢失信息。

```yaml
---
schema_version: 1
id: m-550e8400-e29b-41d4-a716-446655440000
title: Evaluate registry tracking
type: task
goal: skill-registry
tags: [architecture, tracking]
status: ready
attention: pending
created_at: "2026-12-29T09:00:00-08:00"
updated_at: "2026-12-29T09:00:00-08:00"
source:
  type: skill
  provider: local
  external_id: capture-001
  ref: local-capture
relations: []
priority_override:
  delta: 10
  reason: User requested boost
---
# Context
Design a minimal tracking approach.

# Expected outcome
A reviewable design, not implementation.

# Acceptance criteria
- Portable across agent environments.
- No additional database in MVP.
```

| 字段 | 类型 / 约束 |
|---|---|
| schema_version、id、title、type、created_at、updated_at | 必需；稳定 ID、非空标题、合法类型和时间。 |
| goal | 可空的一个主 Goal 标签；无独立业务实体；未知 Goal 使用 null，不发明归属。 |
| tags | 唯一 kebab-case 字符串列表；允许空列表；来源建议未经确认不得修改受控标签策略。 |
| status、attention | 必需；相互独立，见第 5 节。 |
| source | 必需；type=human/skill/mcp/automation/import；provider/ref/external_id 按来源可得性保存，不伪造。 |
| relations | ID 引用数组，可空；每条 type、target；可选 reason。 |
| priority_override | 可选；人工/授权 Skill 增减值，范围 -100..100，原因；保留 Ledger 中操作历史。 |
| classification | 可选；private/internal/restricted 等工作区配置值；未知默认不允许跨域自动导出。 |
| asset_ref | 仅资产记录可选；外部资产 ID/版本/位置，验收后才进入资产统计。 |

type: signal、idea、task、decision、result、review、asset。仅 type=task 才有执行就绪验证；decision 代表需决策事项；asset 代表实际已确认或候选资产引用，已验收状态单独维护。不是每条消息都必须变成任务或资产。

Goal 只用于过滤、时间归因、策略聚焦和 Retro，因此不建立 Goal CRUD。跨领域通过 tags/relations 表达。global policies 可以标注 active/paused 的 Goal 标签集合，但不是目标实体数据库。

### 4.1 关系

- derived_from：从源消息产生派生信息。
- result_of：结果关联一个或多个输入 Message；至少一个父消息或明确的 Package 来源（Package 另有 manifest 引用）。
- reviews：评审对象。
- supersedes：取代但不覆盖原消息。
- depends_on：任务依赖，禁止环。
- references：普通引用。

禁止自引用、精确重复关系；缺失目标报诊断，不自动创建猜测对象。原始消息全文长期保留；必要纠错留下记录。合并优化生成新 Message，记录来源并提议将旧消息消费/Drop，不能无声覆盖。

## 5. 生命周期、批量操作与 Focus

status: new → ready → running → review → done；blocked 可由 ready/running/review 进入，解决后返回 ready 或 review。new/ready/running/blocked/review → dismissed（需理由；运行中先处理外部执行的取消或声明仍运行）。done/dismissed 需要显式 reopen/restore，保留历史。signal/idea 等非执行对象允许直接消费为 done；result 不自动使关联 task done。

attention: pending / action_required / delegated / consumed。独立于 status；running 可以 delegated，review 可以 action_required。默认视图隐藏 consumed 和 dismissed；授权待处理或需重大风险评审者不可被默认静默隐藏。Drop 设置 dismissed/consumed，保留历史；running 的 Drop 不等于外部 Agent 已停止。恢复从 Ledger 取前一状态，若不合法则提示人工选择。

统一命令：capture、update、boost、lower、drop、restore、consume、tag、focus、stop、receive。批量操作必须物化选择 ID 列表并预览变更，排序评分不替代授权。写入时校验版本；返回每个 ID 成功/失败/跳过。操作 ID + 幂等键避免重复执行；逆操作仅在对象版本未被无关修改时自动应用，否则报告冲突。自动 Skill 执行变更需要已授权策略与有限范围；批量永久删除不在范围内。

Focus：全工作区最多一个人工活跃计时段；只有明确 Set Focus 才开始，不因浏览/展开触发。切换时原子结算前一段并开始新段。暂停、恢复、退出、异常重启、长时间未停止要求可恢复或人工修正。Ledger 持久化 focus_started/focus_stopped/focus_corrected。每段记录 message_id、当时 goal、started_at、ended_at、duration_seconds。用单调时间测量当前进程时长，跨重启根据保存的时间与人工确认处理；时间不得为负、不重复累计。人工时间、外部 Agent 运行时间、等待时间不混算；未知外部耗时标 unknown。

## 6. Query DSL、Selection 与 Recipe

### 6.1 查询语言

MVP 语法（字段名不区分大小写；标签枚举归一化；文本匹配不区分大小写）：

```text
expr       := or_expr
or_expr    := and_expr { OR and_expr }
and_expr   := unary { (AND | implicit-AND) unary }
unary      := NOT unary | "(" expr ")" | predicate
predicate  := field ":" value | field cmp value
            | field [NOT] IN "(" value { "," value } ")"
            | quoted_text | bare_text
cmp        := "=" | "!=" | ">" | ">=" | "<" | "<="
```

优先级：括号 > NOT > AND（含邻接） > OR；双引号包住含空格值，支持转义引号。field：id、goal、tag、type、status、attention、source、priority、created、updated。tag 是集合：IN 表示任一命中，NOT IN 表示全部不命中；tag:foo 表示包含 foo。priority 数值 0–100，日期字段支持 ISO 日期与相对时间如 created:7d（过去 7 天，以查询起点和工作区时区为准；同一求值冻结 now）。空字段与否定按显式规则：缺失字段不满足正向谓词，NOT 普通谓词取反；goal:none 匹配 null。全文裸词匹配标题及正文，支持短语；不提供任意代码、SQL 或 shell 执行。非法字段、枚举、比较器、日期或语法返回位置和错误，不静默部分执行。

示例：
```text
goal:skill-registry AND status IN (new,ready) AND tag NOT IN (deprecated,duplicate)
(tag:architecture OR tag:design) AND priority >= 70
NOT attention:consumed AND created:7d "registry"
```

Query 与排序独立；查询只决定候选集合，默认 scope=active，显式历史/全部范围可检索 Drop。手工加入历史消息不需改变该消息全局状态。排序稳定：授权/重大阻塞通道优先，其余 effective_priority DESC、updated_at DESC、id ASC；提供按时间切换。空查询返回当前 scope，分页必须保持一致的排序与选择，不因翻页丢失选择。

### 6.2 Selection 契约

Q = query 匹配集合，I = manual include IDs，E = manual exclude IDs，S=(Q∪I)\E。E 胜出；UI 勾选某条被排除消息应删除 E，再按需加入 I；取消查询命中加入 E，取消仅手工命中删除 I。I/E 互斥、去重且以 ID 为准，修改 Query 后持续保留；显式 Clear/Reset/新建选择才清空。Query 为空时仍受 scope 约束；外部权限检查始终生效，Include 不得越权访问。

提供 Add outside query 独立搜索（允许 all history）；结果展示命中原因、Manual 与 Excluded 状态；选中统计区分 Q、I、E、最终 S，排除项可恢复。普通列表查询与实际选择相互独立，用户可选择匹配全集、当前页或逐条；按钮需明确数量及范围。组合时冻结 S 与版本，每条 Message 至多一次；无效/缺失 ID 提示并阻止有缺口的自动执行。人工重排可选，默认按排序快照。

### 6.3 Context Recipe

Recipe 是可复用的选择策略，不是实际 Context Package。MVP 支持保存/加载本地 YAML（可先在后续增量落地）。Recipe 允许只含 Message Query；Memory/Skill 均可空。每次求值使用当前可读数据、人工覆盖与权限；生成包后固定实际版本。

```yaml
schema_version: 1
name: registry-design-review
objective: Review and integrate the current design.
messages:
  scope: active
  query: "goal:skill-registry AND status IN (new,ready)"
  include: []
  exclude: []
memory:
  query: null
  include: []
skills:
  primary: null
  supporting: []
export_mode: full
output_contract: design-review
```

Recipe 默认不启动 Agent、不自动纳入推荐资源、不保存凭据。保存由用户确认，修改需保留旧版本引用或显式新版本。可通过名称调用 compose 并在预览后执行。

## 7. Memory 与 Skill 的管理

Memory 是影响后续判断的有效知识，而非原始消息的全量副本。分层：L0 Message History（历史事实）、L1 Working Memory（临时摘要/未决问题）、L2 Topic Memory（领域决策/约束/模式）、L3 Personal Memory（跨项目原则/偏好）。Reframe 负责引用、选择和必要的候选记录，不替代 Remy 或其他 canonical Memory Registry。

Memory 页面展示 stable id、title、scope（session/topic/personal）、topic/tags、source refs、version、status（candidate/active/superseded）、reviewed_at、expires_at（可选）、confidence（可选）；允许筛选、查看证据、合并建议、标记替代、批准候选。临时记忆要有作用域/复审时间；过期、候选、被替代者默认不参与推荐，人工显式加入时显示警告。证据冲突不自动解决。仅有单次经验不能自动升级 Personal Memory 或 Skill；需人工审核并尊重 Retell 的适用边界。外部 Registry 不支持写接口时，仅生成更新建议。

Skill 页面列出 canonical SKILL.md、name/description、version/hash、supported runtimes、依赖、适用条件、风险、输出契约、来源。按需加载选定 Skill 及必要显式依赖，不递归全库。默认无 Skill。一个 primary 加 0..n supporting；冲突时阻止自动执行，交给人选择或缩小范围。技能文件中的权限描述不能授予工具权限；未知依赖、工具缺失、平台不兼容均报诊断。外部 Chat 即使收到 Skill 文本，也只能按其可用能力执行，禁止宣称已运行不存在的工具。

Connectors 统一 discover/list/get(ref,version)/diagnostics；写入为可选受控能力。引用以 namespace + stable id + observed version/hash 为准；外部数据失联时仍可浏览已生成包的授权快照，但不能假装引用仍是最新。默认不复制整库，不自动把聊天历史吸收为 Memory。

## 8. Session 协议及离线移植（v0.2 权威定义）

四种核心实体：Message（信息）、Recipe（可选模板）、Session（执行与评审）、Asset（已验证成果）。Memory/Skill 是外部资源。Package 仅表示 Session 固定输入及可移植导出；Run/Result 不再是独立管理实体。

Session 由 Composer 创建，必须有 Objective 和至少一个 Message；可选 Recipe、Memory、Skill。保存实际选择、资源版本、源哈希、Objective、Output Contract、目标与输入哈希。Recipe 执行时可修改 Query、I/E、目标和资源；Session 冻结使用的 Recipe 版本与实际选择。允许无 Recipe 的 ad-hoc 工作。

```text
sessions/s-<uuid>/
  manifest.yaml   # immutable input metadata + lifecycle
  prompt.md       # frozen input; full offline portable text
  result.md       # result and review, once returned
```

状态 prepared → running → review → reviewed → closed。只有明确人工启动或受控 adapter 确认后才 running。Result status completed/partial/failed 与 Session 生命周期独立；未返回时带原因关闭为 not_returned；prepared 可取消。接受或拒绝均需人工评审；接受要求 completed 与证据。未验收结果不能登记资产。输入变化或独立比较/重试创建新 Session 并关联 parent_session_id；未来同输入重复尝试可追加 attempt ledger，但 Harness 不支持原地重试。

Full/Compact/Reference 导出是 Session 输入的不同表示，不产生独立 Package 实体；隔离 Chat 需要完整可读内容。预览、版本、安全域、权限、依赖、token/大小、敏感信息检查等原约束继续适用。Harness 只支持 Full 与 synthetic，JSON-in-YAML。实际输入不可改写，结果及评审另存；哈希不是签名。

## 9. Intake、Session 执行、回收和 Asset

- Intake：事件封装保留 event_id、来源、revision、时间、内容、分类；来源键幂等，乱序及未知来源诊断，原始 Message 保留。
- Dispatch：手工复制、直接写回、受控自动执行均以 session_id 标识。没有实际能力不得宣称已启动；权限、审批、预算、幂等、终止、循环深度均需独立验证。
- Receive：最低返回 session_id、result_id、source_message_ids、status、summary、evidence、checks；必须匹配实际 Session，重复同内容幂等，冲突拒绝。自由文本可作为待审导入（产品阶段）；Harness 接受结构化 JSON。
- Review：Session 的审阅只判定此次工作结果，不自动修改任何源 Message；关闭 Message/task 必须单独明确目标 ID，核对 Closure Contract、来源版本、证据及人类确认。结果可按需登记新 Message，保存摘要及 Session result.md 引用，不复制全文。Asset 需要接受的 Session review、明确人类批准及外部资产引用；普通结果不等于资产。
- Recipe：仅对可复用流程创建；从成功 Session 保存为版本化模板，保存 Query/Scope/I/E、Objective、可选资源及 Output Contract，不含实际结果。
- Supervisor：识别 prepared/running/review/reviewed 未关闭 Session、未返回/未验收结果、重复来源、阻塞和注意力积压。真实连接器及自动化后续验证。

## 10. Attention、反馈与 Retro

MVP 先做确定性规则：按状态、Goal 聚焦策略、来源、时效、阻塞、人为优先级覆盖；之后可异步调用 Agent 评估少数候选。L0 过滤已消费/不相关/重复，L1 规则评分，L2 语义评估。任何重要授权/明确风险/阻塞使用独立通道；不因语义失败消失。

初始建议模型 score=0.35V+0.25U+0.20G+0.10R+0.10F；各因子 0..100，分别为预期价值、时效、Goal 相关性、风险/阻塞、历史反馈匹配。权重归一化并可配置；缺失因子使用明确的 neutral 值或规则 fallback（初始 50），标记不确定性。effective_priority=clamp(base_score+override_delta,0,100)。评分缓存保留评分时间、policy/version、理由、输入 revision；相关字段变化、有效期或策略更新才重评，不每次扫描全部正文。Agent 生成分数需通过范围/理由校验，超时使用规则评分，审批不受分数控制。用户 boost/lower/drop 产生显式反馈，批量覆盖可撤销，默认建议 +/-10。未打开、停留时间等弱信号不可等同于偏好或价值。

Retro 提供周/月/自定义日期范围（实际周期由用户选择）；按 Goal 标签统计 Focus 人工时间、已消费数、已验收资产数/类型、接受/拒绝反馈、优先级调高/调低、漏掉的高价值消息（人工标记）。关联资产去重；时间按原段 goal 归属，跨日按区间切分，未知成本标 unknown。复盘生成继续/暂停/放弃标签的建议，不自动改变战略方向；确认后更新全局 active/paused tag 策略和 ranking policy。追踪政策变更前后人类筛选时间、漏报、资产/人工小时的趋势，不把资产数直接等同资产价值。评估样本小则明示不确定性。

## 11. 持久化、配置及一致性

建议结构（代码中具体包命名可调整）：

```text
reframe/
  spec.md
  plan.md
  src/reframe/{store,query,selection,context,intake,attention,ledger,connectors,cli,web}/
  skills/
  contracts/
  tests/
  fixtures/          # synthetic only

$REFRAME_WORKSPACE/
  config.yaml
  messages/m-<uuid>.md
  recipes/*.yaml
  sessions/s-<uuid>/{manifest.yaml,prompt.md,result.md}
  assets/
  ledger/events.jsonl
  ledger/focus.jsonl
  policies/{ranking,automation}.yaml
  quarantine/
  _cache/
```

初期不要求 SQLite；JSONL 为 append-only 事件，缓存可重建且默认 gitignored。配置显式绝对工作区路径，校验存在/权限；不默认为 home 或目标项目。Memory/Skill 位置由 connector config 指定，引用精确版本。

事件至少 event_id、event_type、occurred_at、actor、message_id（若适用）、operation_id、before/after revision（若适用）、reason、关联 refs。事件日志不记录不必要敏感正文。Focus ledger 逻辑独立，避免重复权威。Message 写入临时文件+原子替换、expected revision/hash、单工作区写锁；多进程并行写需明确定序，外部 Markdown 编辑可见。跨文件操作不假装原子：使用 operation_id、写前 intent/写后 completed/recovery，崩溃后识别不完整操作并修复/人工处理，不重放有外部副作用的动作。Append-only 日志校验尾部不完整行，隔离损坏内容；备份与恢复后验证引用和摘要。软 Drop 不删除原文件。Git 适合版本化和协作，不作为实时队列锁。

SQLite 可选触发门槛：代表性数据集下重复解析导致交互目标持续不达标，且 profiling 表明索引收益大于复杂度；先使用可丢弃可重建缓存，不能改变 Markdown authority。禁止初期为潜在规模提前引入数据库、broker、分布式架构。

## 12. CLI、Skill 与内部 API

建议 Python 3、轻量本地 UI（FastAPI + 本地静态页面/轻量 JS，待 ADR 确认）、YAML parser、标准库；无常驻外部模型服务依赖。所有 UI/CLI/Skill 调用相同应用服务，避免多套业务规则。本地服务默认绑定 loopback，写操作防 CSRF/origin 校验、路径限制与输入转义。Agent 运行环境由适配器描述；不支持的动作必须报 unavailable。

CLI 示例（计划契约，不代表现有命令）：

```text
reframe capture --title "..." --goal skill-registry --body-file input.md
reframe query 'tag:registry AND status IN (ready,new)' --scope active --json
reframe selection preview --query 'tag:registry' --include m-... --exclude m-...
reframe bulk preview --selection selection.json --action boost --delta 10
reframe bulk apply --operation op-... --confirm
reframe compose --selection selection.json --objective "Review design" --mode full
reframe compose --recipe registry-design-review --preview
reframe receive --session s-... --file result.md
reframe focus start m-...
reframe focus stop
reframe retro --from 2026-12-01 --to 2026-12-31
reframe validate --workspace <path>
```

API 建议：GET /messages（query/scope/sort/page）、GET /messages/{id}、POST /messages、PATCH /messages/{id}（expected_revision）、POST /selection/resolve、POST /bulk/preview、POST /bulk/apply、GET /memories、GET /skills、POST /sessions/preview、POST /sessions、POST /sessions/{id}/result、POST /focus/start、POST /focus/stop、GET /retro。错误 400 语法/输入、403 权限/出口、404 未知资源、409 版本/重复 claim、422 schema/依赖、503 connector 不可用；返回稳定 error code、message、相关 ID/诊断，不泄露密钥或堆栈。

核心 Skill（英文标识；每个 SKILL.md 需 purpose、triggers、input/output、procedure、tools/dependencies、state/memory、acceptance、failure/termination、human review）：
| Skill | 输入 / 输出 | 约束 |
|---|---|---|
| capture | text/source → Message | 不猜测字段；去重。 |
| triage | Query/Selection+policy → score/操作建议或授权批量变更 | 明确范围、原因、预览、权限。 |
| compose | Selection+Objective+optional resources → package | 无 Memory/Skill 也能完成；冻结且安全预览。 |
| receive | result+package/run ref → Result Message | 幂等、验收分离。 |
| distill | reviewed result → candidate assets/memory | 引用来源；人工批准。 |
| retro | date interval+ledger → report/policy proposal | 可解释、缺失值、禁止自动改长期策略。 |

平台适配器仅转换入口和工具调用，不复制 canonical Skill。确定性 SQL-like 筛选、文件处理、计时、hash、状态校验由脚本实现；语义判断才使用 LLM。测试 MCP mock 采用合成数据与公开契约，企业现场只能回传经批准的无敏感抽象诊断/fixture，不同步企业内部代码或数据。

## 13. 非功能、安全与异常

- 首期单人单工作区；数据/代码/缓存/运行记录分离；外部同步方式不做假设。
- 输入/Markdown 渲染消毒，禁任意脚本、路径穿越、外部 URL 自动取数、未受控工具执行；manifest 资源必须来自允许根目录。
- 外部连接凭据只由运行环境托管，配置引用而非明文；日志脱敏。
- 断网时仍可查、选、编辑、导出本地可读包、手工导入；外部 connector 不可用应显示状态并允许移除可选资源，不阻断纯 Message package。
- 结构化查询错误保留上一有效结果并显示诊断；用户修正才重新求值。包缺失必需消息禁止导出为可执行，缺失 optional Memory/Skill 可明确移除再继续。
- 重复事件/结果、并发写入、文件损坏、运行超时、取消、超预算、权限拒绝均有明确错误或终止状态；不表示失败已成功。
- 性能目标（待测）：合成 1,000 条、平均 2 KiB 的本地 Message，预热后结构化筛选 p95≤200 ms，主列表可交互≤1 s；全文/冷启动单独记录，CPU/内存和硬件条件公开。手工 Capture 与 Copy Context 操作步骤≤3（输入内容本身除外），不以未实测时间冒充结果。
- 保留恢复、撤销与诊断；默认展示来源及版本。测试不含真实敏感信息。

## 14. 验收标准

| ID | 验收场景 |
|---|---|
| A01 | 创建 Message 并从 UI/CLI 读取同一 Markdown；原始数据保留，未知字段 round-trip。 |
| A02 | 支持 AND/OR/NOT/IN/NOT IN、状态/时间/标签/优先级条件；错误查询有位置诊断；稳定排序。 |
| A03 | Query 改变后保留人工 I/E；可从历史/被筛除消息中加入，最终 S 与集合公式一致、无越权。 |
| A04 | 批量 boost/drop/tag/restore 预览、提交、诊断与条件撤销；已消费/Drop 默认隐藏且可查。 |
| A05 | 主界面不强制选 Memory/Skill；选择 Message 后进入 Composer，零 Memory、零 Skill 的包可成功导出。 |
| A06 | Memory 与 Skills 独立页面支持发现/版本/来源，推荐不自动加入；不可用可选资源能移除。 |
| A07 | Reference/Compact/Full 模式语义正确；隔离 Chat 无共享文件时 Full 可独立阅读；源变化不改旧包，Copy Filenames 不虚称正文。 |
| A08 | 手工粘贴/直接写回/自动导入共享结果协议，重复结果仅产生一次记录，保留 Relation；完成不等于验收。 |
| A09 | 切换 Focus 时只存在一个活跃段；暂停、重启、修正无重复/负时长；Retro 按当时 Goal 归因。 |
| A10 | MCP/mock 与手工 intake 走同一契约，重复来源幂等；连接失败可降级。 |
| A11 | 低风险 allowlist 才能自动执行；超预算、重复 claim、越权导出和跨域数据注入被拒绝。 |
| A12 | Ranking 可解释、规则 fallback、用户反馈与策略版本可追踪；授权/阻塞不被低分隐藏。 |
| A13 | Result→候选资产→审核→外部引用闭环，未审核不计入已验收资产；时间/错误排序/目标策略可复盘。 |
| A14 | 并发编辑、损坏文件、跨文件部分失败与崩溃恢复有诊断，不覆盖无关数据。 |
| A15 | 合成数据性能实测、无网本地闭环、三目标环境交接 fixture 验证；不可启动的平台诚实手工降级。 |

## 15. 与仓库现有设计兼容

基线：根目录 spec.v0.md（Note、Goal、Task、Session、Portable Handoff）、spec.v1.md（Inbox、Kanban 与共享 Markdown UI）、remy.spec.md（知识库）、retell.md（经验访谈）。Reframe 继承 Markdown、稳定 ID、Context snapshot、执行 Ledger、适用性审核等思想，但它是新模块，不直接覆盖旧仓库规范。

旧 Goal 是有独立内容的 Master Note，与 D02 不同；不自动迁移、删除或丢弃旧内容。适配器将旧 Note 以只读映射或显式导入方式形成 Message/引用，将 Goal ID 映射到标签且保留原引用、目标正文可作为普通 Message 或按需引用 Memory；旧 Task 状态单独映射，旧 Session 保留执行记录。未知/冲突状态输出诊断。旧 Draft/Goal/Task 语义不强行等同。原 repo 文件及接口不在本次设计变更范围。

## 16. 待验证的设计参数

- 初始排序权重和策略是否符合真实处理价值；通过 Retro 小样本校准。
- Query DSL、默认视图近期窗口（建议 14 天）与快捷键是否满足操作习惯。
- UI 技术选型、估算 token 上限、单包大小、自动执行预算由 MVP/真实环境测试决定。
- Memory/Skill Registry 的实际发现与写入接口未在当前仓库中证明，先使用 mock 或显式文件适配。
- Goal 单主标签、复盘周期、数据保留与跨域分类政策需要用户按工作区配置。
- 任何扩展到更多用户、自动跨环境同步或长期持久策略前需独立 ADR 和验收。

以上规格只定义设计与验收，不表示已经实施。开发顺序和退出条件见 [plan.md](plan.md)。

## 17. Validation Harness (pre-product design decision)

用户已确认：正式开发前采用独立 Python 标准库 + unittest + SQLite + just 验证框架，仅使用 Skill Registry 合成数据。Markdown 仍为权威；SQLite 仅为可重建索引。Harness 支持增量/全量同步、确定性消息选择、模拟闭环和手工导入授权的 AI 结果；Closure Contract 在 task 中记录 expected_outcome 与 acceptance_checks。模拟器采用 JSON-in-YAML frontmatter，不改变正式产品的 YAML 协议要求。详见 [Harness README](README.md) 和 [Validation Gates](validation/gates.md)。真实自动化、移植性与收益验证不得以合成结果替代。

## 18. Session-centric 决策优先级

本版第 8–9 节及 contracts/workflow-v1.json schema_version=2 是执行实体的权威定义；其他章节中的 Package 指 Session 输入快照或导出内容，Run 指 Session 内执行记录，Result 指 Session 输出，均不是独立管理对象。原有查询、选择、安全与可移植性验收保持。Harness 旧 runtime 不自动迁移，必须新建合成 sandbox。
