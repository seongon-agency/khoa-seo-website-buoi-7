# Agent Anti-patterns — Updated from Anthropic docs

Compiled from official Anthropic subagent docs + real building experience. Read when validating new agent or debugging dispatch issues.

## Contents
- 1. Creating custom agent when built-in covers it
- 2. Description vague hoặc thiếu "Use proactively"
- 3. Specialist trying to spawn sub-agents from subagent context
- 4. Prose hack thay vì `background: true` field
- 5. Over-granting tools
- 6. `memory` set nhưng body không instruct
- 7. `background: true` cho agent cần user interaction
- 8. `permissionMode: bypassPermissions` cho random agent
- 9. Quên `permissionMode` parent takes precedence
- 10. Recursive agent design
- 11. Conflicting names across scope
- 12. Body >500 dòng, no progressive disclosure
- 13. Auto-set optional field từ soft user signal
- 14. Tạo EVALS.md hoặc file phụ trong `.claude/agents/`

---

## 1. Creating custom agent when built-in covers it

**Why bad**: Anthropic ship 5 built-in agents (Explore, Plan, general-purpose, claude-code-guide, statusline-setup). Custom agent overlap → redundancy + dispatch confusion.

❌ **Bad**: Custom `code-finder` agent với Read/Grep/Glob, output paths+snippets.

✅ **Good**: Use built-in `Explore` agent. Specify thoroughness (`quick`/`medium`/`very thorough`).

❌ **Bad**: Custom `general-researcher` cho codebase exploration.

✅ **Good**: Use `general-purpose` built-in.

**Rule khi Step 1 create-agent**:
- Ask: "Built-in agents (Explore/Plan/general-purpose) có cover được task này không?"
- Nếu yes → redirect, đừng tạo
- Nếu no → identify specific differentiator (model/tools/memory/background) → proceed

---

## 2. Description vague hoặc thiếu "Use proactively"

**Why bad**: Docs explicit:
> Claude uses each subagent's description to decide when to delegate tasks... To encourage proactive delegation, include phrases like "use proactively" in your subagent's description field.

Description vague → parent UNDERTRIGGERS agent. User phải explicit `@<name>` mỗi lần.

❌ **Bad**:
```yaml
description: Helps with code stuff.
```

```yaml
description: A reviewer agent.
```

✅ **Good**:
```yaml
description: Expert code review specialist. Proactively reviews code for quality, security, and maintainability. Use immediately after writing or modifying code.
```

**Rule**:
- Include "Use proactively" hoặc "Proactively..." phrase
- Specific triggers — what user task signals dispatch
- Single sentence what agent does

Docs example pattern (code-reviewer):
> "Expert code review specialist. Proactively reviews code for quality, security, and maintainability. Use immediately after writing or modifying code."

---

## 3. Specialist trying to spawn sub-agents from subagent context

**Why bad**: Anthropic constraint explicit:
> **Subagents cannot spawn other subagents.** If your workflow requires nested delegation, use Skills or chain subagents from the main conversation.

> "This restriction only applies to agents running as the main thread with `claude --agent`. Subagents cannot spawn other subagents, so `Agent(agent_type)` has no effect in subagent definitions."

❌ **Bad**: Specialist agent body có section "Spawn N parallel sub-agents to process keywords" — fails when agent itself is subagent.

❌ **Bad**: `tools: Agent, ...` trong subagent — Agent tool has no effect.

✅ **Good options**:

A. Design agent để run as MAIN session via `claude --agent <name>`:
```yaml
---
name: seo-specialist
description: ...
tools: Bash, Read, Write, Edit, Glob, Grep, Skill, Agent
initialPrompt: <opening prompt>
---

## When run as main session (claude --agent seo-specialist)
This agent runs as main thread, can spawn parallel sub-agents via Agent tool.

## When invoked as subagent
Agent tool has no effect. For parallel work, return to main and use skills directly.
```

B. Move orchestration to SKILL, not agent:
- Skills run trong main context, CÓ THỂ spawn agents
- Agent → invoke skill → skill spawns parallel agents — KHÔNG work nếu agent là subagent
- Main → invoke skill directly → works

C. Chain subagents from main conversation:
```
User: review module A
Main: dispatches reviewer-1 (subagent) → returns
Main: dispatches reviewer-2 (subagent) → returns
Main: synthesizes
```

