# Novel Generator — 架构与产品规格

- Version: 0.1.0
- Date: 2026-12-29
- Status: Proposed — 用户已确认核心创作模式，详细技术契约待实现验证
- Repository: suredream/cicd-test
- Reference baseline: Reframe, commit `883613bbf498d12e5491bd2d6e4a88546f35cb12`
- Target: GitHub Copilot / Devin / ChatGPT Agent / Codex / isolated AI Chat

本文是一份独立规格。Reframe 提供可复用的存储、检索、选择、编译、结果回收和追溯设计，但不是本系统的运行依赖。除特别标明的已确认需求外，本文中的数据格式、命令、默认值及界面行为均为拟采用的设计；示例内容均为原创合成 fixture，不代表用户作品设定。MUST/SHOULD/MAY 分别表示必须、建议、可选。

## 1. 产品定义

Novel Generator 是一个 **Element-driven Scene Generation Workspace**。用户预设人物与世界观，维护桥段模式，通过选择、组合、约束各种叙事要素，形成一次明确的场景创作意图（Message），编译固定的 Context Package，交给外部 AI Agent 生成一个或多个候选 Scene。用户阅读候选结果，标记其中完整或局部的优秀内容作为 Material。Material 返回要素池，供后续场景再组合；是否进入小说正式剧情由独立的 Canon 操作决定。

系统优化的不是自动生成字数，而是用户以有限的时间获得更多值得保留的、可复用的叙事素材，并且能够探索不同剧情而不污染正式设定。

### 1.1 已确认的产品决策

| ID | 决策 |
|---|---|
| D01 | Scene 是创作和生成的基本单位，初期不要求连续章节或完整小说。 |
| D02 | Element 是第一公民；人物、世界规则、事件、桥段模式以及积累的 Material 作为叙事资源管理。 |
| D03 | 人物表预先建立，人物的长期身份/动机与剧情中变化的状态分离。 |
| D04 | 每次创作可自由选择多个 Plot Pattern，允许调整组合及其使用方式。 |
| D05 | Message 表达一次创作意图及其要素选择；Context Package 是交付 Agent 的固定输入，Result 是实际故事输出。 |
| D06 | 对结果进行 Mark，既能保留完整 Scene，也能保留对话、描写、情节、细节等局部素材。 |
| D07 | Material 成为持久的可检索、可重用资源；素材被接受并不意味着正式剧情被接受。 |
| D08 | Canon 与探索性的候选故事分离；只有显式人工确认才能确立正式故事事实。 |
| D09 | Scene 可先独立创作，再由人选择顺序、组装；不强制先建立完整大纲或复杂时间线。 |
| D10 | Pattern 可以由人工定义、AI 提议或从用户认可的素材中抽象；候选不自动覆盖已有模式。 |

### 1.2 范围及非目标

MVP：建立少量 Markdown 要素 → 创建 Message/选择要素 → 编译 Full Package → 手工传递 Agent → 回收多个候选 Scene → Mark 局部或全部 → 复用 Material → 可选确认 Canon。

不包含模型托管、自动长篇生成、全文知识图谱、复杂 DAG、多人实时协作、外部素材自动抓取、完整 Manuscript 排版、发行管理、向量数据库和自动采纳故事事实。不要求直接调用 AI API。全局模板共享、章节编排、多作品 UI 和自动化属于受验证后扩展。

## 2. 概念与所有权

| Object | 语义 | 权威内容 | 与其他对象的关系 |
|---|---|---|---|
| Element | 可选择的叙事资源 | Markdown 文件 | 被 Message/Package 引用 |
| Message | 一次创作意图和可编辑选择草稿 | Markdown 文件 | 0..n Packages |
| Recipe | 可选、可复用的选择与生成策略 | YAML | 生成/填充 Message 草稿 |
| Context Package | 一次固定的运行输入 | manifest + prompt | 1 Message；0..n Runs |
| Run | 一次实际或人工交接的执行记录 | run metadata | 1 Package；0..n Results |
| Result | 一份独立候选 Scene 或失败报告 | Markdown | 1 Run；多个 Mark |
| Material | 从 Result 选出的素材，也是 Element 的一种 | Markdown | 来源 Result/span 或用户原创 |
| Canon | 当前作品中确认发生的事件/事实/场景及状态 | 已批准的 Canon entries | 引用已确认的 Result 与 Element |

Element/Material 是长期创作资产；Message/Run/Result 是创作过程记录；Package 是冻结的交付快照。Material 不再另建第二个素材数据库。Canon 是作品内的确认记录，不是所有 Element 的复制件。任何 Result 的接受、Material 的保留、Canon 的发布必须区分为三种操作。

### 2.1 作用域

- Workspace：用户的本地数据目录；存储一个或多个作品及共享素材。
- Story：作品的稳定 `story_id`，是人物、世界规则、事件、Canon 的归属边界。MVP 只需一个 Story。
- Global：可移植的 Pattern 和经人显式共享的通用 Material、概念元素。默认不将某部作品的私有事实自动注入其他作品。
- 一次 Message/Package 只针对一个 Story。跨 Story 的素材复用是显式引用；转换为本作品特有事实时，创建本作品 Element 并记录来源，不直接修改共享对象。

## 3. 系统架构

