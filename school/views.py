from django import forms
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import get_language

from . import models
from .i18n import t


def home(request):
    now = timezone.now()
    return render(request, "school/home.html", {
        "programs": models.Program.objects.filter(is_published=True)[:6],
        "news": models.NewsPost.objects.filter(is_published=True)[:3],
        "events": models.Event.objects.filter(is_published=True, starts_at__gte=now)[:3],
        "albums": models.Album.objects.filter(is_published=True)[:4],
        "leaders": models.Person.objects.filter(is_published=True, kind="leader")[:4],
    })


def admissions(request):
    return render(request, "school/admissions.html", {
        "steps": models.AdmissionStep.objects.all(),
        "dates": models.ImportantDate.objects.all(),
        "requirements": models.Requirement.objects.all(),
        "faqs": models.FAQ.objects.filter(is_published=True),
    })


def news_list(request):
    qs = models.NewsPost.objects.filter(is_published=True)
    category = request.GET.get("c")
    valid = dict(models.NewsPost.CATEGORIES)
    if category in valid:
        qs = qs.filter(category=category)
    else:
        category = None
    page = Paginator(qs, 9).get_page(request.GET.get("page"))
    return render(request, "school/news_list.html", {
        "page_obj": page,
        "category": category,
        "categories": list(valid.keys()),
    })


def news_detail(request, slug):
    post = get_object_or_404(models.NewsPost, slug=slug, is_published=True)
    more = models.NewsPost.objects.filter(is_published=True).exclude(pk=post.pk)[:3]
    return render(request, "school/news_detail.html", {"post": post, "more": more})


def events(request):
    now = timezone.now()
    qs = models.Event.objects.filter(is_published=True)
    return render(request, "school/events.html", {
        "upcoming": qs.filter(starts_at__gte=now),
        "past": qs.filter(starts_at__lt=now).order_by("-starts_at")[:12],
    })


def programs(request):
    return render(request, "school/programs.html", {
        "programs": models.Program.objects.filter(is_published=True),
    })


def program_detail(request, pk):
    program = get_object_or_404(models.Program, pk=pk, is_published=True)
    return render(request, "school/program_detail.html", {"program": program})


def people(request, kind):
    title = t("leadership") if kind == "leader" else t("teachers")
    return render(request, "school/people.html", {
        "people": models.Person.objects.filter(is_published=True, kind=kind),
        "title": title,
        "kind": kind,
    })


def gallery(request):
    return render(request, "school/gallery.html", {
        "albums": models.Album.objects.filter(is_published=True).prefetch_related("photos"),
    })


def album(request, pk):
    obj = get_object_or_404(models.Album, pk=pk, is_published=True)
    return render(request, "school/album.html", {"album": obj, "photos": obj.photos.all()})


def documents(request):
    return render(request, "school/documents.html", {
        "documents": models.Document.objects.filter(is_published=True),
    })


def page(request, slug):
    obj = get_object_or_404(models.Page, slug=slug, is_published=True)
    siblings = models.Page.objects.filter(is_published=True, section=obj.section).exclude(section="none")
    return render(request, "school/page.html", {"page": obj, "siblings": siblings})


class ContactForm(forms.Form):
    name = forms.CharField(max_length=120)
    phone = forms.CharField(max_length=40, min_length=7)
    message = forms.CharField(max_length=3000, widget=forms.Textarea)
    website = forms.CharField(required=False)  # hidden trap field for spam bots


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            if not form.cleaned_data["website"]:  # real people leave it empty
                models.ContactMessage.objects.create(
                    name=form.cleaned_data["name"],
                    phone=form.cleaned_data["phone"],
                    message=form.cleaned_data["message"],
                    language=(get_language() or "")[:2],
                )
            messages.success(request, t("sent_ok"))
            return redirect(request.path + "#form")
        messages.error(request, t("form_error"))
    return render(request, "school/contact.html", {"form": form})


def robots(request):
    lines = ["User-agent: *", "Disallow: /admin/", f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


def not_found(request, exception=None):
    return render(request, "school/404.html", status=404)
