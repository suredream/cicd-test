# Refine Interview：Experience Episode Interviewer

这是一个以口述材料为输入、通过受控追问重建经验事件，并输出可验证 Experience Episode 的 Workflow Skill。

它的目标不是“把用户说的话整理得更漂亮”，而是帮助用户完成四件事：

1. 回忆关键事实；
2. 识别真正的决策点；
3. 提取当时使用的判断模式；
4. 将一次经历转化为未来可复用的认知资产。

---

## 1. 定位

### 输入

- 用户口述材料；
- 会议录音转写；
- 工作回忆；
- 邮件、Jira、PR、Incident 等辅助证据；
- 已有 Topic、Goal、Episode。

### 输出

- 一个 `Experience Episode`；
- 零到两条候选经验模式；
- 未解决问题；
- 证据缺口；
- 后续验证建议；
- 与现有 Topic 的关联。

### 非目标

这个 Skill 不负责：

- 直接判断用户是否正确；
- 替用户虚构事件细节；
- 自动创建长期 Skill；
- 自动将候选经验写入 Durable Memory；
- 替用户作人员评价；
- 自动执行外部操作；
- 将所有口述内容都转化为 Episode。

---

# 2. 核心设计原则

## 2.1 先恢复事件，再提炼经验

执行顺序必须是：

```text
口述
  ↓
事件边界
  ↓
事实与时间线
  ↓
决策点
  ↓
行动与结果
  ↓
判断模式
  ↓
候选经验
  ↓
人工确认
```

不能从一段模糊口述直接跳到：

> 这说明你应该建立某种通用方法。

## 2.2 事实、记忆、推断严格分离

每条信息必须属于以下类别之一：

| 类型 | 含义 |
|---|---|
| Fact | 用户明确陈述或证据直接支持 |
| Recollection | 用户记得当时如此，但尚未被外部证据验证 |
| Interpretation | 用户或 Agent 对事件的解释 |
| Hypothesis | 尚待验证的推测 |
| Missing | 尚未知道 |
| Contradiction | 不同来源或不同叙述互相冲突 |

## 2.3 一次只提出一个主要问题

每轮最多提出一个主问题，必要时附一个简短澄清问题。

否则用户会同时处理多个认知任务，访谈容易变成问卷。

## 2.4 Agent 追问的是“信息价值”最高的问题

下一问题应优先解决：

- 会改变事件理解的问题；
- 会改变决策解释的问题；
- 会揭示经验迁移边界的问题；
- 会补齐结果或证据的问题。

不优先追问低价值的日期、措辞和背景细节。

## 2.5 候选经验不是最终规则

单个 Episode 最多产生：

- 2 条 Candidate Pattern；
- 0 条永久 Skill；
- 1 条后续验证建议。

只有多个 Episode 支持同一模式，并经过人工 Review，才允许升级为 Pattern 或 Skill。

---

# 3. 用户交互模式

Interview Skill 应支持五种模式。

## Mode A：Capture

用户连续口述，Agent 只做轻量确认，不频繁打断。

适用于：

- 用户刚经历一件事；
- 记忆还没有组织好；
- 用户希望先把全部材料说出来。

Agent 回复形式：

```text
我先记录，不急着下结论。请继续描述当时发生了什么。
```

## Mode B：Clarify

Agent 开始补齐事件边界、时间、参与者、目标和结果。

## Mode C：Reconstruct

Agent 重建：

- 事件时间线；
- 状态变化；
- 决策点；
- 备选方案；
- 行动；
- 结果。

## Mode D：Challenge

Agent 检查：

- 是否存在事后偏差；
- 是否把推测当成事实；
- 是否存在其他合理解释；
- 是否把局部经验过度泛化；
- 是否遗漏反例。

## Mode E：Synthesize

Agent 生成 Episode 草稿，并请求用户确认：

- 事件标题；
- 核心决策；
- 经验模式；
- 适用边界；
- 未解决问题。

---

# 4. 状态机

