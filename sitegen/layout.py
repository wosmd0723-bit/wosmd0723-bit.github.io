"""Shared page frame (header, navigation, footer, meta tags) and JSON-LD helpers."""
import json, html
from . import config

E = html.escape
T = lambda lang, ko, en: ko if lang == "ko" else en
NAV = [  # (path, ko, en, section required to show it)
    ("index.html", "홈", "Home", None),
    ("about.html", "소개", "About", None),
    ("expertise.html", "진료 분야", "Expertise", None),
    ("research.html", "연구·논문", "Research", None),
    ("education.html", "환자 교육", "Patient Education", "articles"),
    ("activities.html", "학술 활동", "Academic Activities", None),
    ("notices.html", "공지", "Notices", "notices"),
    ("contact.html", "연락처", "Contact", None),
]
_COPY = None


def copy(lang):
    global _COPY
    if _COPY is None:
        from pathlib import Path
        _COPY = json.loads((Path(__file__).resolve().parent.parent / "content" / "copy.json").read_text(encoding="utf-8"))
    return _COPY[lang]


def prefix(lang):
    return "" if lang == "ko" else "en/"


def abs_url(lang, path):
    p = "" if path == "index.html" else path
    return f"{config.SITE_URL}/{prefix(lang)}{p}"


def up(lang, path):
    """Relative prefix from a page back to the site root (not the language root)."""
    return "../" * (path.count("/") + (1 if lang == "en" else 0))


def link(lang, path, target):
    """Relative link from page `path` to `target`, both inside the same language root."""
    return "../" * path.count("/") + target


def nav_items(data):
    return [n for n in NAV if n[3] is None or data.has(n[3])]


def render(lang, path, title, description, body, data, jsonld=(), alternate=True,
           og_image="portrait-headshot.jpg", og_type="website", active=None):
    other = "en" if lang == "ko" else "ko"
    root = up(lang, path)
    other_href = root + prefix(other) + path
    name = T(lang, "이재남", "Jaenam Lee")
    full = title if path == "index.html" else f"{title} | {T(lang, '이재남 · 척추정형외과', 'Jaenam Lee, MD · Spine Surgery')}"
    nav = "".join(
        f'<a href="{link(lang, path, p)}"{" aria-current=\"page\"" if p == (active or path) else ""}>{E(T(lang, ko, en))}</a>'
        for p, ko, en, _ in nav_items(data))
    alt = ""
    if alternate:
        alt = (f'<link rel="alternate" hreflang="ko" href="{abs_url("ko", path)}">\n'
               f'<link rel="alternate" hreflang="en" href="{abs_url("en", path)}">\n'
               f'<link rel="alternate" hreflang="x-default" href="{abs_url("ko", path)}">\n')
    verify = "".join(f'<meta name="{k}" content="{E(v)}">\n' for k, v in config.SITE_VERIFICATION.items() if v) if path == "index.html" and lang == "ko" else ""
    lds = "".join('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>\n" for o in jsonld)
    og_img = f'<meta property="og:image" content="{config.SITE_URL}/photos/{og_image}">\n' if og_image in data.photos else ""
    lang_switch = f'<a class="lang" href="{other_href}" hreflang="{other}" lang="{other}">{"English" if lang == "ko" else "한국어"}</a>' if alternate else ""
    preview = '<div class="preview">미리보기 · 초안 포함 (게시본 아님)</div>' if data.preview else ""
    c = copy(lang)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full)}</title>
<meta name="claude:search" content="Bilingual Korean and English academic website of an orthopedic spine surgeon: profile photo, first-person introduction, clinical expertise, full publication list with DOI and PubMed links, academic activities and official hospital contact. Restrained navy, white and light gray scholarly design.">
<meta name="description" content="{E(description)}">
<meta name="author" content="{E(name)}">
<link rel="canonical" href="{abs_url(lang, path)}">
{alt}<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(full)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:url" content="{abs_url(lang, path)}">
<meta property="og:locale" content="{T(lang, 'ko_KR', 'en_US')}">
<meta property="og:site_name" content="{E(T(lang, '이재남 교수', 'Jaenam Lee, MD'))}">
{og_img}<meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/style.css">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
{verify}{lds}</head>
<body>
{preview}<a class="skip" href="#main">{T(lang, '본문 바로가기', 'Skip to content')}</a>
<header class="top">
 <div class="wrap bar">
  <a class="brand" href="{link(lang, path, 'index.html')}"><span class="bn">{E(T(lang, '이재남', 'Jaenam Lee, MD'))}</span><span class="bs">{E(c['tagline'])}</span></a>
  {lang_switch}
 </div>
 <nav class="wrap nav" aria-label="{T(lang, '주 메뉴', 'Main menu')}">{nav}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
 <div class="wrap fgrid">
  <div><p class="fn">{E(T(lang, '이재남', 'Jaenam Lee, MD'))}</p>
  <p>{E(T(lang, '연세대학교 의과대학 정형외과학교실', 'Department of Orthopaedic Surgery, Yonsei University College of Medicine'))}<br>{E(T(lang, '강남세브란스병원', 'Gangnam Severance Hospital'))}</p></div>
  <div><p>{E(c['footer_note'])}</p>
  <p><a href="{config.DEPT_URL[lang]}" rel="noopener">{T(lang, '강남세브란스병원 정형외과 (공식)', 'Gangnam Severance Orthopaedic Surgery (official)')}</a></p></div>
 </div>
