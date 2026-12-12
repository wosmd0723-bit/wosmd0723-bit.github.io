"""Notice list and notice pages."""
from ..layout import render, T, E, link, crumbs, article_ld
from .. import config
from .core import _write


def _cat(lang, n):
    return n["category"] if lang == "ko" else config.NOTICE_CATEGORIES[n["category"]]


def listing(lang, data, out):
    path = "notices.html"
    rows = "".join(f'<li><time datetime="{n["date"]}">{n["date"]}</time><span class="tag">{E(_cat(lang, n))}</span><a href="{link(lang, path, "notices/" + n["id"] + ".html")}">{E(n["title"][lang])}</a></li>' for n in data.notices)
    body = f"""<section class="phead"><div class="wrap"><h1>{T(lang, '공지', 'Notices')}</h1>
<p class="lead">{T(lang, '진료 일정 변경, 학회·강연, 언론 보도, 새 논문 소식을 알려 드립니다. 진료 일정은 병원 공식 페이지가 가장 정확합니다.', 'Clinic schedule changes, meetings and lectures, media coverage and new papers. For clinic hours, the official hospital page is always the most accurate.')}</p></div></section>
<section class="wrap"><ul class="notices">{rows}</ul></section>"""
    return _write(out, lang, path, render(lang, path, T(lang, "공지", "Notices"), T(lang, "이재남 교수 공지: 진료 일정, 학회·강연, 언론 보도, 논문 발표.", "Notices from Jaenam Lee, MD: clinic schedule, meetings, media and publications."),
                                          body, data, [crumbs(lang, (T(lang, "공지", "Notices"), path))]))


def notice(lang, data, out, n):
    path = f"notices/{n['id']}.html"
    extra = ""
    if n.get("end_date"): extra += f'<p class="small">{T(lang, "적용 기간", "Valid until")} {E(n["end_date"])}</p>'
    if n.get("link"): extra += f'<p><a class="more" href="{E(n["link"])}" rel="noopener">{T(lang, "관련 링크", "Related link")}</a></p>'
    body = f"""<section class="phead"><div class="wrap"><p class="kicker"><a href="{link(lang, path, 'notices.html')}">{T(lang, '공지', 'Notices')}</a> · {E(_cat(lang, n))}</p>
<h1>{E(n['title'][lang])}</h1><p class="byline"><time datetime="{n['date']}">{n['date']}</time></p></div></section>
<article class="wrap prose">{n['body'][lang]}{extra}</article>"""
    return _write(out, lang, path, render(lang, path, n["title"][lang], n["title"][lang], body, data,
                                          [article_ld(lang, n), crumbs(lang, (T(lang, "공지", "Notices"), "notices.html"), (n["title"][lang], path))],
                                          og_type="article", active="notices.html"))


def generate(lang, data, out):
    if not data.notices:
        return []
    return [listing(lang, data, out)] + [notice(lang, data, out, n) for n in data.notices]
