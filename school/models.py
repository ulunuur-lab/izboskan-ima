"""Everything the school staff edit in the admin panel.

Text fields listed in translation.py get one copy per language
(for example title_uz, title_ru, title_en). If a translation is empty,
the site shows the Uzbek text instead.
"""
from io import BytesIO

from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

MAX_IMAGE_SIDE = 1600


def shrink_image(field, max_side=MAX_IMAGE_SIDE):
    """Make big phone photos small enough to load fast. Runs on save."""
    if not field or getattr(field, "_committed", True):
        return
    try:
        from PIL import Image, ImageOps

        field.open()
        img = Image.open(field)
        img = ImageOps.exif_transpose(img)
        if max(img.size) <= max_side and img.format in ("JPEG", "WEBP", "PNG"):
            field.seek(0)
            return
        img.thumbnail((max_side, max_side))
        has_alpha = img.mode in ("RGBA", "LA", "P")
        buf = BytesIO()
        if has_alpha:
            img.save(buf, "PNG", optimize=True)
            ext = "png"
        else:
            img.convert("RGB").save(buf, "JPEG", quality=84, optimize=True)
            ext = "jpg"
        name = field.name.rsplit("/", 1)[-1].rsplit(".", 1)[0] + "." + ext
        field.save(name, ContentFile(buf.getvalue()), save=False)
    except Exception:  # a broken image should not block saving the record
        pass


class ImageMixin(models.Model):
    image_fields = ("image",)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        for name in self.image_fields:
            shrink_image(getattr(self, name))
        super().save(*args, **kwargs)


class Ordered(models.Model):
    order = models.PositiveIntegerField("Tartib", default=0, help_text="Kichik raqam oldinda chiqadi")

    class Meta:
        abstract = True
        ordering = ["order", "id"]


# ---------------------------------------------------------------- settings
class SiteSettings(ImageMixin):
    image_fields = ("logo", "hero_image")

    school_name = models.CharField("Maktab nomi", max_length=200)
    short_name = models.CharField("Qisqa nomi", max_length=60)
    tagline = models.CharField("Shior", max_length=200, blank=True)
    logo = models.ImageField("Logotip", upload_to="site/", blank=True)

    hero_title = models.CharField("Bosh sahifa sarlavhasi", max_length=200, blank=True)
    hero_text = models.TextField("Bosh sahifa matni", blank=True)
    hero_image = models.ImageField("Bosh sahifa rasmi", upload_to="site/", blank=True)
    about_short = models.TextField("Maktab haqida (qisqa)", blank=True)

    stat_students = models.PositiveIntegerField("O‘quvchilar soni", default=0)
    stat_teachers = models.PositiveIntegerField("O‘qituvchilar soni", default=0)
    stat_classes = models.PositiveIntegerField("Sinflar soni", default=0)
    stat_awards = models.PositiveIntegerField("Olimpiada g‘oliblari", default=0)

    phone = models.CharField("Telefon", max_length=40, blank=True)
    phone2 = models.CharField("Qo‘shimcha telefon", max_length=40, blank=True)
    email = models.EmailField("Email", blank=True)
    address = models.CharField("Manzil", max_length=255, blank=True)
    work_hours = models.CharField("Ish vaqti", max_length=120, blank=True)
    map_lat = models.DecimalField("Xarita: kenglik (lat)", max_digits=9, decimal_places=6, null=True, blank=True)
    map_lng = models.DecimalField("Xarita: uzunlik (lng)", max_digits=9, decimal_places=6, null=True, blank=True)

    telegram = models.URLField("Telegram kanal", blank=True)
    instagram = models.URLField("Instagram", blank=True)
    facebook = models.URLField("Facebook", blank=True)
    youtube = models.URLField("YouTube", blank=True)

    admissions_open = models.BooleanField("Qabul ochiqmi?", default=False)
    admissions_year = models.CharField("Qabul o‘quv yili", max_length=20, default="2027/2028")
    admissions_intro = models.TextField("Qabul: kirish matni", blank=True)
    admissions_grade = models.CharField("Qabul qilinadigan sinf", max_length=80, blank=True)
    exam_info = models.TextField("Imtihon haqida", blank=True)
    portal_url = models.URLField("Ariza portali", default="https://ariza.piima.uz")
    call_center = models.CharField("Agentlik call-markazi", max_length=20, default="1206")

    footer_text = models.CharField("Pastki qism matni", max_length=255, blank=True)

    class Meta:
        verbose_name = "Sayt sozlamalari"
        verbose_name_plural = "Sayt sozlamalari"

    def __str__(self):
        return "Sayt sozlamalari"

    def save(self, *args, **kwargs):
        self.pk = 1  # only one settings record
        super().save(*args, **kwargs)

    @property
    def map_bbox(self):
        """Small box around the school for the OpenStreetMap embed."""
        if self.map_lat is None or self.map_lng is None:
            return ""
        lat, lng, d = float(self.map_lat), float(self.map_lng), 0.006
        return f"{lng - d:.5f}%2C{lat - d / 2:.5f}%2C{lng + d:.5f}%2C{lat + d / 2:.5f}"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


