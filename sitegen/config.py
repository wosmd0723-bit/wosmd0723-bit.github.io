"""Site-wide settings. Change SITE_URL here only (e.g. when a custom domain is added)."""
SITE_URL = "https://wosmd0723-bit.github.io"
TIMEZONE = "Asia/Seoul"
STATUSES = ("초안", "검토완료")
PUBLISHED = "검토완료"
NOTICE_CATEGORIES = {
    "진료 일정": "Clinic schedule",
    "학회·강연": "Meetings & lectures",
    "언론 보도": "In the media",
    "논문 발표": "New publication",
}
SCHEDULE = "진료 일정"
DEPT_URL = {"ko": "https://gs.severance.healthcare/gs/department/department/orthopedic-surgery.do",
            "en": "https://gs.severance.healthcare/gs-en/department/department/orthopedic-surgery.do"}
PUBMED_SEARCH = "https://pubmed.ncbi.nlm.nih.gov/?term=Lee+Jaenam%5BAuthor%5D+OR+Lee+Jae-Nam%5BAuthor%5D&sort=date"
MY_FORE_NAMES = ("Jaenam", "Jae-Nam")

# Search engine ownership verification codes (meta tag "content" values). Empty = not rendered.
SITE_VERIFICATION = {
    "google-site-verification": "",   # Google Search Console
    "naver-site-verification": "2f6ed0c5eb490c1bc4607b59792008683b2a93bc",    # Naver Search Advisor
}
