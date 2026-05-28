#!/usr/bin/env python3
"""Google Sheets helper — read/write rows for SEO content pipeline.

Usage:
    gsheets.py read <sheet-url>                      Read all rows
    gsheets.py read <sheet-url> --missing <column>   Read rows where column is empty
    gsheets.py update <sheet-url> <row> <col> <val>  Update a single cell
    gsheets.py batch-update <sheet-url> <json-file>  Batch update cells from JSON

Expected sheet columns (1-indexed):
  A=#, B=Keyword, C=Title, D=Google Docs URL,
  E=Content Status, F=WP Publish Status, G=WordPress URL
"""
import os, sys, json, re
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
COLUMN_MAP = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4, "F": 5, "G": 6}


def load_env():
    for p in [Path.cwd() / ".env", PROJECT_ROOT / ".env"]:
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    k, v = k.strip(), v.strip().strip("\"'")
                    if k not in os.environ:
                        os.environ[k] = v


def get_token():
    body = urlencode({
        "client_id": os.environ["GOOGLE_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    req = Request("https://oauth2.googleapis.com/token", data=body, method="POST",
                  headers={"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(urlopen(req, timeout=30).read().decode())["access_token"]


def extract_sheet_id(url):
    m = re.search(r"/spreadsheets/d/([a-zA-Z0-9_-]+)", url)
    return m.group(1) if m else url


def read_sheet(sheet_url, sheet_name="Content Pipeline"):
    """Read all data rows (skip header). Returns list of dicts."""
    from urllib.parse import quote
    token = get_token()
    sheet_id = extract_sheet_id(sheet_url)
    range_str = quote(f"{sheet_name}!A1:G100")

    req = Request(
        f"https://sheets.googleapis.com/v4/spreadsheets/{sheet_id}/values/{range_str}",
        headers={"Authorization": f"Bearer {token}"},
    )
    data = json.loads(urlopen(req, timeout=30).read().decode())
    rows = data.get("values", [])

    if len(rows) < 2:
        return []

    headers = rows[0]
    results = []
    for i, row in enumerate(rows[1:], start=2):  # row 2 in sheet
        # Pad row to 7 columns
        while len(row) < 7:
            row.append("")
        results.append({
            "row": i,
            "num": row[0],
            "keyword": row[1],
            "title": row[2],
            "docs_url": row[3],
            "content_status": row[4],
            "wp_status": row[5],
            "wp_url": row[6],
        })

    return results


def read_missing(sheet_url, column, sheet_name="Content Pipeline"):
    """Read rows where the given column is empty."""
    rows = read_sheet(sheet_url, sheet_name)
    col_key = {
        "D": "docs_url", "E": "content_status",
        "F": "wp_status", "G": "wp_url",
    }.get(column.upper(), column)

    return [r for r in rows if not r.get(col_key, "").strip()]


def update_cell(sheet_url, row, col, value, sheet_name="Content Pipeline"):
    """Update a single cell. col is letter (A-H), row is number (2+)."""
    from urllib.parse import quote
    token = get_token()
    sheet_id = extract_sheet_id(sheet_url)
    cell = quote(f"{sheet_name}!{col}{row}")

    req = Request(
        f"https://sheets.googleapis.com/v4/spreadsheets/{sheet_id}/values/{cell}?valueInputOption=USER_ENTERED",
        data=json.dumps({"values": [[value]]}).encode(),
        method="PUT",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    urlopen(req, timeout=15)


def batch_update_cells(sheet_url, updates, sheet_name="Content Pipeline"):
    """Batch update multiple cells. updates = [{"row": 2, "col": "D", "value": "..."}]"""
    from urllib.parse import quote
    token = get_token()
    sheet_id = extract_sheet_id(sheet_url)

    data = {
        "valueInputOption": "USER_ENTERED",
        "data": [
            {"range": f"'{sheet_name}'!{u['col']}{u['row']}", "values": [[u["value"]]]}
            for u in updates
        ],
    }

    req = Request(
        f"https://sheets.googleapis.com/v4/spreadsheets/{sheet_id}/values:batchUpdate",
        data=json.dumps(data).encode(),
        method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    urlopen(req, timeout=30)


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower().startswith("cp"):
        sys.stdout.reconfigure(encoding="utf-8")
    load_env()

    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    cmd = sys.argv[1]
    sheet_url = sys.argv[2]

    if cmd == "read":
        if "--missing" in sys.argv:
            col = sys.argv[sys.argv.index("--missing") + 1]
            rows = read_missing(sheet_url, col)
        else:
            rows = read_sheet(sheet_url)
        print(json.dumps(rows, ensure_ascii=False, indent=2))

    elif cmd == "update":
        if len(sys.argv) < 6:
            print("Usage: gsheets.py update <url> <row> <col> <value>", file=sys.stderr)
            sys.exit(1)
        update_cell(sheet_url, int(sys.argv[3]), sys.argv[4], sys.argv[5])
        print(f"Updated {sys.argv[4]}{sys.argv[3]}")

    elif cmd == "batch-update":
        if len(sys.argv) < 4:
            print("Usage: gsheets.py batch-update <url> <json-file>", file=sys.stderr)
            sys.exit(1)
        with open(sys.argv[3], encoding="utf-8") as f:
            updates = json.load(f)
        batch_update_cells(sheet_url, updates)
        print(f"Updated {len(updates)} cells")


if __name__ == "__main__":
    main()