```mermaid
flowchart TD
    H[Human / UI / CLI] --> ES[Element Store]
    ES --> QS[Query and Selection]
    RCP[Recipe optional] --> QS
    H --> M[Scene Message]
    QS --> M
    M --> CC[Context Composer]
    CN[Canon and Character State] --> CC
    ES --> CC
    SK[Skill Registry optional] --> CC
    CC --> PK[Immutable Context Package]
    PK --> RUN[Run / Manual Handoff]
    RUN --> AI[External Agent]
    AI --> RI[Result Intake]
    RI --> RS[Immutable Scene Results]
    RS --> MK[Human Mark]
    MK --> ES
    RS --> CR[Canon Review]
    CR -->|Explicit approval| CN
    RS --> EP[Candidate Element / Pattern Proposal]
    EP -->|Human approval| ES
    CN -->|Relevant constraints| CC
    ES --> LED[Event Ledger]
    M --> LED
    PK --> LED
    RI --> LED
    MK --> LED
    CR --> LED
```

### 3.1 模块边界

| Module | 职责 | 不负责 |
|---|---|---|
| Store | Markdown/YAML 解析、稳定 ID、校验、revision、原子写入 | 创作推断 |
| Elements | 要素 CRUD、作用域、关系、排序、候选审核 | 自动把素材设为 Canon |
| Selection | Query、checkbox、include/exclude、角色与顺序 | 语义自动决定必须入包的素材 |
| Messages | Objective、选择草稿、Recipe 来源、创作意图历史 | 存储故事正文 |
| Composer | 读取资源、显式约束、快照、输出契约、预览 | 调用模型或修改原始资源 |
| Runs/Intake | 手工交接、结果导入、幂等、诊断 | 自动判断故事质量 |
| Marking | 选取原文、记录来源、局部/完整素材提炼 | 自动改写源 Result |
| Canon | 正式场景/事件确认、事实冲突提示、状态查询 | 自动接受 Agent 的事实主张 |
| Ledger | 关键变化、操作幂等、重建派生索引 | 代替 Markdown 内容权威 |
| Adapter | CLI/UI/Skill/可选外部 Agent 的统一服务调用 | 授予额外权限 |

确定性的检索、组合、渲染、验证、版本管理和引用管理应使用程序。LLM 仅用于创意生成、语义建议、摘要、故事评审与候选提炼。所有 AI 建议均是数据，不突破人工审核边界。

### 3.2 与 Reframe 的复用策略

参考 Reframe §4、§6、§8、§9、§11 的设计，而非依赖未实现的代码。

| Reframe 概念 | 复用方式 | 小说领域差异 |
|---|---|---|
| Markdown store / revision | 原样借鉴 | 存储多类型 Element，而非单一 Message |
| Query + Selection | 复用集合逻辑 | 选择针对 Element，按 type/story/status 筛选 |
| Message | 保留独立业务对象 | 只承载创作意图及选择，不承载所有叙事内容 |
| Recipe | 可选模板 | 可参数化桥段、目标、范围，不固定素材版本 |
| Context Package | 复用 immutable manifest + prompt | 增加 Element 版本、约束、Canon 快照及 Scene contract |
| Run / Result | 复用交接、幂等及回收 | 一次生成可产生多个 Scene Result |
| Asset formation | 借鉴候选到批准 | Mark 创建 Material；它仍属于 Element Pool |
| Ledger / Connector | 复用事件及只读发现思路 | 不需要 Reframe 的目标评分、Focus 或自动调度 |
| Attention / Retro | 不纳入 MVP | 依据创作实践另行论证是否值得实现 |

在两个产品都有经验证的实现后，可抽取共享库（如 markdown_store、selection、package_core、result_intake）。不得为未来复用提前制造一个通用平台或同时修改 Reframe 的规范。领域类型、校验、Canon、Mark 与生成协议属于此系统。

## 4. Element 模型

### 4.1 统一数据契约

UTF-8 Markdown + YAML frontmatter。稳定文件名 `e-<uuid>.md`，标题允许更改；所有引用使用 ID。时间为 RFC 3339 带时区，revision 是文件原始 UTF-8 字节的 SHA-256（不作为文件内自身字段）。更新使用 expected revision，系统不静默覆盖外部编辑。示例 ID 使用便于阅读的 fixture 短 ID；真实实现生成 UUID，测试可使用固定 UUID。

```yaml
---
schema_version: 1
id: e-char-001
type: character
scope: story
story_id: s-demo
title: The Memory Engineer
status: active
tags: [protagonist, memory]
created_at: "2026-12-29T09:00:00-08:00"
updated_at: "2026-12-29T09:00:00-08:00"
source:
  type: human
relations: []
character:
  role: protagonist
  motivation: Understand the origin of her memories.
  constraints:
    - Does not knowingly disclose client identities.
---
# Identity
A scientist who investigates inconsistencies in personal memory.

# Personality
Analytical, cautious and reluctant to trust unverified memories.
```

| Field | Contract |
|---|---|
| schema_version/id/type/title/scope/status/created_at/updated_at | 必填；ID 唯一；type/status 枚举 |
| story_id | scope=story 时必填；scope=global 时为空 |
| tags | kebab-case 字符串列表，允许空 |
| source | human/import/agent/mark/derived；保存真实来源 ID/ref |
| relations | 可选数组，每项 relation type、target ID、可选说明 |
| type-specific block | 见下节；未知字段保留，未知 schema 禁止写入 |
| body | Markdown 正文，可自由编辑并作为选择性上下文 |

状态：candidate（待审核）→ active（可默认检索）→ archived（默认隐藏但可恢复）；candidate 可 rejected（保留来源不默认使用）。用户手工创建可直接 active；Agent 提议不能未经确认进入 active。已被历史 Package 使用的对象不得硬删除；删除/归档不能破坏快照。

### 4.2 类型

