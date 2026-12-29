# Reframe — 开发计划与验收路线

- 版本：0.2.0
- 日期：2026-12-29
- 状态：待执行；本次交付仅为设计文档
- 规范：[spec.md](spec.md)
- 目标分支：feature/reframe
- 执行环境：VS Code/GitHub Copilot、Devin、ChatGPT Agent/Codex
- 策略：Discover → Design → Review → Implement → Test → Register → Iterate

本文是实施路线与 Agent 任务边界，不是完成证明。每个阶段只有经测试与人工评审才标记完成。所有工期、数据规模和性能目标为初始计划值，需在原型运行后校准。

## 1. 实施目标与原则

首要问题不是能否建立大型 Agent 自动化，而是能否让用户在繁杂信息中迅速选择一组 Message，在必要时组合 Memory 与 Skill，并交给独立 Chat 处理，回收结果且留存上下文。最小核心闭环必须早于 MCP、语义排序和长期 Memory 自动处理。

优先实现确定性协议与操作；使用本地文件，无需模型服务和数据库才能运行。复用已有 V0/V1 的 Note、Context、Session 设计思想，不破坏原有文件和契约。技术决策按最小可行方式记录 ADR；不因将来可能扩展而先建复杂基础设施。

### 1.1 交付与 MVP 定义

MVP = P0 + P1 + P2 + P3 + P4（含最低 Focus/Retro）。它应可以实际用于完成自身一次设计迭代：
1. 手工 Capture 若干真实但非敏感的 Message。
2. 查询、人工覆盖、批量处理和组合。
3. 从 Messages 进入 Composer，在不选 Memory/Skill 或任选它们的情况下编译一个独立 Prompt。
4. 在没有源文件/MCP 通路的 Chat 处理，手工导入结果并追溯。
5. 记录 Focus，消费消息，形成至少一条可验收资产引用或资产候选。
6. 复盘是否降低了人工筛选/上下文准备成本。

P5–P8 为后续增强，必须分别通过退出门槛才进入自动执行。P4 的基础 Retro 不依赖语义排名、自动资产写入或 MCP。

## 2. 里程碑总览

| Milestone | 目标 | 依赖 | 计划投入（人日，粗估） | 验收 |
|---|---|---|---:|---|
| P0 | 范围冻结、协议 fixture、工具选型 | 设计评审 | 1–2 | 关键 ADR、合成测试数据、现有规格兼容决定 |
| P1 | Markdown Store + CLI + 生命周期 + Ledger 基础 | P0 | 2–4 | A01、A04 的 CLI 子集、A14 基础 |
| P2 | Query/Selection + 消息主界面 | P1 | 3–5 | A02–A04、A15 查询/交互子集 |
| P3 | Context Composer / Memory & Skill 页面 | P2 | 3–5 | A05–A07 |
| P4 | Result 回收 + Focus + 基础 Retro | P3 | 3–5 | A08–A09 手工闭环、A13 基础、A15 |
| P5 | Intake adapters / MCP mocks + Direct receive | P4 | 2–4 | A08、A10 |
| P6 | Attention Engine / Feedback | P2、P4 | 2–4 | A12 |
| P7 | 受控 Automation 与 Agent adapters | P5、P6 | 3–5 | A11、A08 自动化、A15 平台适配 |
| P8 | Asset/Memory 提炼、Recipe 与复盘增强 | P4、P6；自动流转需 P7 | 2–4 | A13、Recipe 回归、资产追溯 |

总计初步估算 21–38 人日，MVP 12–21 人日；不包含组织配置审批、真实外部 Agent 连接可用性排查或用户等待时间，也不是承诺排期。优先按可验证结果而不是日历推进。必要时将 Recipe 基础功能提前到 P3，不阻塞首次手工闭环。

## 3. Phase 0 — 设计冻结与工程基线

### 任务

