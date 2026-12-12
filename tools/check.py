#!/usr/bin/env python3
"""Verify a built site (spec "완료 확인"). Usage: python3 tools/check.py [_site]"""
import json, re, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
site = root / (sys.argv[1] if len(sys.argv) > 1 else "_site")
errors = []
BAD = ["확인 필요", "TODO", "placeholder", "example.com", "초안 (검토 전)", "미리보기 · 초안"]

# 1. no drafts in the repository's content/
for f in list((root / "content" / "articles").glob("*.json")) + list((root / "content" / "notices").glob("*.json")):
    if json.loads(f.read_text(encoding="utf-8")).get("status") != "검토완료":
        errors.append(f"draft stored in repository: {f.relative_to(root)}")

pages = sorted(p for p in site.rglob("*.html") if not (p.parent == site and (p.name.startswith("google") or p.name.startswith("naver")) and p.stat().st_size < 200))
for p in pages:
    s = p.read_text(encoding="utf-8")
    rel = p.relative_to(site).as_posix()
    # 2. internal links
    for h in re.findall(r'(?:href|src)="([^"#]+)"', s):
        if re.match(r"^[a-z]+:", h) or h.startswith("//"):
            continue
        t = (site / h.lstrip("/")) if h.startswith("/") else (p.parent / h)
        t = t.resolve()
        if t.is_dir(): t = t / "index.html"
        if not t.exists():
            errors.append(f"{rel}: broken link {h}")
    # 3. JSON-LD parses
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(j)
        except Exception as e: errors.append(f"{rel}: bad JSON-LD ({e})")
    # 4. no placeholders
    for b in BAD:
        if b in s:
            errors.append(f"{rel}: contains placeholder text {b!r}")
    # 5. html lang + title
    if not re.search(r'<html lang="(ko|en)">', s): errors.append(f"{rel}: missing html lang")
    if "<title>" not in s: errors.append(f"{rel}: missing title")

# 6. every Korean page has an English twin (and vice versa)
ko = {p.relative_to(site).as_posix() for p in pages if not p.relative_to(site).as_posix().startswith("en/")} - {"404.html"}
en = {p.relative_to(site / "en").as_posix() for p in (site / "en").rglob("*.html")} if (site / "en").exists() else set()
for x in sorted(ko ^ en):
    errors.append(f"page without language twin: {x}")
# 7. sitemap lists only existing pages
sm = site / "sitemap.xml"
if sm.exists():
    for loc in re.findall(r"<loc>https?://[^/]+/(.*?)</loc>", sm.read_text()):
        f = site / (loc or "index.html")
        if loc.endswith("/") or loc == "": f = site / loc / "index.html"
        if not f.exists(): errors.append(f"sitemap entry without page: {loc}")

if errors:
    print("\n".join(errors)); print(f"FAILED: {len(errors)} problem(s)"); sys.exit(1)
print(f"OK: {len(pages)} pages checked")