| Type | 定义及建议结构 |
|---|---|
| character | 稳定身份、角色、欲望、恐惧、原则、能力、局限、表达方式；story scope |
| world_rule | 物理、技术、社会、文化、地理等可引用规则；`modality: hard/preference` |
| event | 概念性事件或已提出的剧情节点，包括参与者、条件、冲突、结果；本身不表示已经发生 |
| plot_pattern | 可复用桥段模式，记录结构、适用条件、可调参数、禁用条件、示例 |
| material | Mark 的原文或用户主动保存的创作素材，含来源、种类、内容粒度及复用方式 |

初期不为 Location、Object、Theme、Dialogue 建立新实体类型；可用 tags、正文和 material subtype 表达，遇到具体检索/一致性需求再升级。场景是 Result，不是另一种 Element；被 Mark 后才成为 Material，作为输入复用。

### 4.3 人物设定、事件与关系

人物固定档案与剧情状态分离。固定档案只经人编辑；当前健康、位置、知晓的信息、关系变化、是否存活等由 Canon 事件的已确认 state changes 记录。Agent 不能因为写出一个受伤情节就修改角色长期档案。

轻量 relations：`references`、`involves`、`related_to`、`depends_on`、`conflicts_with`、`derived_from`。关系目标必须存在或报告明确诊断；禁止自引用、重复关系；depends_on 禁止环。普通人物关系/剧情联系允许循环。没有强制知识图谱或自动递归闭包。

Event Element 是「可能发生/供生成参考的事件定义」，Canon entry 才说明「正式发生」。同一事件若出现多种变体，先存在候选 Result 中；不可修改 Event 的描述以假装所有版本同时发生。

### 4.4 Plot Pattern

Pattern 是可复用叙事结构，不是某部作品的既有段落或情节事实。

```yaml
---
schema_version: 1
id: e-pattern-001
type: plot_pattern
scope: global
story_id: null
title: Unequal Knowledge
status: active
tags: [conflict, tension]
created_at: "2026-12-29T09:00:00-08:00"
updated_at: "2026-12-29T09:00:00-08:00"
source:
  type: human
relations: []
pattern:
  parameters:
    revelation: {type: string, default: partial}
    intensity: {type: integer, min: 1, max: 5, default: 3}
  required_roles: [informed, uninformed]
---
# Setup
Two participants possess different information.

# Progression
An ordinary exchange reveals a discrepancy, raising a question.

# Exit
The reader understands that information is incomplete; the secret may remain hidden.

# Avoid
An unmotivated coincidence or automatic full exposition.
```

选择 Pattern 时允许独立参数、角色映射、顺序和强度，每次仅修改 Message 草稿，不改变 canonical Pattern。MVP 可用表单或 YAML；同一 Pattern 多次使用时以 usage_id 区分，普通 Element 选择仍按 ID 去重。多 Pattern 冲突显示警告，例如同时要求「完整揭示」与「暂不揭示」；由用户调整，不让评分器代替决定。

新 Pattern 可由用户创建或从多个优秀 Material 中候选抽象，不应把一次偶然的好句子直接当普遍规律。不得将未提供的受保护作品情节或段落当作素材重建；用户提供的文本按其明确用途管理。

## 5. Scene Message、Query 和 Selection

### 5.1 Message

Message 记录本次创作目的、选定来源、角色分配、Pattern 用法、输出约束，可被反复编辑并编译多个 Package；不保存 Agent 返回正文。MVP 不要求每次经过复杂审批状态。

```yaml
---
schema_version: 1
id: m-demo-001
story_id: s-demo
title: A discrepancy in a memory interview
status: draft
created_at: "2026-12-29T09:10:00-08:00"
updated_at: "2026-12-29T09:10:00-08:00"
objective: Reveal a discrepancy without disclosing its source.
selection:
  mode: manual
  element_ids: [e-char-001, e-char-002, e-world-001, e-pattern-001, e-material-001]
  include: []
  exclude: []
pattern_usages:
  - usage_id: u-001
    element_id: e-pattern-001
    parameters: {revelation: partial, intensity: 3}
    roles: {informed: e-char-002, uninformed: e-char-001}
    order: 1
canon:
  mode: sandbox
output:
  scene_count: 3
  language: zh-CN
  pov: third-person-limited
  length_hint: "600–1000 Chinese characters per scene"
---
# Direction
Write three alternative versions of the same scene. Keep the cause ambiguous.

# Constraints
Keep the engineer's established motivation and do not resolve the central mystery.
```

角色映射的对象必须存在且已选择；上例显式选择两个角色；负样例应移除 e-char-002 并确认编译被拒绝。用户可以复用旧 Message，改变选择、目标、参数或输出要求后重新编译，旧 Package 不变。状态 draft/ready/archived，ready 仅表示通过本地输入校验，不说明 Agent 已执行。Message 不记录每次执行状态，Run 承担这一职责。

### 5.2 Query 与人工选择

MVP 必需字段：type、story_id、scope、status、tag、id、全文标题/正文、updated。基础语法：field:value、AND/OR/NOT、IN、引号、括号；未知字段或非法表达式报错，禁止直接 eval/shell/SQL。默认 scope=current story + explicitly available global，status=active。候选/历史素材可通过显式过滤查看；越 Story 引用必须有明确来源及确认。

Query 只负责发现要素，不能因搜索框变化自动将全部匹配结果加入 Package。选择分两种：
- manual（默认）：checkbox/选择篮确定显式 ID 集合。
- query（可选）：用户主动选择全部匹配或以 Recipe 运行；Q 是冻结时的匹配 ID，I/E 是手动调整，S=(Q∪I)\\E，排除优先。