# ---------------------------------------------------------------- pages
class Page(ImageMixin, Ordered):
    SECTIONS = [
        ("about", "Biz haqimizda"),
        ("education", "Ta’lim"),
        ("life", "Maktab hayoti"),
        ("none", "Menyuda ko‘rsatilmasin"),
    ]
    section = models.CharField("Menyu bo‘limi", max_length=20, choices=SECTIONS, default="about")
    slug = models.SlugField("Manzil (URL)", unique=True, help_text="Masalan: tarix, yotoqxona")
    title = models.CharField("Sarlavha", max_length=200)
    summary = models.CharField("Qisqa tavsif", max_length=300, blank=True)
    body = models.TextField("Matn", blank=True, help_text="Bo‘sh qator yangi xatboshi bo‘ladi")
    image = models.ImageField("Rasm", upload_to="pages/", blank=True)
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)

    class Meta(Ordered.Meta):
        verbose_name = "Sahifa"
        verbose_name_plural = "Sahifalar"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("school:page", args=[self.slug])


class Person(ImageMixin, Ordered):
    KINDS = [("leader", "Rahbariyat"), ("teacher", "O‘qituvchi")]
    image_fields = ("photo",)
    kind = models.CharField("Turi", max_length=10, choices=KINDS, default="teacher")
    name = models.CharField("F.I.Sh.", max_length=150)
    role = models.CharField("Lavozimi", max_length=150, blank=True)
    subject = models.CharField("Fan", max_length=100, blank=True)
    photo = models.ImageField("Rasm", upload_to="people/", blank=True)
    bio = models.TextField("Qisqa ma’lumot", blank=True)
    reception = models.CharField("Qabul kunlari", max_length=150, blank=True, help_text="Rahbariyat uchun")
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)

    class Meta(Ordered.Meta):
        verbose_name = "Xodim"
        verbose_name_plural = "Rahbariyat va o‘qituvchilar"

    def __str__(self):
        return self.name

    @property
    def initials(self):
        parts = [p for p in self.name.split() if p]
        return "".join(p[0] for p in parts[:2]).upper()


class Program(ImageMixin, Ordered):
    title = models.CharField("Nomi", max_length=150)
    icon = models.CharField("Belgi (emoji)", max_length=8, default="📘")
    summary = models.CharField("Qisqa tavsif", max_length=300, blank=True)
    body = models.TextField("Batafsil", blank=True)
    image = models.ImageField("Rasm", upload_to="programs/", blank=True)
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)

    class Meta(Ordered.Meta):
        verbose_name = "Yo‘nalish"
        verbose_name_plural = "Ta’lim yo‘nalishlari"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("school:program", args=[self.pk])


class NewsPost(ImageMixin):
    CATEGORIES = [
        ("news", "Yangilik"),
        ("achievement", "Yutuq"),
        ("announcement", "E’lon"),
    ]
    title = models.CharField("Sarlavha", max_length=250)
    slug = models.SlugField("Manzil (URL)", max_length=120, unique=True, blank=True)
    category = models.CharField("Turi", max_length=20, choices=CATEGORIES, default="news")
    date = models.DateField("Sana", default=timezone.localdate)
    summary = models.CharField("Qisqa matn", max_length=400, blank=True)
    body = models.TextField("Matn", blank=True)
    image = models.ImageField("Rasm", upload_to="news/", blank=True)
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)
    is_pinned = models.BooleanField(
        "Bosh sahifa tepasida e’lon qilinsin", default=False,
        help_text="Belgilansa, sayt tepasidagi lentada ko‘rinadi",
    )

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name = "Yangilik"
        verbose_name_plural = "Yangiliklar va e’lonlar"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title_en or self.title or "", allow_unicode=False)[:90] or "post"
            slug, n = base, 2
            while NewsPost.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("school:news_detail", args=[self.slug])


