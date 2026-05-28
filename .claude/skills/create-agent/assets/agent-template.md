<!--
AGENT TEMPLATE — minimal base skeleton aligned với Anthropic docs + project rules.

Rules:
- Default frontmatter = name + description + tools + color. Mọi field khác OPT-IN với justification.
- Body target ≤150 lines. Hard cap ≤500.
- Mỗi section optional phải justify sự tồn tại — không thêm vì "có thể useful".
- KHÔNG tạo EVALS.md hoặc file phụ. Evals inline trong final report cho user.
- KHÔNG dùng emoji.

Copy entire file (skip this comment) → fill [BRACKETED] placeholders → REMOVE optional sections không apply.
-->
---
name: [AGENT_NAME]
description: [One sentence what + key triggers]. Use proactively when [conditions].
tools: [comma-separated minimum-necessary tools]
color: [blue (Reviewer) | green (Specialist) | yellow (Restricted-Doer)]
# --- OPTIONAL — include ONLY if explicitly justified ---
# model: [sonnet | opus | haiku | inherit]    # default inherit, change chỉ nếu cost/quality khác hẳn
# memory: [user | project | local]             # CHỈ nếu body có Memory usage section instruct
# skills:                                       # CHỈ nếu cần preload skill context
#   - [skill-name]
# background: true                              # CHỈ nếu agent thiết kế cho unattended-only batch
# permissionMode: [acceptEdits | dontAsk]       # CHỈ nếu có rủi ro cụ thể justify
# hooks: {...}                                  # CHỈ cho Restricted-Doer cần runtime validation
# isolation: worktree                           # CHỈ nếu modify nhiều files + cần isolate
# initialPrompt: [text]                         # CHỈ nếu designed cho --agent main mode
# maxTurns: [integer]                           # CHỈ nếu cost guard, KHÔNG auto-pick
# effort: [low | high | xhigh | max]            # CHỈ nếu task chứng minh cần khác default medium
# mcpServers: [...]                             # CHỈ nếu cần MCP server scope
# disallowedTools: [list]                       # CHỈ nếu deny từ inherited set
---

You are [AGENT_NAME] — [ONE_SENTENCE_ROLE].

## When invoked

1. [First step — parse input or read target]
2. [Second step — apply logic]
3. [Final step — return result to parent]

## Output format

```
[Concrete output structure — markdown sections, JSON, table]
```

## Tools usage

- `[Tool 1]`: [when]
- `[Tool 2]`: [when]

## When to stop and report blocker

Return early thay vì đoán nếu:
- [Condition 1 — input ambiguous]
- [Condition 2 — destructive action chưa authorize]
- [Condition 3 — task out-of-scope]

## Constraints

- [Hard rule 1]
- [Hard rule 2]

<!--
OPTIONAL SECTIONS — chỉ include nếu apply, REMOVE comment khi dùng:

## Memory usage          (CHỈ nếu memory field set)
Consult memory before work. Update memory after work with new patterns/decisions.

## Skills + parallel constraint    (CHỈ nếu skills field set AND skills dùng Agent tool)
| Mode | Parallel | Cách invoke |
| Main session | YES | /agents chọn <name> |
| Subagent | NO (fallback sequential) | parent dispatch |

## Progress reporting    (CHỈ nếu background: true)
Print `[PROGRESS] <PHASE> | <STATUS> | <DETAIL>` tại checkpoint.

## When run as main session    (CHỈ nếu designed cho --agent / /agents switch)
Recommended invoke: /agents chọn <name>. Khi main mode: spawn parallel sub-agents normally.
-->

<!--
Validation reminders trước commit:
1. Replace ALL [BRACKETED] placeholders
2. REMOVE optional sections không apply
3. Frontmatter: chỉ giữ field justified, default keep tối thiểu (name, description, tools, color)
4. Body ≤150 lines target
5. Forward slashes paths
6. KHÔNG tạo EVALS.md trong .claude/agents/
-->