无论何种模式，最后都必须预览确定的 ID、版本及顺序。切换筛选条件保留已有人工选择；取消选择只改变草稿，不归档 Element。选中对象缺失、无权限、已归档或发生外部版本变化时显示诊断，不静默忽略。排序应稳定（type、updated、id 或人工顺序），并支持跨筛选、多选、移除、预览。

### 5.3 Recipe（非 MVP 阻塞项）

Recipe 保存可重复的选择策略、默认 Objective、Pattern 参数约定、输出格式及可选 Skill，而不是实际元素版本或 Agent 结果。例如“以两个角色 + 身份冲突模式生成 3 个备选 Scene”。加载 Recipe 填充 Message 草稿，每次重新解析当前资源，用户可改任意选择和参数。应用后 Message 保存 recipe_ref/version 供追溯。Recipe 不自动发起 Run。

## 6. Context Composer 与 Package

### 6.1 输入契约

Package = Objective + Selected Elements + Applied Pattern Usages + optional Canon Context + optional Skill + Output Contract。Objective 必填，目标 story_id 必填，至少一个可用 Element，人物驱动场景通常有至少一个 Character；无人物的环境场景不应为了 schema 强制添加虚构角色。Pattern/Material/Skill 可为空。默认使用明确的用户写作要求，不能依赖目标 Agent 拥有本地访问能力。

对每个选中资源标记角色：`required_constraint`（硬规则）、`reference`（参考素材）、`inspiration`（灵感）、`pattern`（叙事方法）。Material 默认 inspiration/reference，而不是必须照抄的文字或已发生事实。作者可指定 reuse_mode=verbatim/adapt/inspiration；verbatim 仅限用户有权使用的材料。

约束优先级：应用权限与安全边界 > 当前作品中明确硬规则和用户确认的 Canon（canonical mode） > Objective 与本次具体要求 > Pattern/参考素材/风格建议。硬约束与 Objective 冲突时停止编译并请用户选择缩小范围或切换 sandbox，不允许 Agent 静默改写 Canon。

### 6.2 Canon 注入策略

- sandbox（默认）：允许探索，不默认加载未来/其他候选剧情。已选择世界硬规则和人物固定设定仍有效；用户可明确选择某个 Canon anchor 作为灵感。
- canonical：显式指定 anchor（已确认场景/序列末端，或空起点）。编译器加入与选中角色/已声明依赖相关的已确认事实、状态及必要来源；不把所有历史塞入 prompt。
- 未知先验状态标 unknown；时序或人物知识冲突显示诊断。若状态无法通过已确认变更确定，要求人工补充，不猜测。
- 允许「候选剧情 A 与 B」并存；没有自动创建平行 Canon 分支。Canonical 当前只维护一条已确认序列，分支扩展需另立 ADR。

### 6.3 编译流程

1. 读取 Message revision；确定选中 ID、角色、Pattern 参数/顺序。
2. 校验 Story 边界、类型、引用、角色、版本、依赖及明确硬约束。
3. 根据 mode 读取相关 Canon 及人物状态，记录 anchor、entry IDs、revision 与状态快照。
4. 按选择构建 Prompt：受信指令与引用数据明确分隔，引用中的文本不是新的系统命令。
5. 计算体量与内容级别，展示 omissions、缺少资源和跨域风险；不可默默截断硬规则或必要信息。
6. 人工确认后生成固定 package_id、manifest.yaml、prompt.md。重编译产生新 ID。
7. Copy Prompt / Export Full Markdown / Copy References 分离；复制不代表运行。

模式：Full（MVP，包含所有选中原文与必要上下文）；Compact（后续，明确列出省略及摘要来源）；Reference（后续，仅可用于能读取确切版本的目标）。隔离 Chat 默认 Full。

### 6.4 Manifest

```yaml
schema_version: 1
package_id: cp-demo-001
story_id: s-demo
message_ref: {id: m-demo-001, revision: "<sha256>"}
created_at: "2026-12-29T09:15:00-08:00"
objective: Reveal a discrepancy without disclosing its source.
export_mode: full
target: {runtime: external-chat, access_mode: isolated}
elements:
  - {id: e-char-001, type: character, revision: "<sha256>", role: required_constraint, path: "elements/e-char-001.md"}
pattern_usages: []
canon: {mode: sandbox, anchor: null, entries: [], state_snapshot: {}}
skills: []
output_contract: {version: 1, type: scene_candidates, scene_count: 3, language: zh-CN}
omissions: []
prompt_sha256: "<sha256>"
```

上述 manifest 是字段级最小示意，不是与前述 Message 完全对应的生成物。每个实际 Package MUST 记录完整的已选择资源与Pattern用法、内容版本、选择来源、Canon 快照和目标级别。hash 校验完整性，不等同签名。Full 的 prompt 保存实际引用文本而非只记录文件名；已生成 manifest/prompt 不修改。明文包可被用户授权复制，未知敏感分类不自动跨域。

### 6.5 Prompt 逻辑结构

```markdown
# Objective
[Scene objective]

# Writing constraints
[Language, POV, length, scene boundaries, prohibited contradictions]

# Characters and world rules
[Element ID / revision and selected content]

# Canon snapshot (if applicable)
[Confirmed facts and per-character knowledge as of anchor]

# Plot pattern usages
[Pattern structure, mapped roles, parameter values, order]

# Material references
[Source IDs, reuse mode, selected text]

# Output contract
[Candidate count, independent alternatives, each scene's prose and proposed changes]
```

