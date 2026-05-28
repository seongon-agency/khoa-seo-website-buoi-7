# Tool + Field Selection Guide

Two sections:
1. **Tools** — pick minimum-necessary per agent type
2. **Frontmatter fields** — pick optional fields per use case

## Section 1: Tools

### Default tools per type

#### Reviewer
```yaml
tools: Read, Grep, Glob, Bash
```

Bash only for tests/linters/git diff. Read-only.

KHÔNG include: Write, Edit (Reviewer critiques, không fix), Agent (single-shot), WebFetch (unless reviewing remote artifacts).

Exception: voice/style reviewer review external URLs → add `WebFetch`.

#### Specialist
```yaml
tools: Bash, Read, Write, Edit, Glob, Grep
```

Add as needed:
- `Skill` — invoke skills mid-execution
- `WebFetch`, `WebSearch` — external data
- `Agent` — ONLY useful nếu agent run as main session (`claude --agent`); as subagent agents cannot spawn

KHÔNG over-grant. Strip unused tools.

#### Restricted-Doer
```yaml
tools: Bash    # hoặc 1-3 specific tools
```

Thường thêm `hooks` để runtime validate.

KHÔNG include: full toolset (defeats restriction purpose).

### Tools matrix

| Tool | Reviewer | Specialist | Restricted-Doer |
|---|---|---|---|
| `Read` | YES | YES | maybe |
| `Glob` | YES | YES | NO |
| `Grep` | YES | YES | NO |
| `Bash` | YES (RO) | YES | maybe (with hook) |
| `Write` | NO | YES | maybe |
| `Edit` | NO | YES | maybe |
| `WebFetch` | maybe | maybe | NO |
| `WebSearch` | NO | maybe | NO |
| `Agent` | NO | only as main | NO |
| `Skill` | maybe | YES | NO |
| `AskUserQuestion` | NO | maybe (foreground only) | NO |

Legend:
- YES = default include
- NO = default exclude
- maybe = include only if specific use case
- RO = restrict to read-only commands in body

### `disallowedTools` alternative

Sometimes denylist cleaner than allowlist. Use khi muốn inherit all tools trừ 1-2:

```yaml
---
name: no-writes
description: Inherits every tool except file writes
disallowedTools: Write, Edit
---
```

Khi cả `tools` và `disallowedTools` set: `disallowedTools` apply trước, sau đó `tools` resolve.

### Verify tools

Sau khi pick tools, check:
- [ ] Mỗi tool có ≥1 use case trong body
- [ ] KHÔNG tool body mention nhưng frontmatter missing
- [ ] Write/Edit chỉ có nếu agent modify files
- [ ] Bash scope restricted trong body nếu read-only category

## Section 2: Frontmatter fields

Anthropic supports 16+ fields. Only `name` and `description` required. Below: when to use each optional field.

### `model`

```yaml
model: sonnet      # default for most agents
model: haiku       # cost-sensitive, fast tasks (Explore-style)
model: opus        # complex reasoning, strategic
model: inherit     # default if omitted — same as main conversation
model: claude-opus-4-7   # pin specific version
```

When to specify:
- Reviewer reading large codebases → `haiku` (cost-effective)
- Specialist orchestrating complex workflows → `sonnet` or `opus`
- Data scientist with complex SQL → `sonnet` explicit (docs example)

When to omit (default `inherit`):
- Agent should match user's session model
- Multi-purpose agent works across model tiers

### `maxTurns`

Hard limit on agent turns. Prevents runaway agents.

**Default: OMIT (unlimited, rely on auto-compaction)**. Table dưới là guideline khi cần cost guard cụ thể, KHÔNG phải auto-pick mỗi lần:

| Agent type | Khi cần cap | Suggested |
|---|---|---|
| Restricted-Doer | Single op task | 10-20 |
| Reviewer | Avoid runaway review loops | 20-40 |
| Specialist (simple) | Bounded workflow | 40-60 |
| Specialist (orchestrator via --agent) | Cost guard cho batch lớn | 80-150 |

**KHÔNG auto-pick `maxTurns: 150` cho Specialist mặc định**. Set chỉ khi user explicit ask cost guard hoặc có batch size predictable.

### `effort`

```yaml
effort: low | medium | high | xhigh | max
```

Overrides session effort level. Available levels depend on model. **Default: OMIT (inherits medium)**.

When to set:
- `low` — Restricted-Doer single-purpose chứng minh được không cần reasoning sâu
- `high` — Specialist task chứng minh được cần deeper reasoning (vd: complex SEO content, multi-step debugging)
- `xhigh`/`max` — rare, justify cost trade-off

**KHÔNG auto-set `effort: high` cho Specialist mặc định** chỉ vì "task có vẻ phức tạp". Default medium thường đủ.

### `background`

```yaml
background: true
```

Always run as background task. Xem `background-and-progress.md` cho rules chi tiết.

**Default: OMIT**. Parent decide foreground/background case-by-case.

KHÔNG set khi:
- Agent cần user interaction mid-task (AskUserQuestion auto-denied in background)
- User chỉ "muốn làm việc khác" — đó là dispatch decision (parent xử lý) hoặc `/agents` switch main session
- Quick task <2 phút

CHỈ set khi: agent thiết kế cho unattended-only batch (nightly cron, deploy pipeline).

### `skills`

```yaml
skills:
  - api-conventions
  - error-handling-patterns
```