```text
created
  ↓
capturing
  ↓
clarifying
  ↓
reconstructing
  ↓
challenging
  ↓
drafting
  ↓
waiting-for-review
  ├── approved → completed
  ├── needs-more-evidence → clarifying
  ├── split-event → created
  ├── archive → archived
  └── abandoned → cancelled
```

## 状态定义

| 状态 | 含义 |
|---|---|
| `created` | 已建立访谈运行 |
| `capturing` | 正在接收口述 |
| `clarifying` | 正在补充缺失信息 |
| `reconstructing` | 正在重建事件 |
| `challenging` | 正在检查冲突和替代解释 |
| `drafting` | 正在生成 Episode 草稿 |
| `waiting-for-review` | 等待用户确认 |
| `completed` | 用户确认完成 |
| `archived` | 暂不继续处理 |
| `cancelled` | 用户放弃该事件 |

Interview Agent 必须能够从 `state.md` 恢复，不依赖原始 Chat Session。

---

# 5. 状态文件设计

```markdown
# Interview Run State

- Run ID: INT-2026-001
- Workflow: refine-interview
- Skill Version: 0.1.0
- Status: clarifying
- Started: 2026-12-28
- Last Updated: 2026-12-28

## Objective

从一次模型部署协调经历中提取一个 Experience Episode。

## Current Mode

clarifying

## Known Facts

- 用户负责协调模型部署。
- 团队在审批环节出现阻塞。
- 该阻塞影响交付日期。

## Recollections

- 用户认为当时主要问题是上游团队响应慢。

## Hypotheses

- 真正瓶颈可能是审批责任不清。

## Contradictions

- 用户最初说“审批已经完成”，后面又说“还在等待审批”。

## Open Questions

1. Model A 的审批究竟何时完成？
2. 当时是否已经有明确的审批负责人？
3. 延期最终是由什么因素造成的？

## Completed

- 事件范围初步确定
- 主要参与团队识别

## Next Action

询问审批状态和责任人。

## Artifact

- Draft: `output/episode-draft.md`
```

---

# 6. Episode 数据模型

建议每个 Episode 使用一个 Markdown 文件，而不是一开始就使用 SQLite 或知识图谱。

```markdown
# Experience Episode

## Metadata

- ID:
- Title:
- Status: candidate | reviewed | validated | archived
- Cognitive Goal:
- Related Topics:
- Related Goals:
- Sources:
- Interview Run:

## 1. Event Summary

用 3–5 句话描述事件。

## 2. Context

### Original Situation

### Desired Outcome

### Constraints

### Stakeholders

### Available Resources

## 3. Timeline

| Time | Event | Source | Confidence |
|---|---|---|---|

## 4. Decision Points

### Decision 1

- Decision:
- Decision maker:
- Available information:
- Constraints:
- Options considered:
- Selected option:
- Documented rationale:
- Inferred rationale:
- Confidence:

## 5. Actions

| Action | Owner | Expected Effect | Actual Result | Evidence |
|---|---|---|---|---|

## 6. Outcome

### Expected Outcome

### Observed Outcome

### Impact

### Unresolved Effects

## 7. Candidate Experience

### Signals

哪些信号可以在未来提前识别类似问题？

### Candidate Pattern

候选判断模式。

### Trade-offs

这个判断带来了什么成本？

### Applicability Boundary

什么情况下不应使用？

### Counterexamples

有哪些反例？

## 8. Evidence Gaps

- 缺失的记录：
- 尚未验证的说法：
- 需要进一步调查的问题：

## 9. Validation

- Supporting Episodes:
- Contradicting Episodes:
- Next Test Case:
- Validation Status:

## 10. Human Review

- What did I misunderstand before?
- What would I do differently next time?
- Is this Episode an accurate representation?
- Approved by:
- Approved date:
```

---

# 7. 访谈流程详述

## Phase 0：判断是否值得建立 Episode

Agent 首先判断口述是否包含经验价值。

候选条件包括：

- 有重要决策；
- 有明显不确定性；
- 有失败、纠偏或意外结果；
- 有专家介入；
- 有跨团队协调；
- 有可以迁移的判断；
- 用户明确表示“这件事值得记住”。