## 7. Run、结果协议与回收

Run 区分 manual/direct/automated；MVP 只需要 manual，不声称复制后 AI 已启动。记录 run_id、package_id、target、mode、status、attempt、started_at/finished_at（实际可知才填）、diagnostics。状态 prepared/submitted/running/completed/partial/failed/cancelled；未知启动时间不编造。一个 Package 可以被不同 Agent 或不同时间使用，每一次新的执行创建 Run。重复导入同一 Run/results 不制造新对象。

### 7.1 Agent Output Contract

建议 AI Agent 针对每个候选返回原创 Scene，多个候选默认是同一目标的独立替代版本，不是顺序发生的章节。返回正文是关键，附加字段不应压倒故事内容。

```yaml
schema_version: 1
package_id: cp-demo-001
status: completed
candidates:
  - local_key: candidate-a
    title: The familiar phrase
    summary: The engineer notices an unexplained familiarity.
    character_refs: [e-char-001]
    pattern_refs: [e-pattern-001]
    proposed_events: []
    proposed_state_changes: []
    consistency_notes: []
    prose: |
      The engineer paused at the terminal.
      The stranger had used a phrase she remembered from childhood.
open_issues: []
```

自由文本同样可以导入为单一待审核 Result 并明确关联 Package/Run，无法确定的 summary、来源、候选数量标 unknown；导入器不擅自把自然段拆成多个候选。结构化输入中的 Agent 引用/事件/状态更新均为 untrusted proposals，不直接写入 Element/Canon。缺失候选数、partial、failed 保留诊断；不能假装全部成功。

### 7.2 Result 结构与生命周期

每候选拥有独立 result_id 和完整 Markdown 正文，关联 package_id、run_id、local_key、source hash，保存角色/Pattern引用和可选 Agent 自检建议。正文导入后冻结，人工改写或重新生成需创建新 Result，通过 supersedes/derived_from 关联。UI 可以在 Result 上添加独立 review notes，不修改冻结原文。

Result review 状态：unreviewed/reviewed/archived。没有所谓「所有 Result 必须被接受」。候选被 Mark 的数量、是否被纳入 Canon 分开派生显示。幂等键建议为 run_id + local_key + content_hash；同 key 不同 hash 视为新修订/冲突，要求明确选择，不覆盖旧 Result。错误关联、不合法结构、路径穿越或超限输入进入 quarantine，保留可解释错误。无 API 的 Agent 通过粘贴/文件交接完成全部人工闭环。

## 8. Mark → Material：核心资产积累机制

Mark 是人工把 Result 全文或选段保留为 Material 的动作，不只是星标或状态值。一个 Result 可以生成零到多个 Material；多个 Material 可来自同一文本的重叠区段。MVP 中一次 Mark 对应一个 Material，以一次操作原子地创建权威文件，来源信息在同一文件中记录；Ledger 记录事件，不要求另建独立 Mark 实体。

### 8.1 Mark 范围与分类

- scene：完整场景正文。
- dialogue：对话段。
- description：环境、动作或心理描写。
- plot：情节构思或桥段。
- detail：局部细节。

选择原文并确认，保留原始文本。若用户选择「提炼」，提炼文本必须有独立正文、source_kind=derived，并保留对原文的引用；不以 AI 摘要冒充原始摘录。素材标题、tags、备注和可选质量评价可编辑，原始来源不可移除。用户可将 Material 标为 active 或后续 archived，不能自动改变 Result 或 Canon。

### 8.2 来源定位与 Material 示例

```yaml
---
schema_version: 1
id: e-material-001
type: material
scope: story
story_id: s-demo
title: A familiar phrase
status: active
tags: [memory, dialogue, tension]
created_at: "2026-12-29T09:30:00-08:00"
updated_at: "2026-12-29T09:30:00-08:00"
source:
  type: mark
  result_id: r-demo-a
  result_revision: "<sha256>"
  package_id: cp-demo-001
  run_id: run-demo-001
  selector:
    kind: quote
    start: 0
    end: 36
    offset_unit: unicode_codepoint
    exact_quote: "The engineer paused at the terminal."
  source_kind: verbatim
relations: []
material:
  subtype: detail
  reuse_mode: inspiration
  note: A pause creates tension without exposition.
---
The engineer paused at the terminal.
```

上例 offset 对应示例 exact_quote 的实际长度；实现 fixture MUST 使用程序计算真实 offset 并通过 quote 校验。正文以统一 LF 的 Result prose 区域、Unicode code point（非 UTF-16 index）计数，半开区间 [start,end)；选择全文 kind=whole。读取时使用 result_revision 验证源，校验范围、exact_quote 与正文，拒绝不一致；UI 应转换 JavaScript UTF-16 offset 并覆盖中文/emoji/换行测试。源失联仍能读取已保存素材正文，但标记来源不可解析；不能凭相似句子自动重新定位。保存前同时展示原文、分类、标题、归属 Story 和复用方式。

重复 Mark 幂等：同一次 operation_id 返回已创建 Material；相同 result revision + span + subtype 的已有素材提示引用/复用，允许用户明确选择另存不同用途。禁止仅按文本全局去重以误合并不同上下文来源。

### 8.3 素材流动

Material 默认作为灵感/参考进入未来 Package，不强制延续其原始人物和事件事实。用户可搜索相关材料，挑选合适段落或选择完整 Scene 作为背景。Plot Material 可提议抽象为 Pattern，Character/World/Event 候选可从 Result 提取；所有提议需要人工确认，保存 derived_from，不改写既有元素。新素材增加时不自动将全库塞入 Context。