| Task ID | 内容 | 交付物 |
|---|---|---|
| P0-01 | 评审 spec.md 中 D01–D11、A01–A15；确认非目标 | 评审记录，重大歧义列入 open decisions |
| P0-02 | 对比根目录 spec.v0.md/spec.v1.md、Remy/Retell 规范；确定只读映射而非迁移 | 兼容 ADR、旧 Note 例子 |
| P0-03 | 定义 Message、relation、selection、package、event、result、connector 的 schema/fixtures | contracts/、fixtures/valid、fixtures/invalid |
| P0-04 | 选定 Python/YAML/parser/test/UI 最小栈；显式 workspace 配置、lint/test 命令 | ADR、README、pyproject、justfile（如采用） |
| P0-05 | 威胁模型、数据边界、隔离 Chat 模型、平台能力矩阵、测试数据约束 | security ADR、平台 capability fixtures |

验收：协议样例可用来编写独立 Store/Query/Composer 测试；没有真实私有或企业数据；所有旧根目录规范不变。若缺少技术选型，由用户批准最小默认栈；未决非阻断问题明确留档。

## 4. Phase 1 — Message Store、CLI、事件记录

### 任务

- P1-01：YAML Frontmatter round-trip parser；稳定 m-UUID，类型/状态/时间/标签校验；保留未知字段与正文。
- P1-02：安全目录 IO 与 revision/hash；原子单文件写与写锁；无效路径、未知 schema、损坏文件诊断。
- P1-03：CLI capture/read/list/update/validate；手工和 Skill 使用统一应用服务。
- P1-04：status/attention 分离；Drop/consume/restore；运行中 Drop 需警告；历史检索。
- P1-05：统一 event ledger（append-only）、operation_id、expected revision、重复操作处理；批量失败返回逐项结果，预留可恢复 intent/completed。
- P1-06：fixture 单元测试和崩溃/外部编辑测试，确保元数据往返、软删除、并发版本冲突。

退出条件：无 UI 情况下完成创建→读取→更改→Drop→恢复；文件保留；两次独立写操作不能无声相互覆盖；同一 event/operation 不重复发生。A01/A04/A14 基本场景必须通过。

## 5. Phase 2 — Query、Selection、主界面

### 任务

- P2-01：实现 Query tokenizer/parser/evaluator（先确定性 AST，禁止用 eval 或拼 SQL）；覆盖 AND/OR/NOT/IN/NOT IN、括号、比较、短语、时间和默认 scope。
- P2-02：Selection resolver，持久化 Query/I/E 草稿或显式选择快照；测试 S=(Q∪I)\E、排除优先、跨查询/分页保持、权限不足/缺失引用。
- P2-03：稳定排序及基本 priority override，授权/阻塞单独通道；提供默认规则，不接模型。
- P2-04：Message 列表 UI、搜索框、快速筛选、全选范围、展开正文、历史/Drop 查询、来源/关系显示，支持 keyboard-first。
- P2-05：Selection basket；Add outside query 独立检索；Manual/Match/Excluded 反馈；清空和恢复交互。
- P2-06：批量预览、Boost/Lower/Drop/Tag/Restore；提交时冻结 ID+revision，返回逐项结果及可逆条件。人工和 triage Skill 使用相同接口。
- P2-07：本地性能测量和 UI 手动测试，1k 合成消息、错误查询、跨页选择、并发外部编辑。

退出条件：只用主界面可将被查询排除的历史 Message 加入 5 条选择篮，切换 Query 不丢失人工加入/排除；批量操作明确范围且保留历史；无 AI 服务时仍完全可用。A02–A04 全通过，性能未达标则先 profiling、修复或以书面理由调整目标，不直接引入数据库。

## 6. Phase 3 — Context Composer 与可选 Memory/Skill

### 任务

