# Background Mode (Official) + Progress Reporting (Convention)

Hai topic khác nhau:
- **Background mode**: official Anthropic feature qua frontmatter field `background: true`
- **Progress reporting**: convention không official, useful cho long-running background agents

## Background mode (official)

### Cách bật

```yaml
---
name: my-agent
description: ...
background: true
---
```

Khi `background: true`, Claude Code TỰ run agent này dưới dạng background task mỗi lần được spawn. KHÔNG cần prose hint trong description, KHÔNG cần parent pass `run_in_background=true`.

Default behavior khi không set field: parent Claude decide foreground/background dựa trên task. User cũng có thể ask "run this in background" hoặc Ctrl+B.

### Foreground vs Background — official spec

Docs cite:
> **Foreground subagents** block the main conversation until complete. Permission prompts are passed through to you as they come up.
> **Background subagents** run concurrently while you continue working. They run with the permissions already granted in the session and auto-deny any tool call that would otherwise prompt. If a background subagent needs to ask clarifying questions, that tool call fails but the subagent continues.

Implications:
- Background agent KHÔNG hỏi được user mid-task (auto-deny). Phải work với permissions đã có.
- Background agent KHÔNG dùng AskUserQuestion mid-task.
- Nếu background agent fail vì missing permission, user retry với foreground agent.

### Khi nào set `background: true`

**Mặc định: KHÔNG set field**. Parent Claude tự quyết foreground/background case-by-case dựa trên ngữ cảnh task. Setting field = ép EVERY dispatch chạy background → mất quyền chọn của parent + user.

| Condition | `background: true`? |
|---|---|
| Agent thiết kế cho **unattended-only batch** (nightly cron, deploy pipeline, dataset research chạy hàng giờ) | **YES** |
| Task >5 phút **nhưng user thường monitor** | NO — để parent decide |
| User nói "tôi muốn làm việc khác" | **NO** — đây là dispatch decision (parent xử lý case-by-case), hoặc giải bằng `/agents` switch main session, KHÔNG phải agent property |
| Agent cần user input mid-task | **NO** — auto-deny breaks interaction |
| Quick task <2 phút | NO — switching cost > benefit |
| Permission-sensitive (cần user confirm destructive ops) | NO — prompts auto-denied |
| Agent dùng skills spawn parallel sub-agents | **NO** — recommend `/agents` switch main session thay vào đó (background subagent vẫn không spawn được sub-agents) |

Set `background: true` chỉ khi agent designed cho long unattended runs với **không có cách nào khác workflow tốt hơn** (vd: cron job, scheduled deploy). 99% Specialist agents không cần field này.

### Tắt background toàn cục

Env var `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` → disable all background functionality.

## Progress reporting (convention, không official)

Vấn đề: background agent chạy 15 phút, user không thấy gì. Khi user hỏi "đến đâu rồi?", không có structured way để fetch tiến độ.

Anthropic docs KHÔNG specify progress reporting pattern. Convention sau đây là project-local, có thể adopt hoặc skip.

### Convention `[PROGRESS]` marker

Agent prints lines theo format:

```
[PROGRESS] <PHASE> | <STATUS> | <DETAIL>
```

Mỗi line là stdout output của agent. Khi user hỏi tiến độ, parent (hoặc user) có thể grep transcript của agent để lấy markers mới nhất.

**Format spec**:
- `<PHASE>`: UPPERCASE_SNAKE — vd: `INIT`, `READ_INPUT`, `WORK_PHASE_1`, `DONE`
- `<STATUS>`: short string — vd: "Đang chạy", "5/10 xong", "Failed"
- `<DETAIL>`: 1-line context — keyword, file path, error message

### Khi nào emit

- `INIT` — ngay khi agent start
- Mỗi phase boundary
- Mỗi sub-task completion (nếu có nhiều sub-tasks)
- `DONE` — trước final return
- `ERROR` — ngay khi gặp issue (không silent)

Total 5-30 markers cho task trung bình. Print NGAY tại checkpoint, không batch.

### Body section template

Add to agent body:

```markdown
## Progress reporting

This agent emits structured progress markers for status tracking. Print at each checkpoint:

```
[PROGRESS] <PHASE> | <STATUS> | <DETAIL>
```

Checkpoints:
- `[PROGRESS] INIT | Started | <input summary>` — at agent start
- `[PROGRESS] <PHASE_N> | <progress> | <detail>` — at each phase boundary
- `[PROGRESS] DONE | Complete | <summary>` — before final return
- `[PROGRESS] ERROR | <phase> | <detail>` — on any error (do not stay silent)

Print markers immediately at checkpoint, not batched. Match human-readable detail to project's primary language (Vietnamese with diacritics, English, etc — inherit từ workspace CLAUDE.md voice rules nếu có).
```

### Khi nào skip convention

- Agent foreground (sync) — user thấy real-time, không cần markers
- Agent <2 phút — overhead không đáng
- Reviewer/Restricted-Doer single-shot — output trực tiếp là result

Convention chủ yếu cho Specialist với `background: true` chạy >5 phút.

### Limitations

- Anthropic docs KHÔNG document tool nào fetch markers structured. Workarounds:
  - User check `/agents` "Running" tab để xem live agents
  - Open agent transcript file `~/.claude/projects/<project>/<session>/subagents/agent-<id>.jsonl`
  - Ask Claude main thread "what's the latest from the agent?" — main thread không có direct fetch, phải pattern-match qua agent's stdout
- Convention không enforced — Claude Code không block agent thiếu markers

→ Markers là helpful nhưng không reliable cho real-time monitoring. Nếu user cần monitoring solid, dùng `/agents` UI hoặc agent teams (xem `/en/agent-teams`).

## Agent Teams (alternative cho parallel + monitoring)

Docs ghi:
> Subagents work within a single session. To run many independent sessions in parallel and monitor them from one place, see [background agents](/en/agent-view). For sessions that communicate with each other, see [agent teams](/en/agent-teams).

→ Khi cần PARALLEL + MONITORING tốt, agent teams là feature phù hợp hơn subagents. Beyond scope của create-agent skill — chỉ note user.

## Anti-patterns

### 1. Prose hack thay vì frontmatter field

❌ Bad — viết "BACKGROUND MODE — BẮT BUỘC khi user nói X, parent dùng run_in_background=true" trong description.

✅ Good — set `background: true` field. Done.

### 2. Background-default cho agent có user interaction

❌ Bad — `background: true` cho agent dùng AskUserQuestion mid-task. Background auto-deny prompts → agent fail.

✅ Good — agents cần user input → foreground only (don't set field).

### 3. Silent background agent

❌ Bad — `background: true` agent chạy 15 phút không output gì. User hỏi tiến độ → không có manga để fetch.

✅ Good — add progress reporting section nếu task >5 phút.

### 4. Claim progress markers là official

❌ Bad — document `[PROGRESS]` markers như Anthropic-supported pattern.

✅ Good — clearly mark as project convention, link to actual docs (`/en/agent-view` cho official monitoring).

### 5. Quên `background: true` không work với parallel sub-agent spawning

Vẫn fact: agents (background hoặc foreground) cannot spawn sub-agents khi running as subagent. `background: true` không thay đổi điều đó.

✅ Pattern đúng: agent cần parallel work → user invoke via `claude --agent <name>` để agent là main thread, hoặc dùng skills + chain subagents from main.