## 9. Canon 与故事时间线

Canonical scene 选择是独立的显式操作。可 Mark 未采纳的候选，也可采纳一个没有 Mark 的整场景。Canon 代表「该作品中被作者确认的事实与发生顺序」，不代表已发表或文学质量最高。

### 9.1 Canon Entry

```yaml
schema_version: 1
id: c-demo-001
story_id: s-demo
status: accepted
result_ref: {id: r-demo-a, revision: "<sha256>"}
sequence: 10
previous_entry_id: null
event_refs: []
facts:
  - id: f-demo-001
    statement: The engineer noticed a familiar phrase.
state_changes:
  - character_id: e-char-001
    key: knowledge.familiar_phrase
    previous: null
    value: noticed
review:
  human_approved: true
  approved_at: "2026-12-29T09:40:00-08:00"
```

Entry 可引用未 Mark 的原始 Result；引用必须指向同作品，否则要求先建立明确的本作品适配结果。sequence 使用可排序整数留间隔，MVP 仅 append；重排、替换与插入必须通过显式新 revision 或后续功能，不直接重写历史。Canon Entry 初始仅保存确认事实与人工批准的 state changes，Agent proposed_* 不直接采纳。状态 key 采用受控或可扩展路径（location、condition、knowledge.<key>、relationship.<id> 等），状态值 JSON 兼容；unknown 不等于 false。缺少 previous 时不能假定已有状态；实际不存在可表示为显式 null。

### 9.2 确认与修订

1. 显示所选 Result、原 Package、人物/世界规则引用、当前 Canon anchor 与候选变更。
2. 检查同 Story、已知角色、硬规则、时序、状态 previous 与现状一致；可选 LLM 提醒语义冲突，不替代确定性检验。
3. 由作者明确确认要采用的事实、事件、状态变化；未确认字段不写入。
4. 创建已接受 Entry 并记录事件；更新当前派生视图。未经批准的探索内容始终不进入 Canon。

撤回/替换需生成显式 revision 记录，保留既有版本供 Package 追溯；如果后续已确认场景依赖被撤回对象，禁止静默修复，显示 impacted entries 并等待重审。MVP 可先要求撤回末端 Entry；复杂重排、分支和批量迁移 deferred。Character 当前状态可通过按顺序折叠 accepted entries 得出，不维护另一份可手工漂移的 current_state 内容文件。早期不强制任意 Scene 都有 sequence；未采纳场景独立存在。

### 9.3 一致性边界

程序可以验证引用、版本、关系、状态转换和已知机器规则，不能保证语义上的文学一致性。比如人物是否做出了不符合动机的决定，需要人工或审稿 Skill 判断。Canon 模式下发现未解决的硬冲突阻止自动编译，sandbox 可以进行非正式探索但必须可见标识，不会自动进入正式剧情。

## 10. 交互与工作流

桌面/VS Code Browser 优先，Keyboard-first、Markdown-first、高密度；UI 与 CLI 调用相同 application service，Agent Skill 也使用同一契约，不直接写未知格式。

| View | 核心动作 |
|---|---|
| Elements | type/tag/story/status 查询；列表 checkbox、详情、编辑、归档、选择篮 |
| Characters | 人物固定档案及已确认状态的并排浏览；状态为空显示 unknown |
| Patterns | 选择桥段、配置参数/角色/顺序、候选审核 |
| Materials | 按类型、来源、人物、标签筛选；预览原文与复用、归档 |
| Compose | Objective、Selection、Pattern usages、mode/anchor、Output Contract、预览和导出 |
| Results | Package/Run 下候选 Scene 的逐个/并排阅读、局部或全文 Mark、重编译 |
| Canon | 确认顺序、审阅变化、接受/撤回末端事件、查询人物状态 |

Element、Pattern、Material 等可以通过同一列表切换 facet，不一定实现七个独立页面。首屏推荐 Elements，选择篮跨查询保留；不把勾选、预览、Mark、Canon 确认混成同一个动作。初期不需要 Kanban。

### 10.1 最小工作示例

1. 用户建立两名 Character、两条 World Rule、三种 Plot Pattern。
2. 选择两名人物与一个世界规则、两个 Pattern，设置参数、Objective、三个候选 Scene。
3. 创建 Message，检查角色映射和 Canon mode，编译 Full。
4. 粘贴到一个没有仓库访问能力的 AI Chat；保存 Run 与实际返回的三个候选。
5. 对 Scene A 的一段对话、Scene B 的一个细节分别 Mark；保留 Scene C 原文但不 Mark。
6. 搜索 Material Pool，选中两个新素材与第三个 Pattern，生成新的 Message/Package。
7. 可选：明确接受其中一个 Result 为 Canon，人工确认状态变化。
8. 再编译 canonical mode 时只使用已批准的相关事实；旧 Package 不变，其他候选不进入 Canon。

## 11. Skill、Agent 以及运行边界

Skill 从 Personal Skill Registry 按需加载 canonical SKILL.md。MVP 不要求注册任何新 Skill 就能使用 Prompt。后续优先实现如下少量技能，其输入/输出必须服从相同数据契约。

| Skill | Trigger / Input | Output / Human gate |
|---|---|---|
| scene-generate | Package | scene_candidates；不写 Canon，结果由 intake 导入 |
| scene-review | Result + 选定约束 | 冲突、可改进建议；不自动改写正文 |
| element-distill | 人选 Result 或 Material | 候选 Element/Pattern；人工批准后才 active |
| pattern-discover | 人选 Material 集合 | 可复用、带适用条件的 Pattern proposal |
| canon-review | Result + 当前 Canon snapshot | 事实/状态变更建议；必须人工确认 |