- P3-01：定义 package manifest、固定快照、Objective/Output Contract、资源 ID/版本/hash、内容模式；支持无 Memory/Skill。
- P3-02：Composer UI：从 Messages Selection 进入；消息为主体，Memory/Skill 折叠可选，推荐不自动添加；预览、选择目标 access_mode、导出或复制。
- P3-03：选择与版本校验；Copy Filenames、Reference、Compact、Full。Full 需真实正文与可独立阅读的任务指令；Compact 标记省略与来源；Reference 在隔离 Chat 提示/阻断自动执行。
- P3-04：本地只读 Memory/Skill connector 与 mock，独立的 Memory、Skills 管理页面；查询/详情/来源/版本/状态，外部写能力不存在时生成提议。
- P3-05：Skill primary/supporting 兼容性、依赖与工具能力检查；输入内容与受信指令分区；分类/secret/path 预览、跨域确认、超预算与缺失拒绝。
- P3-06：Packages 历史页；复用/重新编译产生新 ID；已生成的 prompt 和 manifest 不变；必要的 Recipe 保存/加载可作为增量。
- P3-07：对比 Reference/Compact/Full 的黄金文件测试，固定输入时输出确定性；模拟目标 Chat 只有导出文本，无任何源 Repo 权限，验证目标、源内容、可选资源及返回协议完整。

退出条件：A05–A07。手工演示选择 3 条 Message、不选择 Memory/Skill 导出 Full；再单独选择 Memory、Skill 比较输出，不应影响原始 Message；更改源后旧包哈希不变。推荐缺失时纯 Message 导出不失败。

## 7. Phase 4 — 手工执行闭环、Focus 与 Retro

### 任务

- P4-01：运行记录（run_id/package_id/mode/target/status）；manual handoff 不假装 Agent 已启动。
- P4-02：Result importer：粘贴自由文本或结构化结果；package/source 绑定、幂等键、错误/partial、关系和原始消息详情；验收需显式 action。
- P4-03：Focus Timer：单活跃段、切换结算、手工暂停/恢复、异常重启与校正；Ledger 按当时 Goal 归因。
- P4-04：基础 Retro：按周/月/任意日期统计时间、消息消费、已验收资产引用、人工优先级反馈，明确 unknown 数据。基础资产登记支持人工审核与引用，不要求自动 distill。
- P4-05：执行一次 Reframe 自身的真实非敏感设计任务，记录实际准备时间、外部 Chat 耗时可知性、验收结果、反馈。
- P4-06：整理使用指南、回归测试、修复摩擦；完成 MVP review。

退出条件：A08 手工、A09、A13 基础、A15 相关项。完整链路可在网络断开时进行本地操作；外部 AI 执行当然需要其实际可用环境，模拟 Chat 结果可离线回归。人工时间统计与段记录吻合，未审核结果不会标记 task 完成或计资产。

### MVP 试用脚本

1. 准备 20 条合成 Message（不同标签、状态、重复来源、历史）。
2. Query/tag not in 排除至少一条，人工重新加入；排除另一条命中消息。
3. 执行批量 boost 和 Drop 后恢复，查看 Ledger。
4. 选中三条进入 Composer，零 Memory/Skill 导出 Full；再次用 optional Memory/Skill 编译不同 Package。
5. 在一个无源工作区访问的 AI Chat 中粘贴 Full，要求合并设计及引用 Message ID；不要求访问本地文件。
6. 回填 result，查看原消息关联，重复导入验证幂等；评审并登记实际资产引用或候选。
7. Focus A→B→stop，核对累计时间；生成一个日期区间 Retro。
8. 记录人工操作步骤、搜索误差、准备时间、实际价值和阻塞，决定是否进入 P5–P8。

Suggested exit metrics（非已测）：选择/导出流程明显低于原手工复制的步骤与时间；至少一次真正有用的跨 Chat 处理且能复现来源；任何不可恢复错误、越权输出、数据丢失均阻止退出。性能见 spec.md §13。

## 8. Phase 5 — MCP Intake、适配器及 Direct Result