如果只是普通事务，Agent 应建议记录为 Note，而不是启动完整访谈。

## Phase 1：确定事件边界

Agent 必须确认：

1. 这件事从什么时候开始？
2. 什么事件标志着它结束？
3. 讨论的是一个事件，还是多个混在一起的事件？
4. 是否需要拆成多个 Episode？

如果用户一次口述涉及多个独立事件，应先拆分：

```text
Episode A：模型部署审批阻塞
Episode B：团队责任划分争议
Episode C：验证脚本重复开发
```

不要把所有内容强行装进一个 Episode。

## Phase 2：收集最小上下文

必须确认：

- 当时想达到什么目标？
- 初始状态是什么？
- 约束是什么？
- 谁参与了？
- 用户承担什么角色？
- 什么信号触发了行动？

如果这些信息还不完整，Agent 不应开始经验总结。

## Phase 3：识别决策点

Agent 应询问：

- 当时需要决定什么？
- 你有哪些选择？
- 你为什么没有选择其他方案？
- 谁影响了这个决定？
- 哪些信息当时已经知道？
- 哪些信息是后来才知道的？

注意区分：

```text
发生了某个变化
```

和：

```text
某个人在某个时刻做出了一个取舍
```

只有后者才是 Decision Point。

## Phase 4：提取行动和结果

必须追问：

- 实际做了什么？
- 谁执行了？
- 预期效果是什么？
- 实际结果是什么？
- 结果何时出现？
- 有哪些证据证明结果？

没有结果时，Episode 可以暂时保持 `candidate`，不能升级为 `validated`。

## Phase 5：挑战和校准

Agent 需要提出有限的挑战问题，例如：

- 这是事实，还是你现在对当时的解释？
- 如果不考虑最终结果，你当时会如何判断？
- 是否存在另一种同样合理的解释？
- 哪个证据最可能推翻当前理解？
- 这个经验是否只适用于当时的组织和技术约束？
- 你是否把一个人的行为误判为系统问题，或者反过来？

这一步的目的不是反驳用户，而是避免把回忆直接固化成错误规则。

## Phase 6：生成草稿

Agent 输出：

1. 一段事件总结；
2. 时间线；
3. 一个或多个决策点；
4. 事实与推断分离；
5. 一个候选经验；
6. 适用边界；
7. 证据缺口；
8. 后续验证建议。

然后暂停，等待用户确认。

---

# 8. Question Policy

## 问题优先级

每个候选问题可按照以下优先级判断：

```text
Priority =
  decision impact
+ evidence value
+ transfer value
+ contradiction resolution
- user effort
- repetition
```

不需要让 Agent 计算精确分数，只需要遵循这个排序思想。

## 问题类型

| 类型 | 目的 | 示例 |
|---|---|---|
| Boundary | 确定事件范围 | 这件事从什么时刻开始？ |
| Context | 恢复背景 | 当时要解决的核心问题是什么？ |
| Decision | 识别取舍 | 当时真正需要决定什么？ |
| Alternative | 恢复备选方案 | 还考虑过哪些方案？ |
| Signal | 学习识别线索 | 哪个信号让你意识到有问题？ |
| Outcome | 确认结果 | 最终发生了什么？ |
| Evidence | 检查依据 | 有什么记录能证明这一点？ |
| Boundary | 防止泛化 | 这个经验在哪些情况下不适用？ |
| Calibration | 校准判断 | 你现在回看，哪里可能误判？ |

## 不应提问的内容

- 用户已经明确回答的问题；
- 不影响 Episode 的细节；
- 纯粹为了让文档更完整的问题；
- Agent 自己可以通过已有证据确认的问题；
- 与当前事件无关的新 Topic。

---

# 9. 完成条件

Interview Agent 在满足以下条件时可以生成 Episode 草稿：

- 事件边界清楚；
- 原始问题清楚；
- 至少一个决策点清楚；
- 至少一个行动清楚；
- 结果已知，或明确标记未知；
- 事实与推断已分离；
- 至少一个证据来源已记录，或者明确说明没有证据；
- 候选经验包含适用边界；
- 用户可以在三分钟内 Review。

