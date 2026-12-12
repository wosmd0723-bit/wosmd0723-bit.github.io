"""sitemap.xml, robots.txt and 404 page."""
from .layout import abs_url, render, T
from . import config
from .data import today_seoul


def sitemap(records, out):
    today = today_seoul().isoformat()
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for r in records:
        alt = ""
        if r["has_alternate"]:
            alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{abs_url(l, r["path"])}"/>' for l in ("ko", "en"))
        lines.append(f'<url><loc>{abs_url(r["lang"], r["path"])}</loc><lastmod>{today}</lastmod>{alt}</url>')
    lines.append("</urlset>")
    (out / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {config.SITE_URL}/sitemap.xml\n", encoding="utf-8")


def not_found(data, out):
    body = """<section class="phead"><div class="wrap"><h1>페이지를 찾을 수 없습니다</h1><p class="lead">Page not found.</p>
<p><a class="btn" href="/">홈으로</a> <a class="btn ghost" href="/en/">English home</a></p></div></section>"""
    html = render("ko", "404.html", "페이지를 찾을 수 없습니다 · Page not found", "404", body, data, alternate=False)
    html = html.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"')
    (out / "404.html").write_text(html, encoding="utf-8")
