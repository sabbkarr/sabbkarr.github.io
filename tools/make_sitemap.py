#!/usr/bin/env python3
"""Regenerate sitemap.xml from the site's pages and its published blog posts.

Usage (from the repository root):
    python3 tools/make_sitemap.py

Lists every top-level page plus each blog post that exists in blog/index.json,
has a blog/posts/<slug>.html page, and is not marked `draft: true`. Run it
after publishing a post, then commit sitemap.xml.
"""
import json, pathlib, re

BASE = "https://sabbkarr.github.io/"
root = pathlib.Path(__file__).resolve().parent.parent
pages = ["", "research.html", "bio.html", "news.html", "projects.html", "publications.html", "blog/", "contact.html"]
entries = [(BASE + p, None) for p in pages]
idx = json.loads((root / "blog/index.json").read_text())
for slug in idx.get("posts", []):
    md = root / "blog/content" / f"{slug}.md"
    page = root / "blog/posts" / f"{slug}.html"
    if not (md.exists() and page.exists()):
        continue
    front = re.match(r"---\n(.*?)\n---", md.read_text(encoding="utf-8"), re.S)
    meta = dict(l.split(":", 1) for l in (front.group(1).splitlines() if front else []) if ":" in l)
    if meta.get("draft", "").strip().lower() == "true":
        continue
    entries.append((f"{BASE}blog/posts/{slug}.html", meta.get("date", "").strip() or None))
lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for url, date in entries:
    lines.append("  <url>")
    lines.append(f"    <loc>{url}</loc>")
    if date:
        lines.append(f"    <lastmod>{date}</lastmod>")
    lines.append("  </url>")
lines.append("</urlset>")
(root / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote sitemap.xml with {len(entries)} URLs.")