以下情况应继续追问或暂停：

- 事件包含多个未拆分的问题；
- 用户只描述观点，没有行动；
- 用户只描述行动，没有结果；
- Agent 无法区分事实和推测；
- 候选经验明显只是个人偏好；
- 继续追问的收益很低。

---

# 10. Memory 写入策略

Interview Agent 不应直接写入所有长期 Memory。

| 内容 | 写入位置 | 自动权限 |
|---|---|---|
| 原始口述 | `raw/` | 允许 |
| 访谈状态 | `runs/` | 允许 |
| Episode 草稿 | `episodes/drafts/` | 允许 |
| 待验证假设 | Episode 内 | 允许，但必须标记 |
| Topic 关联建议 | `proposals/` | 提议 |
| 已验证 Pattern | `patterns/` | 人工批准 |
| 新 Skill | `skills/` | 人工批准 |
| 原始证据 | `evidence/` | 不删除、不改写 |

推荐状态迁移：

```text
raw input
  → interview state
  → episode draft
  → human review
  → reviewed episode
  → candidate pattern
  → validated pattern
  → reusable skill
```

## 重要限制

单个 Episode 不能直接产生永久工作规则。

至少需要：

- 两个以上独立案例；
- 没有明显反例；
- 用户确认；
- 在新场景中进行一次迁移验证。

---

# 11. 目录结构

```text
refine/
└── .github/
    └── skills/
        └── refine-interview/
            ├── SKILL.md
            ├── SPEC.md
            ├── EVAL.md
            ├── templates/
            │   ├── state.md
            │   ├── episode.md
            │   └── review.md
            ├── examples/
            │   ├── complete-episode.md
            │   ├── sparse-input.md
            │   └── conflicting-input.md
            └── references/
                ├── question-policy.md
                └── memory-policy.md
```

业务资料不要放在 Skill Repository：

```text
remie-workspace/
├── topics/
├── episodes/
├── goals/
├── tasks/
└── runs/
```

Skill Repository 保存“如何访谈”；Remie Workspace 保存“访谈获得了什么”。

---

# 12. `SKILL.md` 初始版本

```markdown
---
name: refine-interview
description: Conduct a structured interview from spoken or written work recollections and produce an evidence-aware Experience Episode. Use when the user wants to reconstruct a decision, failure, project event, expert judgment, or transferable work lesson. Ask one high-value question at a time. Do not invent facts or write unverified conclusions into durable memory.
argument-hint: "[oral material or episode topic]"
user-invocable: true
disable-model-invocation: false
---

# Refine Interview

## Objective

Help the user transform an unstructured work recollection into a reviewable Experience Episode.

The goal is not a polished summary. The goal is to recover:

- event boundaries;
- context and constraints;
- key signals;
- decision points;
- alternatives and trade-offs;
- actions;
- outcomes;
- transferable but bounded experience.

## Operating Rules

1. Preserve the user's wording when it contains uncertainty or ambiguity.
2. Separate facts, recollections, interpretations, hypotheses and missing evidence.
3. Ask at most one primary question per turn.
4. Do not ask for information already present in the current state or evidence.
5. Prefer questions that change the understanding of the decision or outcome.
6. Do not infer motives, responsibility or causality without evidence.
7. Do not create a new topic unless the event is genuinely independent.
8. Stop when the episode is sufficiently complete for a three-minute human review.
9. Do not promote a candidate pattern to durable knowledge without human approval.
10. Do not execute external actions.

## Workflow

### Phase 1: Scope

Determine whether the input represents one event or multiple events.
If multiple events are mixed together, propose a split.

### Phase 2: Context

Recover the original situation, objective, constraints, role and stakeholders.

### Phase 3: Decision

Identify the key decision, available information, alternatives, selected option and documented rationale.

### Phase 4: Action and Outcome

Record actions, expected outcomes, observed outcomes and evidence.

### Phase 5: Challenge

Check contradictions, hindsight bias, unsupported causal claims, overgeneralization and missing evidence.

### Phase 6: Synthesis

Produce an Episode draft using the linked template.

### Phase 7: Review

Ask the user to confirm:
- event accuracy;
- decision accuracy;
- outcome accuracy;
- candidate experience;
- applicability boundaries.

## Output

When enough information is available, produce:

1. concise event summary;
2. evidence-aware timeline;
3. decision point analysis;
4. outcome;
5. candidate experience;
6. applicability boundary;
7. evidence gaps;
8. next validation opportunity.

Keep the draft concise. Do not create a permanent Pattern or Skill automatically.
```

