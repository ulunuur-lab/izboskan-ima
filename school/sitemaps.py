from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import NewsPost, Page


class StaticSitemap(Sitemap):
    i18n = True
    changefreq = "weekly"

    def items(self):
        return ["home", "admissions", "news", "events", "programs", "leadership",
                "teachers", "gallery", "documents", "contact"]

    def location(self, item):
        return reverse(f"school:{item}")


class NewsSitemap(Sitemap):
    i18n = True

    def items(self):
        return NewsPost.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.date


class PageSitemap(Sitemap):
    i18n = True

    def items(self):
        return Page.objects.filter(is_published=True)


sitemaps = {"static": StaticSitemap, "news": NewsSitemap, "pages": PageSitemap}
