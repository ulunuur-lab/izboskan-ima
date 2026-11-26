from django import template
from django.utils.translation import get_language

from ..i18n import t as translate

register = template.Library()

MONTHS = {
    "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
    "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
}


@register.simple_tag
def t(key):
    return translate(key)


@register.filter
def nicedate(value):
    """15 may 2026 / 15 мая 2026 / 15 May 2026"""
    if not value:
        return ""
    lang = (get_language() or "uz")[:2]
    month = MONTHS.get(lang, MONTHS["uz"])[value.month - 1]
    return f"{value.day} {month} {value.year}"


@register.filter
def tel(value):
    """Phone number usable in a tel: link."""
    return "".join(ch for ch in (value or "") if ch.isdigit() or ch == "+")