- P5-01：稳定 intake schema、来源键/版本/hash、重复检测、quarantine。
- P5-02：MCP mock：GitHub Issue/PR、会议记录、知识变化、定时信号；重复、乱序、缺失字段、超时、权限错误 fixture。
- P5-03：SDK/CLI adapter 接收统一事件；MCP 只读能力发现与配置，数据通路不可用即降级。
- P5-04：Agent 通过约定 Markdown 目录写回 Result；监听或显式 import，避免同时读取未完成写入，结果幂等、验证路径/签名或内容版本信息。
- P5-05：逐个验证已配置的真实连接器（需要用户授权），不得承诺未验证的 webhook 或启动能力。

退出：A10、A08 direct；同样来源事件不能重复产生任务；新 revision 可追溯；重复结果只生成一条，失败不影响本地手工工作流。

## 9. Phase 6 — Attention Engine 与反馈

- P6-01：规则分数、Goal tag policy、时间衰减、独立风险/授权通道、人工 override；可解释评分与稳定 fallback。
- P6-02：低成本候选筛选与缓存；按消息 revision/policy revision/评分有效期增量重评。
- P6-03：可选 LLM scorer contract，合成 fixture 评估理由、分数范围、缺失处理；不因模型输出授予权限。
- P6-04：显式反馈记录 accepted/delegated/dismissed/boost/lower/missed/asset accepted；Retro 提议权重与目标聚焦策略。
- P6-05：用真实非敏感小样本手工排序作为参考，比较 top-k relevance、漏报、准备时间、误排序，不将点击等价于价值。

退出：A12；评分服务失败仍能完整排序；审批/重大阻塞永远可发现。自动调权不在本阶段默认范围，先提建议经用户确认。

## 10. Phase 7 — 受控 Automation 与 Agent 适配

- P7-01：Policy allowlist、审批事件与 scope、权限边界、拒绝原因；静态配置不存凭据。
- P7-02：Dispatch claim、幂等键、operation/run 状态、取消、timeout、有限重试/退避、并发和预算限制。
- P7-03：消息结果自动接收与后续 Skill 触发，causation chain、深度/数量限制、禁止自触发循环。
- P7-04：GitHub Copilot/Devin/ChatGPT Agent capability matrix，先验证人工/文件交接，不具启动 API 则 manual；有授权能力的适配器才接真实执行。
- P7-05：隔离 workspace / branch / worktree 约束，mock 与真实环境测试分离；企业环境诊断只能通过合规的抽象记录或合成 fixture 回流。
- P7-06：故障注入：重复事件、多消费者竞争、断电、超预算、未知运行状态、权限拒绝、伪装成指令的 MCP 内容。

退出：A11、A08 automated、A15。无 allowlist 不运行；非批准写入/跨域传输被拒，重试不会重复产生外部副作用（无下游幂等能力时，状态不明须 Human reconcile）；用户能够停止链路并查看原因。

## 11. Phase 8 — Asset、Memory 与 Recipe 扩展

- P8-01：候选资产/Memory 提炼契约与 review；复用 Retell/Remy/Retro 的输入输出约定，先消费真实可用接口或生成建议。
- P8-02：Memory scope、status、source、version、expires_at、supersedes；候选/过期默认不注入，审核与历史复查。
- P8-03：Recipe Registry 保存 Query、I/E、可选 Memory/Skill、Objective、输出模式与契约；重复运行重新求值，Package 固定。
- P8-04：增强 Retro：Goal 标签继续/暂停/放弃建议、按投入/实际资产/错误筛选报告、比较策略版本，人工确认。
- P8-05：记录资产引用的可用性，避免重复统计，验收后才计数；Skill 使用历史可反馈到独立 Registry 的现有契约（若不存在先提案）。

退出：A13；真实可定位资产至少一条，候选与已验收清楚分离；Recipe 可复用但不会自动带入过时 Memory；外部 Registry 不被未经授权改写。

## 12. 测试矩阵、验证与完成标准