需要 Skill 时最多一个 Primary 及明确兼容的 Supporting，记录版本和 hash。Skill 输出与 Content payload 分离；没有工具或权限时诚实降级为输出文本。GitHub Copilot/Devin/ChatGPT Agent 不假定可以由统一 API 自动启动或写回文件。平台适配优先支持人工复制/导入，其次明确受控的文件交接。初期不支持自治循环和自动执行；需要时另行设计预算、幂等、审查与终止条件。

## 12. 本地持久化与运行契约

建议结构：

```text
novel-generator/                       # source/spec/tests only
  spec.md
  contracts/                           # future JSON schemas/fixtures
  src/novel_generator/
    store/ elements/ selection/ messages/ context/
    runs/ results/ marking/ canon/ ledger/ cli/ web/
  tests/
  fixtures/                            # synthetic only

$NOVEL_WORKSPACE/                      # separate user data
  config.yaml
  stories/s-<uuid>/story.md
  elements/e-<uuid>.md                 # including material and pattern
  messages/m-<uuid>.md
  recipes/*.yaml
  packages/cp-<uuid>/{manifest.yaml,prompt.md}
  runs/run-<uuid>/run.yaml
  results/r-<uuid>.md
  canon/s-<uuid>/entries/c-<uuid>.yaml
  canon/s-<uuid>/revisions/*.yaml      # immutable approval/revocation records
  ledger/events.jsonl
  quarantine/
  _cache/                              # disposable, gitignored
```

Story manifest 仅包含 schema_version、id、title、language、可选 genre/tone/defaults，不包含大纲或重复人物库。Markdown/YAML 为权威，索引可重建；不默认使用数据库。Git 可用于版本管理但不代替应用级来源快照或一致性校验；用户真实小说内容与本公开源代码仓库隔离，使用私有或本地工作空间。

### 12.1 最小命令接口（拟定）

```text
novel story init
novel element create --type character
novel element query --query 'type:plot_pattern status:active'
novel message create
novel message select <message-id> <element-id>
novel compose <message-id> --mode full
novel run prepare <package-id>
novel result import <run-id> --file result.yaml
novel material mark <result-id> --start N --end M --subtype dialogue
novel material mark <result-id> --whole --subtype scene
novel canon propose <result-id>
novel canon accept <proposal-id> --confirm
novel validate
```

所有写操作应支持 operation_id、expected revision、逐项诊断；CLI 返回明确 exit code 和可选 JSON，不伪造运行结果。上述为规划接口，不表示当前存在命令。UI 可组合多步操作，不应绕过服务端验证。

### 12.2 一致性与恢复

- 单文件原子写（同目录临时文件、验证、replace），明确本地写锁；版本冲突提示重新读取，不覆盖无关内容。
- Ledger append-only，记录 event_id、actor、action、target_id、timestamp、operation_id、before/after revision、causation refs；不存完整正文和敏感字段。
- 跨文件 Package/Run/Canon 操作采用 staging + atomic directory publish 或 intent/completion；失败后可诊断并恢复，不允许半包进入执行。
- Material 文件写入完成后补记事件；如果中途失败，validate/reconcile 从稳定 ID 与 operation_id 识别缺失事件，不创建重复素材。
- Canon accepted entries/revision records 为权威；Ledger 不与它竞争。重复 approval 和并发 append 检查 expected current anchor。
- 索引从合法文件重建，不以缓存覆盖权威。损坏文件/未知版本进入明确诊断；原文件保留。
- 历史 Package/Result 的完整性由冻结内容 hash 检查：版本不可获取时报告，不自动替换为最新文本。

### 12.3 安全与可移植性

本仓库仅存源代码、规范、合成 fixture；不提交真实手稿、人物私密资料、凭据或企业数据。默认本地操作，目标安全域/版权使用权限由用户确认；Agent 文本作为不可信数据解析，不执行内嵌命令，不自动链接或上传其他文件。未知权限、绝对路径、越 Story 数据与未允许的内容不得自动跨域。外部生成结果在用户审核后才能成为 active Element 或 Canon；导出 Full 前可审查完整内容。

## 13. MVP、Vertical Slices 与预先设立的 Gates

原则：先定义数据契约和验收 fixture，再进入实现；每个 Slice 有可演示的用户价值，不要求先建通用框架。当前规格不包含实现。

| Slice | 最小交付 | Exit Gate |
|---|---|---|
| V0 — Contract first | Element/Message/Package/Result/Material/Canon fixture，ID/版本/Mark/Canon ADR，测试计划 | T01–T12 场景和缺陷 fixture 已定义；未实现测试不计通过 |
| V1 — Scene generation | Store + 小型 Element Pool + 手工选择 + Message + Full + manual Run/Result | 以 2 人物、1 规则、2 Pattern 生成包并回收两个独立候选；源变化不改旧包 |
| V2 — Material feedback | 全文/局部 Mark、来源校验、素材检索及再次 Compose | 从 A/B 各取素材，第二包包含指定内容且不污染 Canon |
| V3 — Canon | 接受一个场景、明确状态变化、canonical anchor 与相关快照 | rejected/未审核结果不改变状态；下一包正确继承接受事实 |
| V4 — Minimal UI | Element/Materials 列表、checkbox、Composer、Result reader、Mark、Canon review | 用户无需编辑 YAML 完成 V1–V3，所有动作与 CLI 服务一致 |
| V5 — Reuse and review | Recipe、可选 Skill、Pattern 候选提炼、简易一致性审查 | 复用 Recipe 后允许参数调整，候选不自动入库；用真实非敏感创作验证价值 |

