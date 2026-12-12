"""Load content, validate it, and apply the publication rules from the spec.

Rules enforced here (spec "검증·공개 규칙"):
- profile/activity items without a value or a source are dropped (never shown);
- articles/notices: status must be 초안 or 검토완료; only 검토완료 is published;
- articles/notices must have both Korean and English text to be published;
- 진료 일정 notices need an end_date and disappear the day after it (Asia/Seoul);
- the repository's content/ may not contain drafts (drafts live outside the repo).
"""
import json, datetime
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo
from . import config


class ContentError(Exception):
    pass


@dataclass
class SiteData:
    profile: dict
    publications: list
    activities: dict
    articles: list = field(default_factory=list)
    notices: list = field(default_factory=list)
    preview: bool = False
    photos: set = field(default_factory=set)

    def has(self, section):
        return bool(getattr(self, section))


def today_seoul():
    return datetime.datetime.now(ZoneInfo(config.TIMEZONE)).date()


def _ok_item(item):
    return isinstance(item, dict) and item.get("source") and (item.get("ko") or item.get("en"))


def _clean_profile(p):
    out = {}
    for k, v in p.items():
        if isinstance(v, list):
            vs = [i for i in v if _ok_item(i)]
            if vs:
                out[k] = vs
        elif isinstance(v, dict) and v.get("source"):
            if v.get("ko") or v.get("en"):
                out[k] = v
    return out


def _bilingual(obj, *keys):
    return all(obj.get(k, {}).get("ko") and obj.get(k, {}).get("en") for k in keys)


def _check_status(obj, where):
    if obj.get("status") not in config.STATUSES:
        raise ContentError(f"{where}: status must be one of {config.STATUSES}, got {obj.get('status')!r}")


def _read_dir(d):
    return [json.loads(p.read_text(encoding="utf-8")) | {"_file": str(p)} for p in sorted(Path(d).glob("*.json"))] if d and Path(d).is_dir() else []


def _validate_notice(n):
    _check_status(n, n["_file"])
    if n.get("category") not in config.NOTICE_CATEGORIES:
        raise ContentError(f"{n['_file']}: category must be one of {list(config.NOTICE_CATEGORIES)}")
    datetime.date.fromisoformat(n["date"])
    if n["category"] == config.SCHEDULE:
        if not n.get("end_date"):
            raise ContentError(f"{n['_file']}: 진료 일정 notices need end_date")
        datetime.date.fromisoformat(n["end_date"])


def load(content_dir, drafts_dir=None, today=None):
    content = Path(content_dir)
    today = today or today_seoul()
    preview = drafts_dir is not None
    profile = _clean_profile(json.loads((content / "profile.json").read_text(encoding="utf-8")))
    pubs = json.loads((content / "publications.json").read_text(encoding="utf-8"))
    pubs.sort(key=lambda p: (p["publication_date"]["year"], _month(p)), reverse=True)
    acts_raw = json.loads((content / "activities.json").read_text(encoding="utf-8"))
    acts = {k: sorted([i for i in v if _ok_item(i)], key=lambda i: i.get("date", ""), reverse=True)
            for k, v in acts_raw.items()}

    articles, notices = [], []
    for a in _read_dir(content / "articles"):
        _check_status(a, a["_file"])
        if a["status"] != config.PUBLISHED:
            raise ContentError(f"{a['_file']}: drafts must not be stored in the repository")
        articles.append(a)
    for n in _read_dir(content / "notices"):
        _validate_notice(n)
        if n["status"] != config.PUBLISHED:
            raise ContentError(f"{n['_file']}: drafts must not be stored in the repository")
        notices.append(n)
    if preview:
        for a in _read_dir(Path(drafts_dir) / "articles"):
            _check_status(a, a["_file"]); articles = [x for x in articles if x["slug"] != a["slug"]] + [a]
        for n in _read_dir(Path(drafts_dir) / "notices"):
            _validate_notice(n); notices = [x for x in notices if x["id"] != n["id"]] + [n]

    articles = [a for a in articles if _bilingual(a, "title", "body", "desc")
                and (preview or a["status"] == config.PUBLISHED)]
    notices = [n for n in notices if _bilingual(n, "title", "body")
               and (preview or n["status"] == config.PUBLISHED)
               and not (n["category"] == config.SCHEDULE and datetime.date.fromisoformat(n["end_date"]) < today)]
    articles.sort(key=lambda a: (a.get("order", 100), a["slug"]))
    notices.sort(key=lambda n: n["date"], reverse=True)
    photos = {p.name for p in (content / "photos").glob("*")} if (content / "photos").is_dir() else set()
    return SiteData(profile, pubs, acts, articles, notices, preview, photos)


_M = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def _month(p):
    return _M.get(p["publication_date"].get("month", ""), 0)


def pub_date(p):
    d = p["publication_date"]; m = _M.get(d.get("month", ""))
    iso = d["year"] + (f"-{m:02d}" if m else "") + (f"-{int(d['day']):02d}" if m and d.get("day") else "")
    return iso, d["year"] + (f". {m}." if m else "")


def my_position(p):
    for i, a in enumerate(p["authors"], 1):
        if a.get("fore_name") in config.MY_FORE_NAMES:
            return i, len(p["authors"])
    return None, len(p["authors"])


def cite(p):
    c = p.get("citation") or {}
    s = c.get("volume", "")
    if c.get("issue"): s += f"({c['issue']})"
    if c.get("pages"): s += f":{c['pages']}"
    return s
