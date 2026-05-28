---
name: wp-publish
description: |
  Đăng bài viết lên WordPress từ Google Sheets hoặc Google Docs URL.
  Tự động phát hiện bài chưa publish, đăng lên WP, cập nhật status và URL trên Sheet.
argument-hint: "[google-sheets-url or google-docs-url]"
effort: high
allowed-tools:
  - Bash
  - Read
  - Write
  - WebFetch
  - Agent
---

# /wp-publish — Đăng bài lên WordPress

## User-invocable
When the user types `/wp-publish`, run this skill.

## Arguments
- `$ARGUMENTS` = Google Sheets URL or a single Google Docs URL
- If no URL provided, ask the user.

## Detect mode
- If URL contains `spreadsheets` → Sheet mode (batch)
- If URL contains `document` → Single doc mode
- Otherwise ask the user.

## Sheet Mode (batch from Google Sheets)

### Step 1: Read Sheet — find unpublished docs
```bash
PYTHONUTF8=1 python .claude/skills/lib/gsheets.py read "$SHEET_URL" --missing F
```
This returns rows where column F (WP Publish Status) is empty AND column D (Google Docs URL) is not empty — these are docs ready to publish.

Filter results: only include rows that have a Google Docs URL in column D but no WP status in column F.

Display:
```
Found X articles ready to publish:
1. [keyword] — [docs url]
2. [keyword] — [docs url]
...
```

### Step 2: Publish each doc in parallel using Agent tool

For EACH doc that needs publishing, spawn an Agent with this prompt:

```
You are publishing a Google Doc to WordPress.
Working directory: [PROJECT_ROOT]

Keyword: "[KEYWORD]"
Google Docs URL: "[DOCS_URL]"
Sheet URL: "[SHEET_URL]"
Sheet Row: [ROW]

STEP A — Publish to WordPress:
Run: PYTHONUTF8=1 python .claude/skills/tech-wp-publish/wp_publish.py publish "[DOCS_URL]" --keyword "[KEYWORD]" --status draft

Parse the JSON output to get: success, post_id, title, link.

STEP B — Update Sheet:
If publish succeeded:
  Run: PYTHONUTF8=1 python .claude/skills/lib/gsheets.py update "[SHEET_URL]" [ROW] F "Published"
  Run: PYTHONUTF8=1 python .claude/skills/lib/gsheets.py update "[SHEET_URL]" [ROW] G "[WORDPRESS_URL]"
If publish failed:
  Run: PYTHONUTF8=1 python .claude/skills/lib/gsheets.py update "[SHEET_URL]" [ROW] F "Failed"

Report back: keyword, status, wordpress URL (or error message).
```

IMPORTANT: Launch ALL agents in a single message so they run in parallel.

### Step 3: Summary
After all agents complete, display:
```
| # | Keyword | Status | WordPress URL |
|---|---------|--------|---------------|
| 1 | ...     | Done   | https://...   |
...

Published X/Y articles to WordPress.
Sheet updated with URLs and status.
```

## Single Doc Mode

### Step 1: Publish
```bash
PYTHONUTF8=1 python .claude/skills/tech-wp-publish/wp_publish.py publish "[DOCS_URL]" --keyword "[KEYWORD]" --status draft
```

### Step 2: Display result
Show the published post URL, title, and status.

## Other commands
The user can also ask to:
- List WordPress posts: `python .claude/skills/tech-wp-publish/wp_publish.py list`
- List available projects: `python .claude/skills/tech-wp-publish/wp_publish.py projects`

## Environment
Reads from .env: WP_URL, WP_USERNAME, WP_APP_PASSWORD, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN
