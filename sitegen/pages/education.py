"""Patient education list and article pages. Only published (검토완료) articles reach here, except in preview mode."""
from ..layout import render, T, E, link, up, crumbs, medical_page_ld
from .core import _write


def disclaimer(lang):
    return T(lang, "이 글은 일반적인 건강 정보이며 개별 진료를 대신하지 않습니다. 증상이 있으면 꼭 전문의와 상담하세요. 갑자기 팔다리에 힘이 빠지거나 대소변 조절이 안 되는 등 응급 증상이 있으면 즉시 119에 연락하거나 응급실을 찾으세요.",
             "This article is general health information and does not replace individual medical care. If you have symptoms, please see a specialist. For emergencies such as sudden weakness in the arms or legs or loss of bladder or bowel control, call emergency services (119 in Korea) or go to an emergency department.")


def _byline(lang, a):
    rv = a.get("reviewed")
    state = (f'{T(lang, "검토일", "Reviewed")} <time datetime="{E(rv)}">{E(rv)}</time>' if rv else T(lang, "초안 (검토 전)", "Draft (not yet reviewed)"))
    return f'{T(lang, "글", "By")} {T(lang, "이재남", "Jaenam Lee, MD")} · {state}'


def listing(lang, data, out):
    path = "education.html"
    card = lambda a: f'<li><a href="{link(lang, path, "education/" + a["slug"] + ".html")}"><span class="ct">{E(a["title"][lang])}</span><span class="cd">{E(a["desc"][lang])}</span></a></li>'
    groups = [("surgery", T(lang, "수술 안내", "Surgery guides"), T(lang, "수술을 앞둔 환자분과 가족을 위해 준비, 입원, 회복 과정을 정리했습니다.", "Preparation, hospital stay and recovery, for patients facing surgery and their families.")),
              ("condition", T(lang, "질환 이야기", "Conditions"), "")]
    cards = ""
    for kind, label, sub in groups:
        items = [a for a in data.articles if a.get("kind", "condition") == kind]
        if items:
            cards += f'<h2>{label}</h2>' + (f'<p class="muted">{sub}</p>' if sub else "") + f'<ul class="cards">{"".join(card(a) for a in items)}</ul>'
    body = f"""<section class="phead"><div class="wrap"><h1>{T(lang, '환자 교육', 'Patient Education')}</h1>
<p class="lead">{T(lang, '진료실에서 자주 받는 질문과 제가 환자분들께 드리는 안내책자를 바탕으로, 척추 질환과 수술을 이해하는 데 도움이 되는 글을 썼습니다.', 'Based on questions I often hear in clinic and the booklets I give my patients, these pages are meant to help you understand spine conditions and surgery.')}</p></div></section>
<section class="wrap edu-list">{cards}<p class="disc">{disclaimer(lang)}</p></section>"""
    return _write(out, lang, path, render(lang, path, T(lang, "환자 교육", "Patient Education"),
                                          T(lang, "척추 질환과 수술에 관한 환자 교육 글과 수술 안내.", "Patient education articles and surgery guides on spine conditions."), body, data,
                                          [crumbs(lang, (T(lang, "환자 교육", "Patient Education"), path))]))


def article(lang, data, out, a):
    path = f"education/{a['slug']}.html"
    def ref(r):
        links = []
        if r.get("doi"): links.append(f'<a href="https://doi.org/{E(r["doi"])}" rel="noopener">doi:{E(r["doi"])}</a>')
        if r.get("pmid"): links.append(f'<a href="https://pubmed.ncbi.nlm.nih.gov/{E(r["pmid"])}/" rel="noopener">PMID {E(r["pmid"])}</a>')
        if r.get("url"): links.append(f'<a href="{E(r["url"])}" rel="noopener">{E(r["url"])}</a>')
        return f'<li lang="en">{E(r["text"])} {" · ".join(links)}</li>'
    refs = "".join(ref(r) for r in a.get("references", []))
    refs_html = f'<h2>{T(lang, "참고문헌", "References")}</h2><ol class="refs">{refs}</ol>' if refs else ""
    body = f"""<section class="phead"><div class="wrap"><p class="kicker"><a href="{link(lang, path, 'education.html')}">{T(lang, '환자 교육', 'Patient Education')}</a></p>
<h1>{E(a['title'][lang])}</h1><p class="byline">{_byline(lang, a)}</p></div></section>
<article class="wrap prose" oncontextmenu="return !event.target.closest('figure.scan')">
 <p class="disc">{disclaimer(lang)}</p>
 {a['body'][lang].replace('{{ROOT}}', up(lang, path))}
 {refs_html}
</article>"""
    ld = medical_page_ld(lang, a)
    if not ld.get("lastReviewed"): ld.pop("lastReviewed", None)
    return _write(out, lang, path, render(lang, path, a["title"][lang], a["desc"][lang], body, data,
                                          [ld, crumbs(lang, (T(lang, "환자 교육", "Patient Education"), "education.html"), (a["title"][lang], path))],
                                          og_type="article", active="education.html"))


def generate(lang, data, out):
    if not data.articles:
        return []
    return [listing(lang, data, out)] + [article(lang, data, out, a) for a in data.articles]
