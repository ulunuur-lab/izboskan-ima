from django.conf import settings
from django.urls import translate_url
from django.utils.translation import get_language

from .models import NewsPost, Page, SiteSettings


def site(request):
    path = request.path
    if path.startswith("/admin"):
        return {}
    pages = list(Page.objects.filter(is_published=True).exclude(section="none"))
    lang = (get_language() or "uz")[:2]
    return {
        "site": SiteSettings.load(),
        "menu_pages": {
            "about": [p for p in pages if p.section == "about"],
            "education": [p for p in pages if p.section == "education"],
            "life": [p for p in pages if p.section == "life"],
        },
        "pinned": NewsPost.objects.filter(is_published=True, is_pinned=True).first(),
        "current_lang": lang,
        "lang_links": [
            {"code": code, "name": name, "url": translate_url(path, code), "active": code == lang}
            for code, name in settings.LANGUAGES
        ],
    }