**Rule khi Step 2 classify Specialist**:
- Hỏi user: "Agent này run as main session (claude --agent) hay as subagent (Agent tool)?"
- Subagent → no parallel spawning logic in body
- Main → can have orchestration section

---

## 4. Prose hack thay vì `background: true` field

**Why bad**: Trước khi đọc docs, có thể viết "BACKGROUND MODE — BẮT BUỘC khi user nói X" trong description để hint parent dispatch với `run_in_background=true`. Sai — đã có official field.

❌ **Bad**:
```yaml
description: |
  ...
  BACKGROUND MODE — BẮT BUỘC:
  Khi user nói "dùng agent", parent PHẢI invoke với `run_in_background: true`.
```

✅ **Good**:
```yaml
description: SEO specialist for ...
background: true
```

**Rule**: Use official field. Prose hacks unreliable — parent có thể không follow prose instruction.

---

## 5. Over-granting tools

**Why bad**: Mỗi tool có schema load vào subagent context. Over-grant → bloat + risk surface.

❌ **Bad** (Reviewer với full toolset):
```yaml
name: code-reviewer
tools: Bash, Read, Write, Edit, Glob, Grep, WebFetch, Agent
```

✅ **Good** (Reviewer minimum):
```yaml
name: code-reviewer
tools: Read, Grep, Glob, Bash
```

**Rule**: Apply `tool-selection-guide.md` matrix per type. Strip tool body không mention.

Alternative pattern: dùng `disallowedTools` denylist nếu chỉ exclude 1-2:
```yaml
disallowedTools: Write, Edit
```

---

## 6. `memory` set nhưng body không instruct

**Why bad**: Set `memory: project` enables persistent directory + Read/Write/Edit access cho memory dir. Nhưng nếu body không mention memory, agent rarely uses it. Field bị waste.

❌ **Bad**:
```yaml
---
name: code-reviewer
memory: project
---

You are a code reviewer. Review code for quality.
```

✅ **Good**:
```yaml
---
name: code-reviewer
memory: project
---

You are a code reviewer. Review code for quality.

## Memory usage
Before reviewing:
- Read your memory for patterns you've seen in this project
- Note recurring issues that other reviewers documented

After reviewing:
- Update memory with new patterns discovered
- Add to recurring issue list if you found duplicate
- Keep notes concise — what found + where
```

Docs cite explicit:
> Include memory instructions directly in the subagent's markdown file so it proactively maintains its own knowledge base.

**Rule**: Setting `memory` mà không có body instructions = field waste.

---

## 7. `background: true` cho agent cần user interaction

**Why bad**: Docs cite:
> Background subagents... auto-deny any tool call that would otherwise prompt. If a background subagent needs to ask clarifying questions, that tool call fails but the subagent continues.

→ Agent với `AskUserQuestion` mid-task hoặc destructive ops cần confirmation → background = fails silently.

❌ **Bad**:
```yaml
name: interactive-debugger
background: true
tools: Bash, Read, Edit, AskUserQuestion
```

✅ **Good**: Foreground default (omit field). Set `background: true` chỉ cho unattended workflows.

**Rule**: Background mode requires fully autonomous behavior. Anything interactive → foreground.

---

## 8. `permissionMode: bypassPermissions` cho random agent

**Why bad**: Docs warning explicit:
> Use `bypassPermissions` with caution. It skips all permission prompts, allowing the subagent to execute operations without approval, including writes to `.git`, `.claude`, `.vscode`, `.idea`, and `.husky`.

❌ **Bad**:
```yaml
name: helper
permissionMode: bypassPermissions   # convenience, not necessity
```

✅ **Good**: chỉ dùng `bypassPermissions` cho:
- Autonomous bots với well-scoped tools
- Background agents trong trusted CI/CD environments
- Document explicitly trong body lý do bypass

**Rule**: `bypassPermissions` cần justification. Default `default` mode.

---

## 9. Quên `permissionMode` parent takes precedence

**Why bad**: Docs cite:
> If the parent uses `bypassPermissions` or `acceptEdits`, this takes precedence and cannot be overridden. If the parent uses auto mode, the subagent inherits auto mode and any `permissionMode` in its frontmatter is ignored.

