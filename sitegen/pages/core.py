"""Home, About, Clinical Expertise and Contact pages."""
from ..layout import render, copy, T, E, link, up, person_ld, crumbs
from .. import config
from ..data import pub_date


def _write(out, lang, path, html):
    f = out / ("" if lang == "ko" else "en") / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(html, encoding="utf-8")
    return {"path": path, "lang": lang, "has_alternate": True}


def _photo(lang, path, data, name, alt, cls="", w=None, h=None, eager=False):
    if name not in data.photos:
        return ""
    size = f' width="{w}" height="{h}"' if w else ""
    return f'<img class="{cls}" src="{up(lang, path)}photos/{name}" alt="{E(alt)}"{size}{"" if eager else " loading=\"lazy\""}>'


def home(lang, data, out):
    c = copy(lang); path = "index.html"; p = data.profile
    photo = _photo(lang, path, data, "portrait-home.webp", T(lang, "이재남 교수 프로필 사진", "Portrait of Dr. Jaenam Lee"), "hero-img", 1200, 1200, True)
    links = [(n[0], n[1], n[2]) for n in __import__("sitegen.layout", fromlist=["nav_items"]).nav_items(data) if n[0] != "index.html"]
    keys = {"about.html": "about", "expertise.html": "expertise", "research.html": "research", "education.html": "education",
            "activities.html": "activities", "notices.html": "notices", "contact.html": "contact"}
    cards = "".join(f'<li><a href="{link(lang, path, href)}"><span class="ct">{E(T(lang, ko, en))}</span><span class="cd">{E(c["home_links"][keys[href]])}</span></a></li>'
                    for href, ko, en in links)
    pos = E(p["position"][lang]) if "position" in p else ""
    body = f"""
<section class="hero{' has-photo' if photo else ''}">
 <div class="wrap hgrid">
  <div class="htext">
   <p class="kicker">{E(p['credential'][lang]) if 'credential' in p else ''}</p>
   <h1>{T(lang, '이재남', 'Jaenam Lee, MD')}<span class="alt" lang="{T(lang, 'en', 'ko')}">{T(lang, 'Jaenam Lee, MD', '이재남')}</span></h1>
   <p class="pos">{pos}<br>{E(p['hospital'][lang]) if 'hospital' in p else ''}</p>
   <p class="lead">{E(c['hero_intro'])}</p>
   <p class="cta"><a class="btn" href="{link(lang, path, 'research.html')}">{T(lang, '연구·논문', 'Publications')}</a><a class="btn ghost" href="{link(lang, path, 'contact.html')}">{T(lang, '진료 예약 안내', 'Appointments')}</a></p>
  </div>
  {f'<div class="hphoto">{photo}</div>' if photo else ''}
 </div>
</section>
<section class="wrap explore">
 <h2>{E(c['home_links_title'])}</h2>
 <ul class="cards">{cards}</ul>
</section>"""
    desc = T(lang, "강남세브란스병원 척추정형외과 이재남 교수(연세대학교 의과대학 정형외과 진료교수)의 학술 웹사이트. 경추 척수병증, 상부 경추, 환축추 불안정성, 경추 유합술, 논문과 학술 활동.",
             "Academic website of Jaenam Lee, MD, Clinical Professor of Orthopaedic Surgery at Yonsei University and spine surgeon at Gangnam Severance Hospital, Seoul: cervical myelopathy, upper cervical spine, publications and academic activities.")
    ld = [person_ld(lang, data), {"@context": "https://schema.org", "@type": "WebSite", "name": T(lang, "이재남 교수", "Jaenam Lee, MD"),
                                  "url": config.SITE_URL + "/" + ("" if lang == "ko" else "en/"), "inLanguage": lang}]
    return _write(out, lang, path, render(lang, path, T(lang, "이재남 교수 | 척추정형외과 · 강남세브란스병원", "Jaenam Lee, MD | Spine Surgeon · Gangnam Severance Hospital"),
                                          desc, body, data, ld, og_type="profile"))


