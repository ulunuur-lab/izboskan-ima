"""Admin panel (/admin/) where school staff edit the site.

Each translated field shows UZ / RU / EN tabs. Only the Uzbek text is
required; empty translations fall back to Uzbek on the site.
"""
from django.contrib import admin
from django.utils.html import format_html
from modeltranslation.admin import TabbedTranslationAdmin, TranslationTabularInline

from . import models

admin.site.site_header = "Izboskan IMA — boshqaruv paneli"
admin.site.site_title = "Izboskan IMA"
admin.site.index_title = "Saytni boshqarish"


def thumb(image, size=48):
    if not image:
        return "—"
    return format_html(
        '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:6px">',
        image.url, size, size,
    )


@admin.register(models.SiteSettings)
class SiteSettingsAdmin(TabbedTranslationAdmin):
    fieldsets = [
        ("Maktab", {"fields": ["school_name", "short_name", "tagline", "logo", "footer_text"]}),
        ("Bosh sahifa", {"fields": ["hero_title", "hero_text", "hero_image", "about_short"]}),
        ("Raqamlar", {"fields": [("stat_students", "stat_teachers", "stat_classes", "stat_awards")]}),
        ("Aloqa", {"fields": [
            ("phone", "phone2"), "email", "address", "work_hours", ("map_lat", "map_lng"),
        ], "description": "Xarita uchun: Google Maps’da maktabni bosing, chiqqan raqamlar (masalan 40.92, 72.24) — kenglik va uzunlik."}),
        ("Ijtimoiy tarmoqlar", {"fields": ["telegram", "instagram", "facebook", "youtube"]}),
        ("Qabul", {"fields": [
            "admissions_open", "admissions_year", "admissions_grade", "admissions_intro",
            "exam_info", "portal_url", "call_center",
        ]}),
    ]

    def has_add_permission(self, request):
        return not models.SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(models.Page)
class PageAdmin(TabbedTranslationAdmin):
    list_display = ["title", "section", "slug", "order", "is_published"]
    list_editable = ["order", "is_published"]
    list_filter = ["section", "is_published"]
    prepopulated_fields = {"slug": ("title_uz",)}
    search_fields = ["title"]


@admin.register(models.Person)
class PersonAdmin(TabbedTranslationAdmin):
    list_display = ["photo_thumb", "name", "kind", "role", "subject", "order", "is_published"]
    list_display_links = ["photo_thumb", "name"]
    list_editable = ["order", "is_published"]
    list_filter = ["kind", "is_published"]
    search_fields = ["name", "subject"]

    @admin.display(description="Rasm")
    def photo_thumb(self, obj):
        return thumb(obj.photo)


@admin.register(models.Program)
class ProgramAdmin(TabbedTranslationAdmin):
    list_display = ["icon", "title", "order", "is_published"]
    list_display_links = ["icon", "title"]
    list_editable = ["order", "is_published"]


@admin.register(models.NewsPost)
class NewsPostAdmin(TabbedTranslationAdmin):
    list_display = ["image_thumb", "title", "category", "date", "is_pinned", "is_published"]
    list_display_links = ["image_thumb", "title"]
    list_editable = ["is_pinned", "is_published"]
    list_filter = ["category", "is_published", "date"]
    search_fields = ["title", "body"]
    date_hierarchy = "date"
    fields = ["title", "category", "date", "image", "summary", "body", "is_published", "is_pinned", "slug"]
    readonly_fields = []

    @admin.display(description="Rasm")
    def image_thumb(self, obj):
        return thumb(obj.image)


@admin.register(models.Event)
class EventAdmin(TabbedTranslationAdmin):
    list_display = ["title", "starts_at", "location", "is_published"]
    list_editable = ["is_published"]
    date_hierarchy = "starts_at"


class PhotoInline(TranslationTabularInline):
    model = models.Photo
    extra = 3
    fields = ["preview", "image", "caption", "order"]
    readonly_fields = ["preview"]

    @admin.display(description="Ko‘rinish")
    def preview(self, obj):
        return thumb(obj.image, 64)


@admin.register(models.Album)
class AlbumAdmin(TabbedTranslationAdmin):
    list_display = ["cover_thumb", "title", "date", "photo_count", "order", "is_published"]
    list_display_links = ["cover_thumb", "title"]
    list_editable = ["order", "is_published"]
    inlines = [PhotoInline]

    @admin.display(description="Muqova")
    def cover_thumb(self, obj):
        return thumb(obj.cover_image)

    @admin.display(description="Rasmlar")
    def photo_count(self, obj):
        return obj.photos.count()


@admin.register(models.Document)
class DocumentAdmin(TabbedTranslationAdmin):
    list_display = ["title", "file", "order", "is_published"]
    list_editable = ["order", "is_published"]


@admin.register(models.AdmissionStep)
class AdmissionStepAdmin(TabbedTranslationAdmin):
    list_display = ["title", "order"]
    list_editable = ["order"]


@admin.register(models.ImportantDate)
class ImportantDateAdmin(TabbedTranslationAdmin):
    list_display = ["label", "date"]


@admin.register(models.Requirement)
class RequirementAdmin(TabbedTranslationAdmin):
    list_display = ["text", "order"]
    list_editable = ["order"]


@admin.register(models.FAQ)
class FAQAdmin(TabbedTranslationAdmin):
    list_display = ["question", "order", "is_published"]
    list_editable = ["order", "is_published"]


@admin.register(models.ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["name", "phone", "short_message", "created_at", "is_handled"]
    list_editable = ["is_handled"]
    list_filter = ["is_handled", "created_at"]
    readonly_fields = ["name", "phone", "message", "language", "created_at"]
    search_fields = ["name", "phone", "message"]

    @admin.display(description="Xabar")
    def short_message(self, obj):
        return obj.message[:80] + ("…" if len(obj.message) > 80 else "")

    def has_add_permission(self, request):
        return False