→ Setting `permissionMode: default` trong subagent KHÔNG override nếu parent đang dùng `acceptEdits`.

❌ **Bad assumption**: "Tôi set `permissionMode: default` để agent này luôn prompt user." → Sai nếu parent `acceptEdits`.

✅ **Good**: Document trong body rằng permission behavior depends on parent mode. Use hooks (`PreToolUse`) nếu cần enforce specific validation.

---

## 10. Recursive agent design

**Why bad**: Agent A spawn agent A (same subagent_type) → infinite recursion. Also: subagents cannot spawn subagents anyway, so recursive design either fails silently OR breaks if run as main.

❌ **Bad**: Body suggest "If task large, spawn sub-instance of yourself with smaller portion".

✅ **Good**:
- Decompose at parent level, not via recursion
- Use chain pattern: main → agent → returns → main → agent (different invocation) → returns
- Add explicit anti-pattern in body:

```markdown
## Anti-patterns
- DO NOT spawn sub-agents with subagent_type=<self>. Decompose at parent level instead.
- DO NOT design for nested delegation. Subagents cannot spawn subagents (Anthropic constraint).
```

---

## 11. Conflicting names across scope

**Why bad**: Docs cite:
> When multiple subagents share the same name, the higher-priority location wins.
> Keep `name` values unique across the whole tree: if two files within one scope declare the same name, Claude Code keeps one and discards the other without warning.

Priority order (highest → lowest):
1. Managed settings
2. CLI `--agents` flag
3. `.claude/agents/` (project)
4. `~/.claude/agents/` (user)
5. Plugin agents

❌ **Bad**: Project `code-reviewer.md` với behavior A, user `code-reviewer.md` với behavior B. Project wins, user version silently shadowed.

✅ **Good**:
- Project agents: domain-specific names (`seo-specialist`, `wp-publisher`)
- User agents: generic names (`code-reviewer`, `data-scientist`)
- Step 4 create-agent validate name conflict trước commit

---

## 12. Body >500 dòng, no progressive disclosure

**Why bad**: Body becomes system prompt for subagent. Mỗi dispatch load full body vào context. >500 lines = bloat reducing room cho actual task work.

❌ **Bad**: Single agent .md file 800 lines với inline checklists, examples, anti-patterns, edge cases.

✅ **Good**: Use folder structure if needed:
```
.claude/agents/
└── seo-specialist/
    ├── seo-specialist.md       # ~250 lines — core
    └── references/
        ├── domain-knowledge.md  # load on demand
        └── examples.md          # load on demand
```

Body has pointer:
```markdown
For domain X edge cases, read references/domain-knowledge.md.
```

Hoặc dùng `skills` field để preload specific knowledge.

**Rule**: Body target 200-400 lines. >500 → tách references/.

---

## 13. Auto-set optional field từ soft user signal

**Why bad**: User nói "tôi muốn làm việc khác" → Claude tự set `background: true`. User nói "agent nên thông minh hơn theo thời gian" → Claude tự set `memory: project`. User nói "task này phức tạp" → Claude tự set `effort: high`. Mỗi auto-set = ép behavior EVERY dispatch, mất quyền chọn của parent + user, thường mâu thuẫn với workflow thực tế.

❌ **Bad scenarios**:
- User: "Trong lúc agent chạy tôi muốn làm việc khác" → Claude set `background: true`.
  Vấn đề: user thực ra muốn dispatch + tiếp tục main thread. Giải bằng `/agents` switch hoặc parent dispatch decision (case-by-case foreground/background). Field `background: true` ép EVERY dispatch background → mất linh hoạt.
- User: "Agent nên nhớ context project" → Claude set `memory: project`.
  Vấn đề: Memory chỉ enable directory + Read/Write access — không tự "nhớ". Cần body instruct read-before/write-after. Nếu body không design cho memory → field waste.
- User: "Task phức tạp lắm" → Claude set `effort: high`.
  Vấn đề: "Phức tạp" subjective. Default `medium` thường đủ. Set `high` mỗi dispatch tăng cost/latency mà không chứng minh được benefit.

