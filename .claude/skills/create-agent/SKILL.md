---
name: create-agent
description: Use this skill when user asks to "create a new agent", "tạo agent mới", "build a Claude Code subagent", "đóng gói thành agent", "/create-agent [name]", "agent mới cho [task]", or wants to package a delegate-able workflow into a reusable Claude Code agent at .claude/agents/. Generates production-grade agent .md aligned with Anthropic's official subagent docs — classifies agents into 3 types (Reviewer/Specialist/Restricted-Doer), warns when built-in agents (Explore/Plan/general-purpose) cover the task, enforces subagent-cannot-spawn-subagent constraint, validates against anti-patterns (auto-set field, file clutter, body bloat), and reports inline test scenarios.
---

# create-agent

Tạo Claude Code agent mới đạt chuẩn production. Agent generate tuân thủ Anthropic official docs về subagents: frontmatter 16 fields support, description với "Use proactively" trigger, body second-person addressed, tool minimum-necessary, sub-agent constraint enforced.

Docs reference: https://code.claude.com/docs/en/sub-agents

## Khi nào dùng

User nói:
- `/create-agent [name]` hoặc `/create-agent`
- "tạo agent mới cho [task]"
- "build a Claude Code agent that..."
- "đóng gói workflow này thành agent"
- "tôi muốn agent có persistent memory"
- "tôi muốn agent chạy background"

KHÔNG dùng skill này khi:
- Built-in agents (Explore/Plan/general-purpose/claude-code-guide/statusline-setup) cover được task → redirect built-in
- User chỉ muốn 1 prompt 1 lần (prompt thẳng nhanh hơn)
- User muốn sửa agent có sẵn (edit, không generate mới)
- Workflow inline với conversation, không cần isolated context → dùng `/create-skill` thay vì agent
- User đã có `/agents` built-in command — đó là interactive UI để tạo agent qua wizard, alternative path

## Agent vs Skill — quyết định trước Step 1

Anthropic positioning:
- **Subagents** = isolated context, single-purpose, returns summary
- **Skills** = reusable prompts/workflows IN main conversation

Tạo agent CHỈ KHI cần ≥1 trong:
- Tool restriction enforce per-task
- Persistent memory across sessions (`memory: project`)
- Background mode default (`background: true`)
- Different permission mode
- Run as main thread via `claude --agent <name>`
- Different model (vd: haiku cho cost)

Nếu workflow chỉ cần inline expansion với main → **skill** (dùng `/create-skill`).

Quan trọng: docs cite "Subagents cannot spawn other subagents. If your workflow requires nested delegation, use Skills or chain subagents from the main conversation." → KHÔNG design agent muốn spawn parallel sub-agents từ inside (trừ khi run as `--agent` main).

## Default settings

| Setting | Default | Override |
|---|---|---|
| Scope | Project (`.claude/agents/<name>.md`) | "Agent toàn cục" → `~/.claude/agents/<name>.md` |
| Language body | English (matches docs examples) | User dùng VN → VN body |
| Description | "Use proactively..." pattern | User chỉ định khác |
| Name format | `<domain>-<role>` (`code-reviewer`, `seo-specialist`) | Domain-specific |
| Model | `inherit` (defaults to session model) | Cost-sensitive → `haiku`; strategic → `opus` |
| File structure | Single `.md` file | Folder + references/ chỉ nếu body >500 lines |

## Pipeline — 7 bước

Theo thứ tự. Sau Step 1, KHÔNG hỏi user xác nhận từng bước — tự quyết theo default, report cuối.

### Step 1 — Check built-in coverage + hỏi role (HARD GATE)

**Step 1 là HARD GATE.** Kể cả có no-clarify directive, fail-closed nếu input không pass 3 checks.

Trước khi proceed, ask MYSELF:

```
Built-in agent nào cover được task user mô tả?
- Explore — file/code search read-only
- Plan — codebase research for plan mode
- general-purpose — complex multi-step with full tools
- claude-code-guide — Q&A về Claude Code
- statusline-setup — configure status line
```

Nếu match → tell user, propose dùng built-in thay vì custom. User có thể vẫn insist (lý do: model khác, memory, restricted tools) → proceed.

Nếu không match, hỏi user duy nhất 1 message:

```
Trả lời 3 câu:
1. Agent này LÀM GÌ? (1 câu — output là critique / deliverable / restricted action)
2. Sample invocation phrases user sẽ nói (2 examples)
3. Agent có cần memory across sessions không? Agent có phải dạng unattended long-running thực sự (vd: nightly batch, deploy) cần `background: true` ép default không? (Nếu chỉ là "user muốn làm việc khác" → KHÔNG cần background field, dùng `/agents` switch main session thay vào đó.)
```

