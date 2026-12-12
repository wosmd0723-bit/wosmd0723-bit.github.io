"""Publication list (by year) and one page per paper."""
from ..layout import render, T, E, link, crumbs, scholarly_ld
from ..data import pub_date, my_position, cite
from .. import config
from .core import _write


def _authors(p):
    return ", ".join(f"<strong>{E(a['last_name'] + ' ' + a.get('initials', ''))}</strong>" if a.get("fore_name") in config.MY_FORE_NAMES
                     else E(f"{a['last_name']} {a.get('initials', '')}".strip()) for a in p["authors"])


def _links(p):
    pmid = p["identifiers"]["pmid"]; pmc = p["identifiers"].get("pmc")
    return (f'<a href="https://doi.org/{E(p["doi"])}" rel="noopener">DOI</a><a href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/" rel="noopener">PubMed</a>'
            + (f'<a href="https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/" rel="noopener">PMC</a>' if pmc else ""))


def listing(lang, data, out):
    path = "research.html"; years = {}
    for p in data.publications: years.setdefault(p["publication_date"]["year"], []).append(p)
    html = ""
    for y, ps in sorted(years.items(), reverse=True):
        html += f'<h2 class="yr">{y}</h2><ol class="pubs">'
        for p in ps:
            iso, lab = pub_date(p); pos, _ = my_position(p)
            tag = f' <span class="tag">{T(lang, "제1저자", "First author")}</span>' if pos == 1 else ""
            html += (f'<li class="pub"><h3 lang="en"><a href="{link(lang, path, "research/pmid-" + p["identifiers"]["pmid"] + ".html")}">{E(p["title"])}</a></h3>'
                     f'<p class="au" lang="en">{_authors(p)}</p><p class="meta"><i>{E(p["journal"]["iso_abbreviation"])}</i> {E(lab)} {E(cite(p))}{tag}</p>'
                     f'<p class="links">{_links(p)}</p></li>')
        html += "</ol>"
    firsts = sum(1 for p in data.publications if my_position(p)[0] == 1)
    n = len(data.publications)
    body = f"""<section class="phead"><div class="wrap"><h1>{T(lang, '연구·논문', 'Research and Publications')}</h1>
<p class="lead">{T(lang, f'PubMed에 실린 제 논문 {n}편입니다(제1저자 {firsts}편). 최신 논문부터 연도순으로 정리했습니다.', f'My {n} PubMed-indexed papers, {firsts} as first author, newest first.')}</p>
<p class="small"><a href="{config.PUBMED_SEARCH}" rel="noopener">{T(lang, 'PubMed에서 보기', 'View on PubMed')}</a>{' · <a href="' + E(data.profile['orcid']['en']) + '" rel="noopener">ORCID</a>' if 'orcid' in data.profile else ''}</p></div></section>
<section class="wrap research">{html}</section>"""
    desc = T(lang, f"이재남 교수의 PubMed 등재 논문 {n}편. 연도순 목록과 DOI, PubMed, PMC 링크.", f"{n} PubMed-indexed publications of Jaenam Lee, MD, by year, with DOI, PubMed and PMC links.")
    return _write(out, lang, path, render(lang, path, T(lang, "연구·논문", "Research and Publications"), desc, body, data,
                                          [crumbs(lang, (T(lang, "연구·논문", "Research"), path))]))


def paper(lang, data, out, p):
    pmid = p["identifiers"]["pmid"]; path = f"research/pmid-{pmid}.html"; iso, lab = pub_date(p); pos, n = my_position(p)
    affs = []
    for a in p["authors"]:
        for af in a.get("affiliations", []):
            if af not in affs: affs.append(af)
    rows = [(T(lang, "학술지", "Journal"), f"<i>{E(p['journal']['title'])}</i>"),
            (T(lang, "출판", "Published"), f"<time datetime='{iso}'>{E(lab)}</time> {E(cite(p))}"),
            (T(lang, "논문 유형", "Article type"), E(", ".join(p.get("article_types") or []))),
            (T(lang, "제 저자 순서", "My author position"), f"{pos} / {n}" if pos else "—"),
            ("DOI", f'<a href="https://doi.org/{E(p["doi"])}" rel="noopener">{E(p["doi"])}</a>'),
            ("PubMed", f'<a href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/" rel="noopener">PMID {pmid}</a>')]
    if p["identifiers"].get("pmc"):
        rows.append(("PMC", f'<a href="https://pmc.ncbi.nlm.nih.gov/articles/{p["identifiers"]["pmc"]}/" rel="noopener">{p["identifiers"]["pmc"]} ({T(lang, "무료 전문", "free full text")})</a>'))
    kws = p.get("keywords") or []
    summ = p.get(f"summary_{lang}")
    body = f"""<section class="phead"><div class="wrap"><p class="kicker"><a href="{link(lang, path, 'research.html')}">{T(lang, '연구·논문', 'Research')}</a></p>
<h1 class="ptitle" lang="en">{E(p['title'])}</h1><p class="au" lang="en">{_authors(p)}</p></div></section>
<section class="wrap prose">
 <table class="kv">{''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)}</table>
 {f'<h2>{T(lang, "쉬운 말 요약", "In plain words")}</h2><p>{E(summ)}</p>' if summ else ''}
 {('<h2>' + T(lang, '키워드', 'Keywords') + '</h2><ul class="chips small" lang="en">' + ''.join(f'<li>{E(k)}</li>' for k in kws) + '</ul>') if kws else ''}
 <p><a class="more" href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/" rel="noopener">{T(lang, 'PubMed에서 초록 읽기', 'Read the abstract on PubMed')}</a></p>
 <h2>{T(lang, '저자 소속', 'Author affiliations')}</h2><ul class="plain small" lang="en">{''.join(f'<li>{E(a)}</li>' for a in affs)}</ul>
 <h2>{T(lang, '인용', 'Cite')}</h2>
 <p class="cite" lang="en">{E(', '.join(f"{a['last_name']} {a.get('initials', '')}".strip() for a in p['authors']))}. {E(p['title'])} <i>{E(p['journal']['iso_abbreviation'])}</i>. {E(p['publication_date']['year'])};{E(cite(p))}. doi:{E(p['doi'])}. PMID: {pmid}.</p>
 <p class="small">{T(lang, '서지 정보 출처: PubMed', 'Bibliographic data: PubMed')}</p>
</section>"""
    title = p["title"] if len(p["title"]) <= 70 else p["title"][:68] + "…"
    return _write(out, lang, path, render(lang, path, title, f'{p["journal"]["iso_abbreviation"]} {p["publication_date"]["year"]}. {p["title"][:140]}', body, data,
                                          [scholarly_ld(p, iso), crumbs(lang, (T(lang, "연구·논문", "Research"), "research.html"), (title, path))],
                                          og_type="article", active="research.html"))


def generate(lang, data, out):
    return [listing(lang, data, out)] + [paper(lang, data, out, p) for p in data.publications]
