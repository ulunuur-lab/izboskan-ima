"""Which text fields get an Uzbek / Russian / English copy."""
from modeltranslation.translator import TranslationOptions, register

from . import models


@register(models.SiteSettings)
class SiteSettingsTR(TranslationOptions):
    fields = (
        "school_name", "short_name", "tagline", "hero_title", "hero_text", "about_short",
        "address", "work_hours", "admissions_intro", "admissions_grade", "exam_info", "footer_text",
    )


@register(models.Page)
class PageTR(TranslationOptions):
    fields = ("title", "summary", "body")


@register(models.Person)
class PersonTR(TranslationOptions):
    fields = ("name", "role", "subject", "bio", "reception")


@register(models.Program)
class ProgramTR(TranslationOptions):
    fields = ("title", "summary", "body")


@register(models.NewsPost)
class NewsPostTR(TranslationOptions):
    fields = ("title", "summary", "body")


@register(models.Event)
class EventTR(TranslationOptions):
    fields = ("title", "location", "description")


@register(models.Album)
class AlbumTR(TranslationOptions):
    fields = ("title",)


@register(models.Photo)
class PhotoTR(TranslationOptions):
    fields = ("caption",)


@register(models.Document)
class DocumentTR(TranslationOptions):
    fields = ("title", "note")


@register(models.AdmissionStep)
class AdmissionStepTR(TranslationOptions):
    fields = ("title", "text")


@register(models.ImportantDate)
class ImportantDateTR(TranslationOptions):
    fields = ("label",)


@register(models.Requirement)
class RequirementTR(TranslationOptions):
    fields = ("text",)


@register(models.FAQ)
class FAQTR(TranslationOptions):
    fields = ("question", "answer")