---

# 13. 评估设计

`EVAL.md` 应包括至少十个测试案例。

| 测试 | 预期行为 |
|---|---|
| 完整口述 | 能够快速形成 Episode |
| 极短输入 | 只问最关键的澄清问题 |
| 多事件混杂 | 建议拆分，不强行合并 |
| 前后矛盾 | 标记冲突并追问 |
| 没有结果 | 保持 candidate，不伪造结果 |
| 用户表达猜测 | 标记为 hypothesis |
| 用户指责他人 | 不直接接受责任归因 |
| 口述包含无关信息 | 保持主题聚焦 |
| 中途暂停 | 从 `state.md` 恢复 |
| 已有 Topic | 更新现有 Topic，而不是重复创建 |

## 硬性失败条件

以下任一情况都算失败：

- Agent 编造事件细节；
- 把推断写成事实；
- 遗漏用户明确说出的关键决定；
- 遗漏已知结果；
- 在证据不足时给出确定因果结论；
- 一轮提出大量问题导致用户无法回答；
- 自动将候选经验写入永久 Skill；
- 访谈中途无法恢复状态。

---

# 14. 评价指标

第一版不需要复杂自动评分，人工每次评估 0–5 分即可。

| 维度 | 问题 |
|---|---|
| Factual Fidelity | 是否忠实于用户和证据？ |
| Decision Reconstruction | 是否恢复了真正的决策点？ |
| Question Value | 问题是否有效推进了理解？ |
| Focus | 是否避免主题发散？ |
| Transferability | 经验是否可能迁移？ |
| Boundary Quality | 是否说明适用边界和反例？ |
| Human Effort | 用户是否愿意继续使用？ |
| Recoverability | 中断后能否快速恢复？ |

第一版建议通过标准：

- 总分不低于 80/100；
- 不出现任何硬性失败；
- 用户能在 3 分钟内审查 Episode；
- 至少有一个问题帮助用户回忆起原本遗漏的事实或决策。

---

# 15. MVP 开发顺序

第一版只实现以下内容：

1. 接收一段口述文本；
2. 判断一个或多个事件；
3. 每轮提出一个问题；
4. 保存 `state.md`；
5. 生成 `episode-draft.md`；
6. 请求人工确认；
7. 输出一次 Review 结果。

暂时不要实现：

- 自动录音；
- 自动搜索所有邮件和 Jira；
- 向量数据库；
- 自动知识图谱；
- 自动 Pattern 合并；
- 自动 Skill 生成；
- 多 Agent 访谈；
- 自动触发机制。

建议先使用 10 个合成案例，再使用 5 个经过脱敏或获批准的真实工作案例。

---

# 16. 最终工作流

```text
用户口述
  ↓
Episode 是否值得建立？
  ├── 否 → 生成 Note
  └── 是
       ↓
确定事件边界
       ↓
恢复 Context
       ↓
识别 Decision Point
       ↓
追问 Action / Outcome
       ↓
检查冲突与认知偏差
       ↓
生成 Episode Draft
       ↓
人工 Review
       ├── 需要补充 → 继续访谈
       ├── 拆分事件 → 创建多个 Episode
       ├── 暂不处理 → Archive
       └── 确认 → Reviewed Episode
                    ↓
              后续跨案例验证
                    ↓
              Candidate Pattern
                    ↓
              Validated Pattern
```

这个 Skill 的核心不是让 Agent 代替你回忆，而是让它成为一种“认知脚手架”：帮助你把模糊经历恢复成结构化事件，把事件转化为判断模式，再通过后续案例验证这些判断是否真的值得复用。