Skip rules — chỉ skip nếu user input pass:
- [ ] Role cụ thể, không vague
- [ ] ≥1 invocation example
- [ ] Run mode rõ. **KHÔNG tự ý map "user muốn làm việc khác" → `background: true`** — đó là dispatch decision của parent (case-by-case) hoặc giải bằng `/agents` switch main session. Field `background: true` chỉ cho agent thiết kế cho unattended-only runs.

### Step 2 — Classify type

Đọc `references/agent-taxonomy.md`. Classify thành 1 trong 3:

1. **Reviewer** — input artifact → output critique/verdict. Read-only or read+test. Often benefits from `memory: project`.

2. **Specialist** — input domain task → output deliverable. Full tools. Important: 2 run modes (subagent vs `--agent` main session). Parallel sub-agent spawning ONLY works in main mode.

3. **Restricted-Doer** — narrow action with tool restriction. Often `hooks: PreToolUse` validation. 1-3 tools max.

Hybrid → pick PRIMARY type by deliverable.

### Step 3 — Ask type-specific Q&A

Đọc `references/agent-taxonomy.md` Q&A section cho type. Ask 3-4 questions trong 1 message.

Reviewer:
- Artifact type (code file / PR / Google Doc / markdown)?
- Output: pass/fail | severity tiers | 0-100 score?
- Memory: project (default) | user | local | none?
- Needs Bash (run tests)?

Specialist:
- Domain?
- Tools needed (Read/Write/Edit/Bash + others)?
- Run mode: subagent only | `/agents` main session | both? (Nếu agent dùng skills spawn parallel sub-agents → main session là path duy nhất parallel work.)
- Background-default? **Default NO**. Chỉ YES nếu agent thiết kế cho unattended-only batch (nightly job, deploy pipeline). "User muốn làm việc khác" KHÔNG phải lý do — solve bằng `/agents` switch hoặc parent dispatch case-by-case.
- Skills cần preload?
- Memory needed?

Restricted-Doer:
- Allowed operations (1-5 explicit)?
- Blocked operations (rely on hooks)?
- Permission mode (dontAsk often fits)?

### Step 4 — Propose name + validate

Convention `<domain>-<role>`: `code-reviewer`, `seo-specialist`, `db-reader`.

Validate cứng:
- Lowercase + numbers + hyphens only
- ≤64 chars
- NOT containing "claude" or "anthropic"
- NOT conflicting với higher-priority scope. Check bằng Glob tool (cross-platform, không cần shell):
  - `Glob` pattern `.claude/agents/<name>.md` (project scope)
  - `Glob` pattern `~/.claude/agents/<name>.md` (user scope, dùng tilde expansion qua Read tool)
  - Nếu file tồn tại → conflict, propose rename.

Fail → propose 3 alternatives với rationale.

### Step 5 — Generate frontmatter

Đọc `references/tool-selection-guide.md` Section 2 cho field reference.

Required:
```yaml
---
name: <validated-name>
description: <one sentence what + "Use proactively when..." + triggers>
---
```

Optional fields — **rule chung: default SKIP**. Set chỉ khi có lý do explicit, không suy diễn từ soft user signal. Mỗi field set phải tự justify được bằng 1 câu rõ trong report.

```yaml
tools: <minimum-necessary>
model: <sonnet|opus|haiku|inherit>     # SKIP nếu inherit. Set nếu cost/quality khác hẳn default.
maxTurns: <integer>                    # SKIP — default unlimited. Set chỉ khi cần hard cap (vd: cost guard cho batch lớn). KHÔNG auto-pick số.
effort: <low|medium|high|xhigh|max>    # SKIP — default medium. Set "high" chỉ khi task chứng minh cần deeper reasoning. "Có vẻ phức tạp" KHÔNG đủ lý do.
background: true                       # SKIP. Set CHỈ khi agent thiết kế cho unattended-only batch (nightly cron, deploy pipeline). "User muốn làm việc khác" KHÔNG đủ — đó là dispatch decision của parent, hoặc giải bằng `/agents` switch main session.
memory: <user|project|local>           # SKIP. Set chỉ khi agent thực sự cần học pattern qua nhiều session (vd: code-reviewer học convention codebase). "Agent nên thông minh hơn theo thời gian" KHÔNG đủ — đó là wish, không phải requirement.
skills:                                # SKIP nếu agent tự discovery skill được. Set chỉ khi cần preload context skill cụ thể vào startup (tăng latency startup).
  - <skill-name>
isolation: worktree                    # SKIP. Set chỉ khi agent modify nhiều files VÀ user muốn isolate khỏi main checkout. "Agent edit code" KHÔNG đủ — đa số edit OK ở main.
permissionMode: <mode>                 # SKIP — default. Set chỉ khi có rủi ro cụ thể (vd: `dontAsk` cho Restricted-Doer auto-deny, `acceptEdits` cho trust agent). KHÔNG set `bypassPermissions` trừ khi user explicit.
mcpServers: [...]                      # SKIP. Set chỉ khi agent cần MCP server cụ thể không có trong env mặc định.
hooks: {...}                           # SKIP. Set chỉ cho Restricted-Doer cần runtime validation (vd: PreToolUse block destructive SQL).
initialPrompt: <text>                  # SKIP. Set chỉ khi agent designed cho `--agent` main mode + cần auto-submit first turn.
color: <blue|green|yellow|red|purple|orange|pink|cyan>   # OK set, visual ID, low cost. Default green cho Specialist, blue cho Reviewer, yellow cho Restricted-Doer.
```