def _timeline(lang, items):
    return '<ul class="tl">' + "".join(f'<li><span class="d">{E(i.get("date", ""))}</span><span>{E(i[lang])}</span></li>' for i in items if i.get(lang)) + "</ul>"


def about(lang, data, out):
    c = copy(lang); path = "about.html"; p = data.profile
    head = _photo(lang, path, data, "portrait-headshot.jpg", T(lang, "이재남 교수", "Dr. Jaenam Lee"), "headshot", 848, 1200)
    orp = _photo(lang, path, data, "or-two-surgeons.jpg", T(lang, "수술 중인 이재남 교수와 동료", "Dr. Lee operating with a colleague"), "wide", 1600, 1067)
    sections = ""
    for key, ko, en in (("education", "학력", "Education"), ("training", "수련과 경력", "Training and appointments")):
        if key in p:
            sections += f"<h2>{T(lang, ko, en)}</h2>{_timeline(lang, p[key])}"
    links = []
    if "orcid" in p: links.append(f'<li><a href="{E(p["orcid"]["en"])}" rel="noopener">ORCID</a> <span class="small">{E(p["orcid"]["en"].rsplit("/", 1)[-1])}</span></li>')
    links.append(f'<li><a href="{config.PUBMED_SEARCH}" rel="noopener">PubMed</a></li>')
    if "hospital_profile" in p: links.append(f'<li><a href="{E(p["hospital_profile"]["en"])}" rel="noopener">{T(lang, "강남세브란스병원 의료진 프로필", "Gangnam Severance Hospital profile")}</a></li>')
    intro = "".join(f"<p>{E(x)}</p>" for x in c["about_intro"])
    body = f"""<section class="phead"><div class="wrap"><h1>{T(lang, '소개', 'About')}</h1></div></section>
<section class="wrap about">
 <div class="agrid">
  {f'<figure class="aphoto">{head}</figure>' if head else ''}
  <div class="prose">
   <p class="pos">{E(p['position'][lang]) if 'position' in p else ''}<br>{E(p['hospital'][lang]) if 'hospital' in p else ''}</p>
   {intro}
   {sections}
   <h2>{T(lang, '연구 프로필', 'Research profiles')}</h2><ul class="plain">{''.join(links)}</ul>
  </div>
 </div>
 {f'<figure class="orfig">{orp}<figcaption>{E(c["photo_caption_or"])}</figcaption></figure>' if orp else ''}
</section>"""
    desc = T(lang, "이재남 교수 소개: 학력, 수련, 진료 철학과 연구 프로필(ORCID, PubMed, 병원 프로필).", "About Jaenam Lee, MD: education, training, approach to care and research profiles (ORCID, PubMed, hospital profile).")
    return _write(out, lang, path, render(lang, path, T(lang, "소개", "About"), desc, body, data,
                                          [person_ld(lang, data), crumbs(lang, (T(lang, "소개", "About"), path))], og_type="profile"))


