"""Academic activities: awards, memberships, presentations, editorial roles, teaching. Empty sections are hidden."""
from ..layout import render, T, E, link, crumbs
from .core import _write

SECTIONS = [("awards", "수상", "Awards"), ("memberships", "학회 활동", "Society memberships and roles"),
            ("presentations", "학회 발표", "Presentations"), ("editorial", "편집·심사", "Editorial and peer review"),
            ("teaching", "교육", "Teaching")]


def generate(lang, data, out):
    path = "activities.html"; html = ""
    for key, ko, en in SECTIONS:
        items = [i for i in data.activities.get(key, []) if i.get(lang)]
        if not items:
            continue
        rows = ""
        for i in items:
            d = i.get("date", "")
            extra = f'<span class="det">{E(i["detail_" + lang])}</span>' if i.get("detail_" + lang) else ""
            refs = []
            if i.get("related_pmid"): refs.append(f'<a href="{link(lang, path, "research/pmid-" + i["related_pmid"] + ".html")}">{T(lang, "관련 논문", "Related paper")}</a>')
            if i.get("show_source") and i["source"].startswith("http"): refs.append(f'<a href="{E(i["source"])}" rel="noopener">{T(lang, "보도", "News report")}</a>')
            title_lang = ' lang="en"' if key == "presentations" else ""
            rows += f'<li><span class="d">{E(d[:7].replace("-", ". ") if d else "")}</span><div><strong{title_lang}>{E(i[lang])}</strong>{extra}{"<span class=\"refs-inline\">" + " · ".join(refs) + "</span>" if refs else ""}</div></li>'
        html += f'<h2>{T(lang, ko, en)}</h2><ul class="tl act">{rows}</ul>'
    body = f"""<section class="phead"><div class="wrap"><h1>{T(lang, '학술 활동', 'Academic Activities')}</h1></div></section>
<section class="wrap prose">{html}</section>"""
    return [_write(out, lang, path, render(lang, path, T(lang, "학술 활동", "Academic Activities"),
                                           T(lang, "이재남 교수의 수상, 학회 활동, 학회 발표.", "Awards, society roles and presentations of Jaenam Lee, MD."), body, data,
                                           [crumbs(lang, (T(lang, "학술 활동", "Academic Activities"), path))]))]