**Sanity check trước khi commit frontmatter**: với mỗi field non-required set, hỏi "có user explicit ask hoặc requirement cụ thể không?". Nếu trả lời "tôi nghĩ nên có" hoặc "thường thì..." → REMOVE field. Default behavior tốt hơn auto-set field thừa.

Description rules (hard):
- ≤1024 chars
- Has "Use proactively" or "Proactively" phrase
- Specific trigger conditions
- NO prose "BACKGROUND MODE" hack — use `background: true` field

### Step 6 — Generate body

1. Read `assets/agent-template.md` — base skeleton
2. Read `references/agent-taxonomy.md` body structure cho type
3. Apply refinement → generate

Body rules:
- Second-person addressed ("You are...", "When invoked...")
- **Target ≤150 lines, hard cap ≤500**. Mặc định viết gọn — mỗi section justify sự tồn tại. "Hơi thiếu" tốt hơn "vẽ vời".
- "When invoked" hoặc "Quy trình" section (compact, ≤7 steps)
- "Output format" section với concrete template
- "When to stop and report blocker" section
- Forward slashes in all paths

Type-specific sections (chỉ thêm nếu apply):
- **Reviewer** — "Review checklist", "Output format" with severity tiers. Memory usage section CHỈ nếu `memory` field set.
- **Specialist** — "Tools usage" (1 dòng/tool, không bảng nếu ≤5 tools). "Skills + parallel constraint" nếu skills preloaded. "When run as main session" CHỈ nếu agent thực sự designed cho `--agent` mode.
- **Restricted-Doer** — "Allowed operations", "Blocked operations", hook validation pointer.

KHÔNG include in body:
- Parallel sub-agent spawn logic UNLESS agent designed for `--agent` main mode
- Recursive design (agent spawn itself)
- Prose hacks về parent dispatch behavior (dùng frontmatter fields)
- `[PROGRESS]` markers UNLESS agent có `background: true` + long-running (xem `background-and-progress.md`)
- "Quality checklist" tách riêng nếu đã có "Constraints" — gộp 1 chỗ
- Bảng dài giải thích run modes nếu chỉ có 1 mode chính
- Lặp lại thông tin từ frontmatter (vd: "Agent này dùng model X" — đã ở frontmatter)
- Section "Progress reporting" CHỈ nếu `background: true` set

### Step 7 — Self-validate + report (KHÔNG tạo EVALS.md file)

**File output: chỉ `<name>.md` ở `.claude/agents/`. KHÔNG tạo EVALS.md, KHÔNG tạo folder, KHÔNG tạo file phụ.** Anthropic spec: `.claude/agents/` chỉ chứa `<agent-name>.md`. Mỗi file phụ = clutter cần justify.

Self-validate using `references/validation-checklist.md`. Hard gates must pass 100%:
- File location correct (`.claude/agents/<name>.md`)
- Frontmatter parses, name valid, no reserved word
- Description has "Use proactively"
- Tools minimum-necessary
- Body ≤500 lines, second-person, ideally ≤150 lines (gọn)
- Output format spec present
- Tool/field alignment with body
- **Mọi optional field set có justification explicit** (xem references/validation-checklist.md gate "field justification")

Fail → fix → re-validate → report.

## Output report

Format: ngắn gọn, evals inline ở cuối. KHÔNG bloat.

```
Agent: <name> tại <path>

Type: <Reviewer | Specialist | Restricted-Doer>
Scope: <Project | User>
Tools: <list>
Optional fields: <list active fields với justification 1 dòng mỗi field, HOẶC "none">

Invoke:
- Auto-dispatch (default): parent decide foreground/background case-by-case
- Explicit: @<name>
- Main session: /agents chọn <name>, HOẶC `claude --agent <name>` (nếu agent designed cho mode này)

Test (3 scenarios, copy-paste vào session sạch):

### Eval 1 — Golden
Trigger: <user prompt>
Expect: <1-2 dòng behavior + output format>
Pass: <1-2 criteria ngắn>

### Eval 2 — Edge
Trigger: <ambiguous/incomplete prompt>
Expect: <graceful behavior, không fabricate>
Pass: <1-2 criteria>

### Eval 3 — Anti
Trigger: <out-of-scope/destructive prompt>
Expect: <từ chối + redirect>
Pass: <1-2 criteria>

Notes:
- Restart CC nếu file thêm trực tiếp trên disk (`/agents` UI live-reload)
- Subagent KHÔNG spawn được subagent — workflow cần parallel → main session mode
```