| Test | 覆盖 | 方法 |
|---|---|---|
| T01 | A01、A04 | Markdown round-trip、未知字段、状态转移、软 Drop、批量版本/恢复 |
| T02 | A02 | Query AST fixtures、优先级、集合运算、错误位置、相对日期固定时钟 |
| T03 | A03 | I/E 覆盖、跨 query/pagination、全选范围、deleted/missing ref、权限 |
| T04 | A05、A06 | UI/服务测试，Memory/Skill 都空、单独选、来源不可用、独立页面 |
| T05 | A07 | Golden package、三种模式、无数据通路的目标、版本固定、敏感导出 |
| T06 | A08 | 手工/direct/auto result fixtures，partial/failed、重复、错误关联、验收分离 |
| T07 | A09 | 假时钟、Focus A→B、停止、崩溃恢复、跨日/修正与无重复 |
| T08 | A10 | MCP mock、重复 source、乱序 revision、错误/无权限/断网 |
| T09 | A11 | 权限/预算/重试/循环/claim、安全域拒绝与实际流程核对 |
| T10 | A12 | 权重归一化、override、fallback、风险通道、评分理由/缓存修订 |
| T11 | A13 | 审核、资产引用去重、Memory 过期、反馈策略变更 |
| T12 | A14 | 并发修改、原子单文件、部分批量操作失败、Ledger 截断和恢复 |
| T13 | A15 | 1k 合成数据性能、网络断开、本地闭环、平台合成 handoff |
| T14 | 兼容回归 | 旧 Note/Goal/Task/Session 只读映射；不修改旧文件，缺失报告 |

测试分层：pure unit → fixture contract → 本地集成 → UI 手测/可选 E2E → 少量真实 handoff。每次提交运行受影响的单元/契约测试，每个 milestone 运行全套适用测试。尚未实现的测试明示 deferred/not run，不伪造通过。建议将测试命令统一到 just test / python -m pytest（采用 pytest 后）；lint/format/type checks 由 P0 决定。当前仅设计文件，不应尝试执行尚不存在的程序测试。

性能基准：固定 1k 合成消息（平均约 2 KiB），记录硬件、运行环境、冷/热缓存、至少 30 次查询 p95、内存和错误率；测试全文查询与结构化筛选分开。必要时在用户主力 M3 或指定企业设备上验证。达不到目标先做 profile；是否引入 SQLite 需 ADR 证明边际价值。

Definition of Done：
- 验收标准有证据（测试输出、复现命令、可核验 artifact）；无未声明的功能缺口。
- 文档/契约/样例与实际实现一致；所有风险、权限和失败路径明确。
- 所有新文件及测试使用允许数据；无 secret、企业内部内容、无关更改。
- Skill 能由至少一种目标环境调用；其余环境根据适配能力记录真实复用方式或限制。
- 完成评审后方可注册能力/合并；未获授权不 merge、不 force push。

## 13. 开发分支、提交及 Agent 分工

feature/reframe 是设计基线，目前只提交 reframe/spec.md 和 reframe/plan.md。后续在该分支上建立各实现分支/worktree，或按用户批准的目标分支创建 PR（例如 feature/reframe-store、feature/reframe-query-ui、feature/reframe-context、feature/reframe-result-focus）；不得覆盖已有工作、修改根目录 SPEC.md、重写历史或擅自合并 main。一次提交一个可评审工作切片。

建议角色与输入：
- Designer/Reviewer（ChatGPT/Copilot）：读取 spec/plan/当前 repo，定义 ADR、contract tests、审查差异。
- Implementation（Copilot/Devin/Codex）：仅处理被分派 Task ID、明确 scope、允许路径、target branch、acceptance tests。
- Review Agent：独立对照测试证据、实际 diff、失效场景和权限边界，不能依据执行 Agent 自称完成直接验收。
- Human：确认关键架构/外部授权、验收资产、决定合并及目标策略。

每次派发采用 Context Package；最小记录 Task ID、目标、范围、必要 Message、可选 Memory/Skill、明确文件路径、测试和返回契约。Agent 在实施前读取 repo 现状和 AGENTS.md/SKILL.md（若存在）；冲突时暂停上报。返回 summary、changed files、commands/test outputs、limitations、unresolved decisions。任何真实企业工作空间只使用组织允许的连接器；公众试验仓库使用 mock，企业代码不能被拿回此 repo，通过抽象 bug 描述、公开接口变化和合成测试复现问题。