</footer>
</body>
</html>
"""


# ---------------------------------------------------------------- JSON-LD helpers
PERSON_ID = config.SITE_URL + "/#jaenam-lee"


def person_ld(lang, data):
    p = data.profile
    same = [config.PUBMED_SEARCH] + [p[k]["en"] for k in ("orcid", "hospital_profile") if k in p]
    o = {"@context": "https://schema.org", "@type": ["Person", "Physician"], "@id": PERSON_ID,
         "name": T(lang, "이재남", "Jaenam Lee"), "alternateName": ["Jaenam Lee", "이재남"],
         "honorificSuffix": "MD", "url": abs_url(lang, "index.html"), "sameAs": same,
         "affiliation": {"@type": "CollegeOrUniversity", "name": T(lang, "연세대학교 의과대학", "Yonsei University College of Medicine")},
         "worksFor": {"@type": "Hospital", "name": T(lang, "강남세브란스병원", "Gangnam Severance Hospital"),
                      "address": {"@type": "PostalAddress", "streetAddress": "211 Eonju-ro, Gangnam-gu",
                                  "addressLocality": "Seoul", "postalCode": "06273", "addressCountry": "KR"}},
         "medicalSpecialty": "https://schema.org/Musculoskeletal",
         "knowsAbout": [v[0] for v in copy(lang)["interests"].values()]}
    if "position" in p: o["jobTitle"] = p["position"][lang]
    if "portrait-headshot.jpg" in data.photos: o["image"] = config.SITE_URL + "/photos/portrait-headshot.jpg"
    if "email" in p: o["email"] = "mailto:" + p["email"]["en"]
    if "education" in p: o["alumniOf"] = {"@type": "CollegeOrUniversity", "name": T(lang, "연세대학교 의과대학", "Yonsei University College of Medicine")}
    return o


def breadcrumb_ld(lang, items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": abs_url(lang, p)}
                                for i, (n, p) in enumerate(items, 1)]}


def crumbs(lang, *items):
    return breadcrumb_ld(lang, [(T(lang, "홈", "Home"), "index.html")] + list(items))


def scholarly_ld(p, iso):
    pmid = p["identifiers"]["pmid"]
    return {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": p["title"][:110], "name": p["title"],
            "datePublished": iso, "inLanguage": "en",
            "identifier": [{"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]},
                           {"@type": "PropertyValue", "propertyID": "PMID", "value": pmid}],
            "sameAs": [f"https://doi.org/{p['doi']}", f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"],
            "isPartOf": {"@type": "Periodical", "name": p["journal"]["title"]},
            "author": [{"@type": "Person", "name": f'{a.get("fore_name", "")} {a["last_name"]}'.strip(),
                        **({"@id": PERSON_ID} if a.get("fore_name") in config.MY_FORE_NAMES else {})} for a in p["authors"]],
            "keywords": ", ".join(p.get("keywords") or [])}


def medical_page_ld(lang, a):
    return {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": a["title"][lang],
            "description": a["desc"][lang], "inLanguage": lang, "lastReviewed": a.get("reviewed") or None,
            "reviewedBy": {"@id": PERSON_ID}, "author": {"@id": PERSON_ID},
            "audience": {"@type": "PeopleAudience", "audienceType": "Patient"},
            "citation": [{"@type": "ScholarlyArticle" if r.get("doi") else "CreativeWork", "name": r["text"],
                          **({"sameAs": f"https://doi.org/{r['doi']}"} if r.get("doi") else {"url": r["url"]} if r.get("url") else {})}
                         for r in a.get("references", [])]}


def article_ld(lang, n):
    return {"@context": "https://schema.org", "@type": "Article", "headline": n["title"][lang][:110],
            "datePublished": n["date"], "inLanguage": lang, "author": {"@id": PERSON_ID}}