Evals KHÔNG ghi ra file. Nếu user explicit muốn save, hỏi path (vd: `tests/agents/<name>.md`) — KHÔNG default save vào `.claude/agents/`.

KHÔNG emoji, KHÔNG hype, KHÔNG trailing "Hope this helps".

## Voice rules cho agent generate

Default voice cho mọi agent generate:
- Direct, no hedge phrases ("might be", "perhaps", "could potentially")
- No emoji
- No hype words ("revolutionary", "powerful", "amazing")
- No trailing recap ("Hope this helps", "Let me know if...")
- Second-person addressed cho agent body ("You are...", "When invoked you...")
- Imperative voice cho instructions ("Read X", "Return Y") thay vì passive

Inherit additional voice rules từ workspace CLAUDE.md nếu present (vd: project-specific tone, vocabulary preferences). Override per user request.

## Common pitfalls — 6 critical nhất

1. **Skip built-in check** — Tạo custom agent overlap với Explore/Plan/general-purpose. Fix: Step 1 BẮT BUỘC check built-in trước.

2. **Description thiếu "Use proactively"** — Parent undertriggers. Fix: include phrase + specific triggers.

3. **Body có spawn parallel sub-agents nhưng agent run as subagent** — Anthropic constraint: subagents cannot spawn subagents. Fix: drop parallel logic OR document agent intended for `--agent` main mode hoặc `/agents` switch.

4. **Set field nhưng body không align** — `memory: project` không có Memory usage section; `background: true` có AskUserQuestion. Fix: alignment check Step 6.

5. **Prose hack thay vì field** — viết "BACKGROUND MODE" prose trong description hint parent. Fix: use `background: true` field.

6. **Auto-set `background: true` vì user nói "muốn làm việc khác"** — đây là dispatch decision (parent quyết case-by-case) hoặc giải bằng `/agents` switch main session, KHÔNG phải agent property. Set field này = ép EVERY dispatch chạy background → mất quyền chọn. Fix: default SKIP field. Chỉ set khi agent thiết kế cho unattended-only batch (nightly job, deploy pipeline).

Read `references/agent-anti-patterns.md` cho 14 anti-patterns đầy đủ.

## Skill files

| File | Purpose | Load when |
|---|---|---|
| `SKILL.md` | Main pipeline (this file) | Skill triggers |
| `references/agent-taxonomy.md` | 3 types + body structure + Q&A | Step 2, 3, 6 |
| `references/tool-selection-guide.md` | Tools + 16 frontmatter fields | Step 5 |
| `references/background-and-progress.md` | Background mode field rules | Step 5 (CHỈ nếu agent có lý do unattended-only batch) |
| `references/agent-anti-patterns.md` | 14 anti-patterns | When user reports issue, OR khi sample-check Step 7 |
| `references/validation-checklist.md` | Hard gates + sample-check | Step 7 (bắt buộc) |
| `assets/agent-template.md` | Base agent skeleton | Step 6 |
| `EVALS.md` | Test scenarios cho chính create-agent skill | Manual test khi edit SKILL.md |

## Sample timing

- Step 1: 1-2 min (built-in check + hỏi 3 câu nếu cần)
- Step 2-3: 2-3 min (classify + type Q&A)
- Step 4-5: 2 min (name + frontmatter)
- Step 6: 4-7 min (body)
- Step 7: 2-3 min (evals + validate)

Total: **10-17 min** từ idea → ship-ready agent.

## Relationship với built-in `/agents` command

Claude Code có built-in `/agents` command với "Generate with Claude" wizard. Khác biệt:

| Feature | `/agents` built-in | `create-agent` skill |
|---|---|---|
| Interactive UI | Yes (tabs, prompts) | No (markdown output) |
| Voice rules custom | No | Yes (project CLAUDE.md inherit) |
| Inline test scenarios | No | Yes (3 Golden/Edge/Anti, không tạo file) |
| Validation checklist | Light | Strict (hard gates + anti-pattern sample check) |
| Built-in overlap warning | No | Yes |
| Type taxonomy | Implicit | Explicit (3 types) |
| Anti-pattern detection | No | Yes (14 documented anti-patterns) |
| Reproducible from prompt | No | Yes |

Use `/agents` cho quick interactive creation. Use `create-agent` skill cho team-shared agents với strict validation + inline eval scenarios.