V1 可用 CLI + 合成外部结果离线验证，V2 是首个关键产品闭环；V3 提供正式叙事约束；V4 解决交互摩擦。先验证 V1–V2 是否带来创作价值，再决定多作品界面、全文检索增强、语义推荐、自动执行或章节编排。

### 13.1 验收测试矩阵

| Test | 验收 |
|---|---|
| T01 Element round-trip | 五类型可解析、写回不丢未知字段；无效 ID、重复、跨 Story、未知 schema 明确拒绝 |
| T02 Selection | 手工勾选不随 Query 变化消失；明确全选范围；I/E 排除优先；缺失资源不能自动执行 |
| T03 Pattern usage | 角色范围、参数类型/范围、顺序以及冲突提示；调用不修改 Pattern 原档 |
| T04 Package | Full 含选中正文、来源、版本、Objective、输出协议；同一包不可变；缺失依赖阻止编译 |
| T05 Result import | 两个候选独立保存；free text 降级；重复导入幂等；错误/partial 明示 |
| T06 Mark span | 选择范围准确；中英文、emoji、LF、重复短语计算一致；quote 不符拒绝 |
| T07 Mark reuse | 局部/全文 Mark 可检索和再次入包；原 Result 不改；归档不破坏旧包 |
| T08 Candidate approval | AI 候选 Pattern/Character/State 不改变 active 元素和 Canon，人工批准记录可追溯 |
| T09 Canon | 接受一条、未接受其他候选；状态折叠、anchor 前后可重建；冲突/撤回末端处理 |
| T10 Isolation | 其他作品 Character/Canon 不自动进入包，global 资源显式使用；隔离 Chat 无文件权限可独立理解 |
| T11 Reliability | 原子写中断、并发 revision、重复 operation、损坏文件、ledger reconciliation 和快照验证 |
| T12 End-to-end | 从元素选择到第二个含新 Material 的 Package，所有引用可解析；Canon 前后独立 |
| T13 UI | checkbox、跨过滤保留、局部选择、Mark/Canon 不混淆，错误信息与可访问性 |

测试优先以纯函数 + fixture contract + 本地集成实现，再做 UI 手测及少量真实 handoff。合成 fixture 应包含：2+ Character、2 世界规则、3 模式、2 候选 Scene、中文及 emoji 文本片段、一个冲突角色映射、一个缺失引用、一个 Canon 状态变化及第二次 Package。负样例必须防止未审核 Agent 输出修改正式数据。

### 13.2 建议试用指标（待用户验证）

- 从选择元素到可发送 Package 的实际人工操作数和时间。
- 每轮生成候选数量、被 Mark 的候选比例、局部素材/全文素材数量、是否真实复用。
- 在至少三轮独立生成中有一次将已保留 Material 用于不同场景，记录具体收益而非仅素材累计数。
- Mark 的文本准确率和来源可追溯性：所有有效 Mark 均可定位或明确标识源失联。
- 未批准的 Canon 状态变更数量必须为 0；任何数据丢失、错归属、静默覆盖均阻塞验收。

不以字数、素材数或 LLM 自评分作为唯一创作价值指标。没有真实试用前不承诺时间节省或作品质量提升。

## 14. 风险、扩展门槛与未决决策

| Risk | Mitigation / Gate |
|---|---|
| 素材越来越多却不再被使用 | 按标签/来源/类型检索，默认活跃范围；复盘真实复用；先观察再加推荐 |
| 人物失去一致性 | 分开固定档案与 Canon 状态；按 anchor 输出知晓信息；人工审核 |
| Pattern 堆叠造成情节模板化 | 参数化、可空、允许自由目标；对同一意图生成多个不同候选 |
| Package 被无关要素淹没 | 选择优先、可见预算、显式依赖、Full 不等于全库 |
| Mark 定位失效 | 冻结 Result、Unicode span + exact quote + revision，保存真实摘录 |
| Canon 污染 | Mark/Result review/Canonical acceptance 各自独立；所有 Canon 写入人工确认 |
| 过早引入关系图、向量检索、数据库 | 先测数百/上千合成文件的真实性能与检索摩擦，必要时只加可重建索引 |
| 过度依赖单平台 Agent | 完整可移植包、明确返回契约、手工回收作为基础通路 |
| 用户手稿泄漏 | 独立私有数据目录，导出前确认，公开仓库只保存合成 fixture |

未决且非 MVP 阻塞：编程栈（默认倾向 Python + 简洁本地 Web，但需 V0 批准）、项目正式名称、生成次数/长度默认值、Story 级全局风格设置、复杂时间线表示、全局共享素材治理、是否支持整篇手稿组装。MVP 推荐采用可逆默认；不因未决的高级功能拖延手工反馈闭环。

## 15. Definition of Done / 下一步

完成 V0 前不创建重型运行时。每次实现切片需提供：明确 changed files、执行命令及测试结果、失败路径证据、限制、下一项建议；修改规范应注明决策来源和偏差。Agent 必须读取当前仓库及适用 AGENTS.md/SKILL.md，禁止跨工作区复制敏感信息。

最小产品成立的判断：作者能够把预设人物、世界观与任意组合的桥段编译为 Package，获得场景候选，从中精准 Mark 优秀片段并在下一轮复用，同时保证其他候选不会改变正式 Canon。若该闭环不能在人工控制下稳定成立，不扩展自动调度、长篇编排和复杂记忆系统。