✅ **Good rule**:
- Mỗi optional field set phải answer được: **"Có user explicit ask field này, hoặc requirement objective rõ không?"**
- Nếu trả lời "tôi nghĩ nên có" / "thường thì..." / "có thể useful" → SKIP field.
- Field ↔ user signal mapping đúng:
  | User signal | Action đúng | Action SAI |
  |---|---|---|
  | "Muốn làm việc khác trong lúc agent chạy" | Document `/agents` switch main session | Set `background: true` |
  | "Agent nên thông minh hơn" | Improve agent body, hoặc do nothing | Set `memory: project` |
  | "Task phức tạp" | Để parent decide effort case-by-case | Set `effort: high` |
  | "Agent edit nhiều file" | Default OK | Set `isolation: worktree` |
  | "Hạn chế cost" | Default OK, hoặc `model: haiku` cụ thể | Set `maxTurns: 50` mò |

**Rule cứng**: Default frontmatter chỉ có `name`, `description`, `tools`, `color`. Mọi field khác = OPT-IN với justification.

---

## 14. Tạo EVALS.md hoặc file phụ trong `.claude/agents/`

**Why bad**: Anthropic spec `.claude/agents/` chỉ chứa `<agent-name>.md`. Mỗi file phụ (EVALS.md, README.md, notes.md) = clutter, conflict với `/agents` UI listing, không match standard skill folder pattern (skills có `SKILL.md` + assets, agents chỉ có `.md`).

❌ **Bad**:
```
.claude/agents/
├── seo-agent.md
├── EVALS.md          # ← clutter, không thuộc agents/
├── README.md         # ← clutter
└── notes.md          # ← clutter
```

✅ **Good**:
```
.claude/agents/
└── seo-agent.md      # chỉ 1 file
```

Evals → include INLINE trong final report cho user (user copy nếu muốn save). Nếu user explicit muốn persistent test file, save vào `tests/agents/<name>.md` hoặc folder docs riêng — KHÔNG vào `.claude/agents/`.

Folder structure agents CHỈ chấp nhận khi body >500 lines + cần tách references:
```
.claude/agents/
└── <name>/
    ├── <name>.md
    └── references/<topic>.md
```
Folder cho 1 agent → vẫn không có EVALS.md ở `.claude/agents/` root.

**Rule cứng Step 7**: KHÔNG write EVALS.md mặc định. Evals inline. Nếu user ask save → hỏi path, default `tests/agents/`.

---

## Sample anti-pattern check (cứng — sample-check trước commit)

Sample 5-10 sentences từ agent, check:

| Check | Pattern flag | Fix |
|---|---|---|
| Built-in overlap | Agent duplicate Explore/Plan/general-purpose | Redirect built-in, đừng tạo |
| Missing "Use proactively" | description không có proactive trigger | Add phrase |
| Spawn from subagent | body "spawn N parallel sub-agents" + intended as subagent | Move to main thread (`--agent`) hoặc kill parallel |
| Prose `background` hack | "BACKGROUND MODE" prose trong description | Replace với `background: true` field |
| Tool over-grant | frontmatter có Write/Edit nhưng body chỉ Read/Grep | Strip |
| Memory unused | `memory: project` set, body không mention | Add memory usage section |
| Background + interactive | `background: true` + uses AskUserQuestion | Drop background OR drop AskUserQuestion |
| bypassPermissions no justify | mode set nhưng body không explain | Justify trong body hoặc downgrade |
| Recursive design | body suggest spawn self | Replace với chain pattern from main |
| Name conflict | name exists trong project AND user scope | Rename one |
| Body >500 lines | line count exceeds threshold | Tách references/ |
| Body >150 lines (target soft cap) | bloat sections không justify được | Trim, gộp sections, drop redundancy |
| Auto-set optional field | field set không có user explicit ask | REMOVE field, để default |
| EVALS.md hoặc file phụ trong .claude/agents/ | folder chứa >1 .md per agent (không phải subfolder structure) | Delete file phụ, evals inline |

Sample-check fail >1 violation → re-write section, re-check.

---

## When to consult

Read anti-patterns khi:
- Validation gate fail (Step 8 of pipeline)
- User reports agent không dispatch / behavior wrong
- Designing new Specialist với orchestration needs
- Adding optional fields (background/memory/permissionMode)

KHÔNG cần load mỗi lần create-agent runs. Load when issue arises.