class Event(ImageMixin):
    title = models.CharField("Nomi", max_length=200)
    starts_at = models.DateTimeField("Boshlanish vaqti")
    location = models.CharField("Joyi", max_length=200, blank=True)
    description = models.TextField("Tavsif", blank=True)
    image = models.ImageField("Rasm", upload_to="events/", blank=True)
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)

    class Meta:
        ordering = ["starts_at"]
        verbose_name = "Tadbir"
        verbose_name_plural = "Tadbirlar"

    def __str__(self):
        return self.title

    @property
    def is_upcoming(self):
        return self.starts_at >= timezone.now()


class Album(ImageMixin, Ordered):
    image_fields = ("cover",)
    title = models.CharField("Albom nomi", max_length=200)
    date = models.DateField("Sana", default=timezone.localdate)
    cover = models.ImageField("Muqova rasmi", upload_to="gallery/", blank=True)
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)

    class Meta:
        ordering = ["order", "-date", "-id"]
        verbose_name = "Albom"
        verbose_name_plural = "Fotogalereya"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("school:album", args=[self.pk])

    @property
    def cover_image(self):
        if self.cover:
            return self.cover
        first = self.photos.first()
        return first.image if first else None


class Photo(ImageMixin, Ordered):
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name="photos", verbose_name="Albom")
    image = models.ImageField("Rasm", upload_to="gallery/")
    caption = models.CharField("Izoh", max_length=200, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Rasm"
        verbose_name_plural = "Rasmlar"

    def __str__(self):
        return self.caption or f"Rasm {self.pk}"


class Document(Ordered):
    title = models.CharField("Nomi", max_length=250)
    file = models.FileField("Fayl", upload_to="documents/")
    note = models.CharField("Izoh", max_length=250, blank=True)
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)

    class Meta(Ordered.Meta):
        verbose_name = "Hujjat"
        verbose_name_plural = "Hujjatlar"

    def __str__(self):
        return self.title

    @property
    def extension(self):
        return self.file.name.rsplit(".", 1)[-1].upper() if "." in self.file.name else ""


# ---------------------------------------------------------------- admissions
class AdmissionStep(Ordered):
    title = models.CharField("Bosqich nomi", max_length=150)
    text = models.TextField("Tavsif", blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Qabul bosqichi"
        verbose_name_plural = "Qabul: bosqichlar"

    def __str__(self):
        return self.title


class ImportantDate(Ordered):
    label = models.CharField("Nima", max_length=150)
    date = models.DateField("Sana")

    class Meta:
        ordering = ["date", "order"]
        verbose_name = "Muhim sana"
        verbose_name_plural = "Qabul: muhim sanalar"

    def __str__(self):
        return f"{self.label} — {self.date:%d.%m.%Y}"


class Requirement(Ordered):
    text = models.CharField("Hujjat yoki talab", max_length=250)

    class Meta(Ordered.Meta):
        verbose_name = "Kerakli hujjat"
        verbose_name_plural = "Qabul: kerakli hujjatlar"

    def __str__(self):
        return self.text


class FAQ(Ordered):
    question = models.CharField("Savol", max_length=250)
    answer = models.TextField("Javob")
    is_published = models.BooleanField("Saytda ko‘rinsin", default=True)

    class Meta(Ordered.Meta):
        verbose_name = "Savol-javob"
        verbose_name_plural = "Ko‘p beriladigan savollar"

    def __str__(self):
        return self.question


# ---------------------------------------------------------------- inbox
class ContactMessage(models.Model):
    name = models.CharField("Ism", max_length=120)
    phone = models.CharField("Telefon", max_length=40)
    message = models.TextField("Xabar")
    language = models.CharField("Til", max_length=5, blank=True)
    created_at = models.DateTimeField("Yuborilgan", auto_now_add=True)
    is_handled = models.BooleanField("Javob berildi", default=False)

    class Meta:
        ordering = ["is_handled", "-created_at"]
        verbose_name = "Murojaat"
        verbose_name_plural = "Murojaatlar (sayt orqali)"

    def __str__(self):
        return f"{self.name} — {self.created_at:%d.%m.%Y %H:%M}"