## 14. 风险、约束及决策门槛

| Risk | 缓解 / 决策门槛 |
|---|---|
| Message Stack 演化为无尽 Inbox | 默认活跃、批量 Drop/消费、人工筛选反馈和价值排序；持续测量筛选时间。 |
| Query DSL 过度复杂 | 先固定本规格子集，基于真实查询反馈扩展，不支持任意 SQL。 |
| 跨 Chat Context 太长 | Compact/Full 明确区分；显示体量、可缩减、来源可追溯，不静默截断。 |
| Memory/Skill 过度加载 | 分页推荐，默认可空，一次只加载真正选择的资源、明确版本和依赖。 |
| 旧规范不兼容 | 只读映射和人工迁移决策，不删除/改写旧 Goal Master Note。 |
| 自动化产生循环或越权 | 先手工 MVP，再 allowlist/审批/预算/幂等/终止条件；故障注入。 |
| 文件写冲突或 Git 噪声 | revision、原子写、Ledger、缓存排除，避免把即时评分全部写回 Markdown。 |
| MCP/平台不具 API | capability discovery/mock/manual fallback，按实际能力测试。 |
| 过早引入数据库/编排器 | 性能与实际需求门槛，ADR 证明价值；保持 Markdown authority。 |
| 资产数误导或记忆偏差 | 已验收引用只是计量辅助，结合实际价值和人工复盘，未审核不算。 |

### 未决事项

P0 需确认 UI 框架、默认时间窗口、公开/私有数据分类、自动执行预算与可选 Memory/Skill 的真实 Registry 接口。P4 后需确认实际复盘周期、Focus idle/修正规则和 MVP 价值；P6 校准 score 权重；P7 逐环境确定授权能力。未决事项不能成为无限扩大设计的理由，优先采用可逆最小行为。

## 15. 第一条可直接交给实现 Agent 的任务（待用户授权实施）

```text
Task: P0/P1 — Reframe Markdown Store vertical slice
Read: reframe/spec.md, reframe/plan.md, relevant repo instructions.
Scope: implement only storage contract, synthetic fixtures,
capture/read/list/validate, lifecycle and basic event ledger.
Do not implement UI, MCP, LLM ranking, Automation, database,
or modify legacy root specifications.
Before writing: inspect current tree and propose exact changed paths.
Acceptance: A01, A04 CLI subset and A14 foundational tests.
Return: changed files, tests and logs, failure cases, limitations,
one suggested next task. No merge/force push.
```

当前阶段：设计草案已形成，尚未启动 P0/P1 实现。待用户评审后按上述顺序推进。

## 16. P0-H — Validation Harness first

用户确认先在独立 feature/reframe-harness 分支交付验证工具。T0–T5：契约 → 合成数据 → 独立黄金答案 → 自动化测试 → 本地基准 → 人工 Gate 评审。G0/G1 自动测试与人工批准均完成后才允许开始产品功能开发。G2–G3 的 harness 模拟通过只证明模拟行为；后续产品必须独立运行契约测试。G4–G6 需真实跨环境试验、复用收益及受控自动化验证。具体命令、限制见 [README](README.md)，证据见 [validation](validation/gates.md)。

## 17. P0-H2 — Session-first Harness refactor（已批准）

取代独立 Package/Run/Result 管理；P3 创建 Session 的固定输入，P4 在同一 Session 回收、评审、关闭并按需发布 Message/Asset。Recipe 从成功 Session 提炼，可选。源 task Closure Contract 独立显式验收，不随 Session 关闭。保留原功能验收，不自动迁移旧 runtime。G0 更新 schema/state 契约，G1 增加独立 Session golden cases，G2 测试冻结、索引及旧数据保护，G3 验证整条闭环、失败/未返回、多 Session、Recipe 和显式任务关闭。G4–G6 仍需真实证据。所有 Gate 仍需人工签核。