Preload skill full content into subagent context at startup. Agent can still discover other skills via Skill tool during execution.

When to use:
- Specialist needs domain knowledge always available → preload
- Reviewer with custom checklist as skill → preload

When not to use:
- Skill only needed for some tasks → let agent discover via Skill tool
- Skill content >5KB and not always needed → context bloat

### `memory`

```yaml
memory: project    # checked into git, team share
memory: user       # personal learning across all projects
memory: local      # not in git
```

Enables persistent directory `<scope>/agent-memory/<name>/` for cross-session learning.

**Default: OMIT**. Set chỉ khi 2 điều kiện đồng thời:
1. User explicit ask agent học pattern qua sessions
2. Body có "Memory usage" section instruct read-before / write-after cụ thể

Thiếu 1 trong 2 = field waste (agent có directory nhưng không dùng).

When to use:
- Reviewer learning project patterns — `project`
- User's personal style/voice learning — `user`
- Project-specific but contains secrets — `local`

When NOT to use:
- "Reviewer thường benefit memory" → KHÔNG đủ lý do. User chưa explicit ask, body chưa có instruction → skip.
- Single-purpose agent without accumulating knowledge
- Specialist with stateless workflows

Automatically enables Read/Write/Edit for memory directory only.

### `isolation`

```yaml
isolation: worktree
```

Runs agent in temporary git worktree — isolated copy of repo. Worktree auto-cleaned if no changes.

When to use:
- Agent modifies many files, want preview before merge
- Parallel agents working on same codebase (each in own worktree)
- Risky modifications you may want to abandon

When not to use:
- Read-only agent (no benefit)
- Agent needs current uncommitted changes (worktree starts from HEAD)

### `permissionMode`

```yaml
permissionMode: default | acceptEdits | auto | dontAsk | bypassPermissions | plan
```

Controls how agent handles permission prompts.

| Mode | Use case |
|---|---|
| `default` | Standard prompts — most agents |
| `acceptEdits` | Auto-accept edits in working dir — Specialist with high trust |
| `auto` | Classifier-based auto — moderate trust |
| `dontAsk` | Auto-deny prompts — Restricted-Doer with explicit allowed-only tools |
| `bypassPermissions` | Skip all prompts — DANGEROUS, only for autonomous bots |
| `plan` | Read-only plan mode — research agents |

Parent's mode takes precedence in some cases (e.g., parent `bypassPermissions` cannot be downgraded).

### `mcpServers`

```yaml
mcpServers:
  - playwright:
      type: stdio
      command: npx
      args: ["-y", "@playwright/mcp@latest"]
  - github    # reference already-configured server
```

Give agent access to MCP servers not in main session. Inline def scoped to this agent only (disconnected when agent finishes).

When to use:
- Browser testing agent → scope Playwright MCP here, không bloat main
- Agent-specific GitHub access → scope here

### `hooks`

```yaml
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "./scripts/validate-cmd.sh"
  PostToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: "./scripts/run-linter.sh"
```

Lifecycle hooks scoped to agent. Used for runtime validation/automation.

Common patterns:
- `PreToolUse` — validate Bash commands (block destructive ops)
- `PostToolUse` — run linter after Edit/Write
- `Stop` — cleanup after agent finishes

When to use: Restricted-Doer with conditional logic that's tốt hơn `tools` allowlist.

### `initialPrompt`

```yaml
initialPrompt: |
  Start by listing recent PRs and identifying which need review.
```

Auto-submitted as first user turn when agent runs as MAIN session (via `--agent` or `agent` setting). Prepended to user-provided prompt.

When to use:
- Agent designed for `claude --agent <name>` mode
- Always wants same opening behavior

When not to use:
- Agent is subagent only (field ignored in that case)
- Agent needs context-dependent opening

### `color`

```yaml
color: red | blue | green | yellow | purple | orange | pink | cyan
```

UI chip color in task list and transcript. Pick distinct color cho mỗi agent để dễ identify.

Convention suggestions:
- `blue` — Reviewer
- `green` — Specialist (production work)
- `yellow` — Restricted-Doer
- `red` — destructive-capable
- `purple` — research/exploration

## Common mistakes

### 1. Over-granting tools to Reviewer

❌:
```yaml
name: code-reviewer
tools: Bash, Read, Write, Edit, Glob, Grep, WebFetch
```

✅:
```yaml
tools: Read, Grep, Glob, Bash
```

### 2. `background: true` for interactive agent

❌:
```yaml
name: research-helper
background: true   # uses AskUserQuestion mid-task → fails
```

✅: foreground default, set `background: true` only nếu unattended.

### 3. `memory` without instructions in body

❌: `memory: project` set, body không mention memory usage.

✅: body có section explicit:
```markdown
## Memory usage
- Consult memory before review for known patterns
- Update memory after review with new findings
```

Without instruction, agent rarely uses memory.

### 4. `permissionMode: bypassPermissions` cho random agent

❌: bypass all prompts cho convenience.

✅: chỉ dùng cho autonomous bots với well-scoped tools. Docs có cảnh báo cụ thể.

### 5. `Agent` tool in subagent definition

❌:
```yaml
name: orchestrator
tools: Agent, Bash, Read    # subagent cannot spawn subagents
```

→ `Agent(agent_type)` no effect in subagent definitions. Docs cite explicitly.

✅: nếu cần parallel orchestration, design agent để run as main session (`claude --agent <name>`) thay vì subagent. Hoặc dùng skills.
