---
name: content-write
description: |
  Viết nội dung SEO hàng loạt từ Google Sheets.
  Đọc keywords chưa có Google Docs → viết bài → tạo Google Docs (có hình ảnh) → cập nhật lại Sheet.
  Tất cả chạy song song.
argument-hint: "[google-sheets-url]"
effort: high
allowed-tools:
  - Bash
  - Read
  - Write
  - Agent
---

# /content-write — Viết nội dung SEO từ Google Sheets

## User-invocable
When the user types `/content-write`, run this skill.

## Arguments
- `$ARGUMENTS` = Google Sheets URL
- If no URL provided, ask the user.

## Sheet format
Expected columns: A=#, B=Keyword, C=Title, D=Google Docs URL, E=Content Status, F=WP Publish Status, G=WordPress URL

## Execution

### Step 1: Read Sheet — find keywords without Google Docs
```bash
PYTHONUTF8=1 python .claude/skills/lib/gsheets.py read "$SHEET_URL" --missing D
```
This returns rows where column D (Google Docs URL) is empty — these are keywords that need content.

Display what was found:
```
Found X keywords without content:
1. [keyword 1] (row N)
2. [keyword 2] (row N)
...
```

### Step 2: Process each keyword in parallel using Agent tool

For EACH keyword that needs content, spawn an Agent with this prompt:

```
You are writing SEO content for the keyword: "[KEYWORD]"
Working directory: [PROJECT_ROOT]
Sheet URL: [SHEET_URL]
Row: [ROW_NUMBER]

MANDATORY: ALL Vietnamese text MUST use proper diacritics (dấu tiếng Việt).

Do these 3 steps:

STEP 1 — Write the article
Write a Vietnamese SEO article (1500-2500 words) and save to: output/content/[keyword-slug].md

CRITICAL FORMAT RULES for the .md file:
- Use markdown heading markers: # for H1, ## for H2, ### for H3
- Do NOT use **bold** markdown
- Do NOT use markdown tables
- Do NOT use - bullet lists
- Write plain text paragraphs under each heading
- First line must be: # [Article Title containing the keyword]

Article structure:
- # H1 title containing the keyword naturally
- 6-8 ## H2 sections covering the topic thoroughly
- ### H3 subsections where appropriate
- Actionable advice, specific examples, data points
- A ## FAQ section with 3-5 questions as ### H3
- Natural keyword usage throughout

STEP 2 — Search images
Run this command to get image URLs:
PYTHONUTF8=1 python -c "
import os, json
from urllib.request import Request, urlopen
from pathlib import Path
for p in [Path('.env')]:
    if p.exists():
        for line in p.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, _, v = line.partition('=')
                k, v = k.strip(), v.strip().strip('\"\'')
                if k not in os.environ: os.environ[k] = v
data = json.dumps([{'keyword': '[KEYWORD]', 'location_code': 2704, 'language_code': 'vi', 'depth': 20}]).encode()
req = Request('https://api.dataforseo.com/v3/serp/google/images/live/advanced', data=data, method='POST', headers={'Authorization': os.environ['DATA_FOR_SEO_API_KEY'], 'Content-Type': 'application/json'})
items = json.loads(urlopen(req, timeout=30).read().decode()).get('tasks',[{}])[0].get('result',[{}])[0].get('items',[])
urls = [i['source_url'] for i in items if i.get('type')=='images_search' and any(e in i.get('source_url','').lower() for e in ['.jpg','.jpeg','.png','.webp'])][:3]
print(','.join(urls))
"

STEP 3 — Create Google Doc and update sheet
Run this command to create the Google Doc (pass image URLs from step 2):
PYTHONUTF8=1 python .claude/skills/lib/create_gdoc.py output/content/[keyword-slug].md --images "[COMMA_SEPARATED_IMAGE_URLS]"

This prints DOC_ID=... and DOC_URL=... — capture the DOC_URL.

Then update the sheet (extract the title from the first # line of your .md file):
PYTHONUTF8=1 python .claude/skills/lib/gsheets.py update "[SHEET_URL]" [ROW] C "[ARTICLE TITLE]"
PYTHONUTF8=1 python .claude/skills/lib/gsheets.py update "[SHEET_URL]" [ROW] D "[DOC_URL]"
PYTHONUTF8=1 python .claude/skills/lib/gsheets.py update "[SHEET_URL]" [ROW] E "Done"

Report back: keyword, title, doc URL, word count.
```

IMPORTANT: Launch ALL agents in a single message so they run in parallel.

### Step 3: Summary
After all agents complete, display:
```
| # | Keyword | Title | Words | Google Docs |
|---|---------|-------|-------|-------------|
| 1 | ...     | ...   | 2100  | [link]      |
...

All X articles written and attached to sheet.
```