def expertise(lang, data, out):
    c = copy(lang); path = "expertise.html"; pubs = {p["identifiers"]["pmid"]: p for p in data.publications}
    edu = {a["slug"] for a in data.articles}
    edu_map = {"cervical-myelopathy": "cervical-myelopathy", "atlantoaxial": "atlantoaxial-instability",
               "upper-cervical": "atlantoaxial-instability", "fusion": "cervical-pseudarthrosis"}
    secs = ""
    for slug, (title, text, ids) in c["interests"].items():
        rel = "".join(f'<li><a href="{link(lang, path, "research/pmid-" + i + ".html")}">{E(pubs[i]["title"])}</a> <span class="small">{pub_date(pubs[i])[0][:4]} · <i>{E(pubs[i]["journal"]["iso_abbreviation"])}</i></span></li>' for i in ids if i in pubs)
        e = edu_map.get(slug)
        more = f'<p><a class="more" href="{link(lang, path, "education/" + e + ".html")}">{T(lang, "환자 교육 글 읽기", "Read the patient guide")}</a></p>' if e in edu else ""
        secs += f'<section class="exp" id="{slug}"><h2>{E(title)}</h2><p>{E(text)}</p>' + (f'<h3>{T(lang, "관련 논문", "Related papers")}</h3><ul class="plain small-list">{rel}</ul>' if rel else "") + more + "</section>"
    hs = data.profile.get("hospital_specialties")
    hosp = f'<section class="panel"><h2>{E(c["hospital_specialties_title"])}</h2><ul class="chips">{"".join(f"<li>{E(x)}</li>" for x in hs[lang])}</ul></section>' if hs else ""
    orp = _photo(lang, path, data, "or-team.jpg", T(lang, "수술팀이 함께 수술하는 모습", "The surgical team at work"), "wide", 1600, 1067)
    body = f"""<section class="phead"><div class="wrap"><h1>{T(lang, '진료 분야', 'Clinical Expertise')}</h1><p class="lead">{E(c['expertise_intro'])}</p></div></section>
<div class="wrap">{f'<figure class="orfig top">{orp}</figure>' if orp else ''}<div class="expgrid">{secs}</div>{hosp}</div>"""
    desc = T(lang, "경추 척수병증, 상부 경추 수술, 환축추 불안정성, 경추 유합술과 불유합, 최소침습 척추 수술, 노인 척추 수술, 척추 생체역학.",
             "Cervical myelopathy, upper cervical spine surgery, atlantoaxial instability, cervical fusion and pseudarthrosis, minimally invasive and geriatric spine surgery, spinal biomechanics.")
    return _write(out, lang, path, render(lang, path, T(lang, "진료 분야", "Clinical Expertise"), desc, body, data,
                                          [crumbs(lang, (T(lang, "진료 분야", "Clinical Expertise"), path))]))


def contact(lang, data, out):
    c = copy(lang); path = "contact.html"; p = data.profile
    hosp = []
    if "hospital_profile" in p: hosp.append(f'<li><a href="{E(p["hospital_profile"]["en"])}" rel="noopener">{T(lang, "이재남 교수 진료 안내 (병원 공식 프로필)", "My clinic page (official hospital profile)")}</a></li>')
    hosp.append(f'<li><a href="{config.DEPT_URL[lang]}" rel="noopener">{T(lang, "강남세브란스병원 정형외과", "Gangnam Severance Orthopaedic Surgery")}</a></li>')
    email = p.get("email", {}).get("en")
    body = f"""<section class="phead"><div class="wrap"><h1>{T(lang, '연락처', 'Contact')}</h1><p class="lead">{E(c['contact_intro'])}</p></div></section>
<section class="wrap cgrid">
 <div class="panel"><h2>{T(lang, '진료 예약', 'Appointments')}</h2><ul class="plain">{''.join(hosp)}</ul>
  {f'<address>{E(p["address"][lang])}</address>' if 'address' in p else ''}</div>
 {f'<div class="panel"><h2>{T(lang, "학술 문의", "Academic enquiries")}</h2><p>{E(c["contact_academic"])}</p><p class="email"><a href="mailto:{E(email)}">{E(email)}</a></p></div>' if email else ''}
</section>"""
    desc = T(lang, "이재남 교수 진료 예약 안내(강남세브란스병원 공식 창구)와 학술 문의 연락처.", "Appointments with Jaenam Lee, MD via Gangnam Severance Hospital, and academic contact.")
    return _write(out, lang, path, render(lang, path, T(lang, "연락처", "Contact"), desc, body, data,
                                          [person_ld(lang, data), crumbs(lang, (T(lang, "연락처", "Contact"), path))]))


def generate(lang, data, out):
    return [f(lang, data, out) for f in (home, about, expertise, contact)]
