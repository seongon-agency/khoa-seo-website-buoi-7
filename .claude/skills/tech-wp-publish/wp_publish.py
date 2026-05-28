#!/usr/bin/env python3
"""WordPress publisher — publish Google Docs to WordPress.

Usage:
    wp_publish.py publish <google-docs-url-or-id>     Publish a single doc
        [--keyword <main-keyword>]
        [--status draft|publish]
    wp_publish.py batch <file>                         Batch publish from file
        [--status draft|publish]
    wp_publish.py list                                 List recent WP posts
    wp_publish.py projects                             List publishing API projects

Supports two methods:
  1. Direct: Google Drive API export → WordPress REST API (default, no /pub URL needed)
  2. Publishing API: via seo-publishing-agent-api (requires /pub URLs)

Reads from .env: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN,
                 WP_URL, WP_USERNAME, WP_APP_PASSWORD, PUBLISH_API_URL
"""
import os, sys, json, re, base64, argparse, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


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


def get_google_token():
    body = urlencode({
        "client_id": os.environ.get("GOOGLE_CLIENT_ID", ""),
        "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET", ""),
        "refresh_token": os.environ.get("GOOGLE_REFRESH_TOKEN", ""),
        "grant_type": "refresh_token",
    }).encode()
    req = Request("https://oauth2.googleapis.com/token", data=body, method="POST",
                  headers={"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(urlopen(req, timeout=30).read().decode())["access_token"]


def extract_doc_id(url_or_id):
    """Extract Google Doc ID from URL or bare ID."""
    m = re.search(r"/document/d/([a-zA-Z0-9_-]+)", url_or_id)
    if m:
        return m.group(1)
    if re.match(r'^[a-zA-Z0-9_-]{20,}$', url_or_id):
        return url_or_id
    return None


def export_doc_html(doc_id, google_token):
    """Export Google Doc as clean HTML via Drive API."""
    req = Request(
        f"https://www.googleapis.com/drive/v3/files/{doc_id}/export?mimeType=text/html",
        headers={"Authorization": f"Bearer {google_token}"},
    )
    html = urlopen(req, timeout=60).read().decode("utf-8")

    # Get title from Drive API (more reliable than parsing H1)
    title = get_doc_title(doc_id, google_token)

    # Extract body content
    body_match = re.search(r'<body[^>]*>(.*)</body>', html, re.DOTALL)
    if body_match:
        html = body_match.group(1).strip()

    # Remove Google Docs specific classes and IDs
    html = re.sub(r' class="[^"]*"', '', html)
    html = re.sub(r' id="[^"]*"', '', html)

    # Upload base64 images to WordPress and replace in HTML
    html = upload_inline_images(html, title)

    return title, html


def upload_inline_images(html, post_title):
    """Find base64 images in HTML, upload to WordPress media library, replace src."""
    wp_url = os.environ.get("WP_URL", "").rstrip("/")
    wp_user = os.environ.get("WP_USERNAME", "")
    wp_pass = os.environ.get("WP_APP_PASSWORD", "")

    if not wp_url or not wp_user or not wp_pass:
        # Can't upload, strip base64 images instead
        return re.sub(r'<img[^>]+src="data:image[^"]*"[^>]*>', '', html)

    creds = base64.b64encode(f"{wp_user}:{wp_pass}".encode()).decode()
    img_count = 0

    def replace_base64_img(match):
        nonlocal img_count
        img_tag = match.group(0)
        src_match = re.search(r'src="(data:image/(\w+);base64,([^"]+))"', img_tag)
        if not src_match:
            return img_tag

        img_format = src_match.group(2)  # jpeg, png, etc.
        img_data = src_match.group(3)
        img_count += 1

        ext = "jpg" if img_format == "jpeg" else img_format
        filename = re.sub(r'[^a-zA-Z0-9]', '-', post_title.lower())[:40]
        filename = f"{filename}-img-{img_count}.{ext}"

        try:
            raw_bytes = base64.b64decode(img_data)
            req = Request(
                f"{wp_url}/wp-json/wp/v2/media",
                data=raw_bytes,
                method="POST",
                headers={
                    "Authorization": f"Basic {creds}",
                    "Content-Type": f"image/{img_format}",
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "User-Agent": "ClaudeCode-WP-Publisher/1.0",
                },
            )
            resp = json.loads(urlopen(req, timeout=60).read().decode("utf-8"))
            wp_img_url = resp.get("source_url", "")
            if wp_img_url:
                print(f"    Uploaded image {img_count}: {filename}", file=sys.stderr)
                return img_tag.replace(src_match.group(1), wp_img_url)
        except Exception as e:
            print(f"    Image upload failed: {e}", file=sys.stderr)

        # Fallback: remove the broken image
        return ""

    return re.sub(r'<img[^>]+src="data:image[^"]*"[^>]*/?\s*>', replace_base64_img, html)


def get_doc_title(doc_id, google_token):
    """Get document title from Google Drive API."""
    req = Request(
        f"https://www.googleapis.com/drive/v3/files/{doc_id}?fields=name",
        headers={"Authorization": f"Bearer {google_token}"},
    )
    data = json.loads(urlopen(req, timeout=15).read().decode())
    return data.get("name", "Untitled")


def wp_create_post(title, html_content, status="draft", keyword=None):
    """Create a WordPress post via REST API."""
    wp_url = os.environ.get("WP_URL", "").rstrip("/")
    wp_user = os.environ.get("WP_USERNAME", "")
    wp_pass = os.environ.get("WP_APP_PASSWORD", "")

    if not wp_url or not wp_user or not wp_pass:
        return {"success": False, "error": "WP_URL, WP_USERNAME, WP_APP_PASSWORD not set in .env"}

    creds = base64.b64encode(f"{wp_user}:{wp_pass}".encode()).decode()
    endpoint = f"{wp_url}/wp-json/wp/v2/posts"

    data = {
        "title": title,
        "content": html_content,
        "status": status,
    }

    req = Request(
        endpoint,
        data=json.dumps(data).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Basic {creds}",
            "Content-Type": "application/json",
            "User-Agent": "ClaudeCode-WP-Publisher/1.0",
        },
    )
    try:
        resp = json.loads(urlopen(req, timeout=60).read().decode("utf-8"))
        return {
            "success": True,
            "post_id": resp["id"],
            "title": resp["title"]["rendered"],
            "status": resp["status"],
            "link": resp["link"],
            "slug": resp["slug"],
        }
    except HTTPError as e:
        err_body = e.read().decode("utf-8")
        try:
            err = json.loads(err_body)
            return {"success": False, "error": f"WP API {e.code}: {err.get('message', err_body[:200])}"}
        except json.JSONDecodeError:
            return {"success": False, "error": f"WP API {e.code}: {err_body[:200]}"}


def publish_single(url_or_id, keyword=None, status="draft"):
    """Full flow: Google Doc → HTML export → WordPress post."""
    doc_id = extract_doc_id(url_or_id)
    if not doc_id:
        return {"success": False, "error": f"Cannot extract doc ID from: {url_or_id}"}

    print(f"Exporting Google Doc: {doc_id}...", file=sys.stderr)
    google_token = get_google_token()
    title, html = export_doc_html(doc_id, google_token)
    print(f"  Title: {title} ({len(html)} chars)", file=sys.stderr)

    print(f"  Publishing to WordPress ({status})...", file=sys.stderr)
    result = wp_create_post(title, html, status=status, keyword=keyword)

    if result["success"]:
        print(f"  Done: {result['link']}", file=sys.stderr)
    else:
        print(f"  Failed: {result['error']}", file=sys.stderr)

    return result


def batch_publish(file_path, status="draft"):
    """Batch publish from a file (one URL/ID per line, optionally url,keyword)."""
    path = Path(file_path)
    if not path.exists():
        print(f"ERROR: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",", 1)]
        items.append({"url": parts[0], "keyword": parts[1] if len(parts) > 1 else None})

    if not items:
        print("ERROR: No URLs found in file", file=sys.stderr)
        sys.exit(1)

    print(f"Batch publishing {len(items)} documents...\n", file=sys.stderr)

    results = []
    for i, item in enumerate(items):
        print(f"[{i+1}/{len(items)}]", file=sys.stderr, end=" ")
        result = publish_single(item["url"], keyword=item["keyword"], status=status)
        result["keyword"] = item["keyword"]
        results.append(result)
        if i < len(items) - 1:
            time.sleep(1)  # Rate limit

    # Summary
    ok = sum(1 for r in results if r["success"])
    print(f"\nDone: {ok}/{len(results)} published successfully", file=sys.stderr)

    print(json.dumps(results, ensure_ascii=False, indent=2))


def list_wp_posts(count=10):
    """List recent WordPress posts."""
    wp_url = os.environ.get("WP_URL", "").rstrip("/")
    wp_user = os.environ.get("WP_USERNAME", "")
    wp_pass = os.environ.get("WP_APP_PASSWORD", "")
    creds = base64.b64encode(f"{wp_user}:{wp_pass}".encode()).decode()

    req = Request(
        f"{wp_url}/wp-json/wp/v2/posts?per_page={count}&orderby=date&order=desc",
        headers={"Authorization": f"Basic {creds}", "User-Agent": "ClaudeCode/1.0"},
    )
    posts = json.loads(urlopen(req, timeout=30).read().decode("utf-8"))

    results = []
    for post in posts:
        results.append({
            "id": post["id"],
            "title": post["title"]["rendered"],
            "status": post["status"],
            "date": post["date"],
            "link": post["link"],
        })
    print(json.dumps(results, ensure_ascii=False, indent=2))


def list_projects():
    """List publishing API projects."""
    api_url = os.environ.get("PUBLISH_API_URL", "").rstrip("/")
    if not api_url:
        print("PUBLISH_API_URL not set", file=sys.stderr)
        return
    req = Request(f"{api_url}/api/projects/", headers={"User-Agent": "ClaudeCode/1.0"})
    result = json.loads(urlopen(req, timeout=30).read().decode("utf-8"))
    projects = result.get("projects", [])
    output = [{"id": p["project_id"], "name": p["project_name"], "wp_url": p["wordpress_url"], "status": p["status"]} for p in projects]
    print(json.dumps(output, ensure_ascii=False, indent=2))


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower().startswith("cp"):
        sys.stdout.reconfigure(encoding="utf-8")
    if sys.stderr.encoding and sys.stderr.encoding.lower().startswith("cp"):
        sys.stderr.reconfigure(encoding="utf-8")

    load_env()

    parser = argparse.ArgumentParser(description="Google Docs → WordPress publisher")
    subparsers = parser.add_subparsers(dest="command")

    pub = subparsers.add_parser("publish", help="Publish a single Google Doc")
    pub.add_argument("url", help="Google Docs URL or document ID")
    pub.add_argument("--keyword", help="Main keyword for SEO")
    pub.add_argument("--status", default="draft", choices=["draft", "publish"])

    bat = subparsers.add_parser("batch", help="Batch publish from file")
    bat.add_argument("file", help="File with URLs/IDs (one per line, optionally url,keyword)")
    bat.add_argument("--status", default="draft", choices=["draft", "publish"])

    subparsers.add_parser("list", help="List recent WP posts")
    subparsers.add_parser("projects", help="List publishing API projects")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "publish":
        result = publish_single(args.url, keyword=args.keyword, status=args.status)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "batch":
        batch_publish(args.file, status=args.status)
    elif args.command == "list":
        list_wp_posts()
    elif args.command == "projects":
        list_projects()


if __name__ == "__main__":
    main()
