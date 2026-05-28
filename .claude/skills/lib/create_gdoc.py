#!/usr/bin/env python3
"""Create a Google Doc from a markdown file with heading styles and images.

Usage:
    create_gdoc.py <md-file> [--images url1,url2,...] [--title "Custom title"]

Reads a .md file with # H1, ## H2, ### H3 markdown headings.
Creates a Google Doc, applies heading styles, inserts images, shares publicly.

Output (stdout):
    DOC_ID=<id>
    DOC_URL=https://docs.google.com/document/d/<id>/edit
"""
import os, sys, json, argparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from pathlib import Path


def load_env():
    for p in [Path.cwd() / ".env", Path(__file__).resolve().parent.parent.parent.parent / ".env"]:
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


def api(token, url, data=None, method="POST"):
    body = json.dumps(data).encode("utf-8") if data else None
    req = Request(url, data=body, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8",
    })
    try:
        return json.loads(urlopen(req, timeout=60).read().decode())
    except HTTPError as e:
        err = e.read().decode()
        print(f"API Error {e.code}: {err[:500]}", file=sys.stderr)
        raise


def parse_md(filepath):
    """Parse markdown file into list of (style, text) items.

    Recognizes # H1, ## H2, ### H3 headings.
    Merges consecutive body lines into paragraphs.
    Strips markdown bold (**) and bullet (- ) markers.
    """
    text = Path(filepath).read_text(encoding="utf-8")
    lines = text.split("\n")

    raw = []
    for line in lines:
        s = line.rstrip()
        if s.startswith("### "):
            raw.append(("HEADING_3", s[4:].strip()))
        elif s.startswith("## "):
            raw.append(("HEADING_2", s[3:].strip()))
        elif s.startswith("# "):
            raw.append(("HEADING_1", s[2:].strip()))
        elif s == "":
            raw.append(("EMPTY", ""))
        else:
            # Strip markdown artifacts
            clean = s.replace("**", "").lstrip("- ")
            raw.append(("NORMAL_TEXT", clean))

    # Merge consecutive NORMAL_TEXT into paragraphs, skip EMPTYs
    merged = []
    i = 0
    while i < len(raw):
        style, txt = raw[i]
        if style == "NORMAL_TEXT":
            para = [txt]
            j = i + 1
            while j < len(raw) and raw[j][0] == "NORMAL_TEXT":
                para.append(raw[j][1])
                j += 1
            merged.append(("NORMAL_TEXT", "\n".join(para)))
            i = j
        elif style == "EMPTY":
            i += 1
        else:
            merged.append((style, txt))
            i += 1

    return merged


def create_doc(token, title, content_items, image_urls):
    """Create Google Doc, insert content, apply styles, insert images, share."""

    # 1. Create the document
    doc = api(token, "https://docs.googleapis.com/v1/documents", {"title": title})
    doc_id = doc["documentId"]
    print(f"DOC_ID={doc_id}")

    # 2. Build text insertion requests (forward order from index 1)
    requests = []
    style_ranges = []
    idx = 1

    for style, text in content_items:
        text_with_nl = text + "\n"
        requests.append({
            "insertText": {
                "location": {"index": idx},
                "text": text_with_nl,
            }
        })
        if style in ("HEADING_1", "HEADING_2", "HEADING_3"):
            style_ranges.append((idx, idx + len(text_with_nl), style))
        idx += len(text_with_nl)

    # Add heading style updates
    for start, end, style in style_ranges:
        requests.append({
            "updateParagraphStyle": {
                "range": {"startIndex": start, "endIndex": end},
                "paragraphStyle": {"namedStyleType": style},
                "fields": "namedStyleType",
            }
        })

    # Execute in chunks of 50
    for i in range(0, len(requests), 50):
        chunk = requests[i:i + 50]
        api(token, f"https://docs.googleapis.com/v1/documents/{doc_id}:batchUpdate",
            {"requests": chunk})

    # 3. Insert images after H2 headings (max 3 images)
    if image_urls:
        # Re-read doc to get current indices
        doc = api(token, f"https://docs.googleapis.com/v1/documents/{doc_id}", method="GET")
        body_content = doc.get("body", {}).get("content", [])

        # Find end indices of H2 paragraphs
        h2_positions = []
        for elem in body_content:
            if "paragraph" in elem:
                pstyle = elem["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
                if pstyle == "HEADING_2":
                    h2_positions.append(elem.get("endIndex", 0))

        # Pair images with H2 positions (skip first H2, use 2nd, 3rd, 4th...)
        pairs = list(zip(h2_positions[1:], image_urls[:3]))

        # Insert from bottom to top so indices don't shift
        for pos, url in reversed(pairs):
            try:
                api(token, f"https://docs.googleapis.com/v1/documents/{doc_id}:batchUpdate", {
                    "requests": [
                        {"insertText": {"location": {"index": pos}, "text": "\n"}},
                        {"insertInlineImage": {
                            "location": {"index": pos},
                            "uri": url,
                            "objectSize": {
                                "width": {"magnitude": 450, "unit": "PT"},
                                "height": {"magnitude": 250, "unit": "PT"},
                            },
                        }},
                        {"insertText": {"location": {"index": pos}, "text": "\n"}},
                    ]
                })
            except Exception as e:
                print(f"Warning: image insert failed: {e}", file=sys.stderr)

    # 4. Share publicly
    api(token, f"https://www.googleapis.com/drive/v3/files/{doc_id}/permissions",
        {"role": "reader", "type": "anyone"})

    url = f"https://docs.google.com/document/d/{doc_id}/edit"
    print(f"DOC_URL={url}")
    return doc_id, url


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower().startswith("cp"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Create Google Doc from markdown")
    parser.add_argument("md_file", help="Path to the .md article file")
    parser.add_argument("--images", default="", help="Comma-separated image URLs")
    parser.add_argument("--title", default="", help="Custom doc title (default: first H1)")
    args = parser.parse_args()

    load_env()
    token = get_token()

    content_items = parse_md(args.md_file)

    # Use custom title or extract from first H1
    title = args.title
    if not title:
        for style, text in content_items:
            if style == "HEADING_1":
                title = text
                break
        if not title:
            title = Path(args.md_file).stem.replace("-", " ").title()

    image_urls = [u.strip() for u in args.images.split(",") if u.strip()]

    create_doc(token, title, content_items, image_urls)


if __name__ == "__main__":
    main()
