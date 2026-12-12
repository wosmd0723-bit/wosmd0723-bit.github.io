#!/usr/bin/env python3
"""Build the site.

  python3 build.py                       -> _site/ (published content only; this is what GitHub Pages serves)
  python3 build.py --drafts DIR --out _preview   -> preview including drafts (never deployed)
"""
import argparse, re, shutil
from pathlib import Path
from sitegen import data as D
from sitegen import seo
from sitegen.pages import core, research, education, notices, activities

ROOT = Path(__file__).resolve().parent
MODULES = [core, research, education, notices, activities]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--drafts", help="folder with drafts (articles/, notices/) for a private preview")
    ap.add_argument("--out", default="_site")
    args = ap.parse_args()
    out = ROOT / args.out
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    data = D.load(ROOT / "content", args.drafts)
    records = []
    for lang in ("ko", "en"):
        for m in MODULES:
            records += m.generate(lang, data, out)
    shutil.copytree(ROOT / "assets", out / "assets")
    if (ROOT / "content" / "photos").is_dir():
        shutil.copytree(ROOT / "content" / "photos", out / "photos")
    # article figures: published ones from content/, plus drafts' in preview mode
    img_dirs = [ROOT / "content" / "articles" / "img"] + ([Path(args.drafts) / "articles" / "img"] if args.drafts else [])
    used = {m for a in data.articles for m in re.findall(r"education/img/([\w.-]+)", a["body"]["ko"] + a["body"]["en"])}
    for d in img_dirs:
        for f in (d.glob("*") if d.is_dir() else []):
            if f.name in used:
                (out / "education" / "img").mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out / "education" / "img" / f.name)
    seo.not_found(data, out)
    if not data.preview:
        seo.sitemap(records, out)
        # search-engine ownership files (Google/Naver HTML verification), published site only
        static = ROOT / "content" / "static"
        for f in (static.glob("*") if static.is_dir() else []):
            if f.is_file(): shutil.copy2(f, out / f.name)
    else:
        (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (out / ".nojekyll").write_text("")
    print(f"built {len(records)} pages into {out.name}/" + (" (preview with drafts)" if data.preview else ""))


if __name__ == "__main__":
    main()
