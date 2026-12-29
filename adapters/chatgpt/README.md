# ChatGPT Agent / Codex adapter

Treat the linked `SKILL.md` as the canonical instruction source. Load only the
skill selected by the current task. Keep run state in a separate working document
and ask for human confirmation before durable writes or external actions.

Suggested invocation:

```text
Use the registered skill retell-interviewer. Read its SKILL.md, follow its workflow,
and return the defined output contract.
```
