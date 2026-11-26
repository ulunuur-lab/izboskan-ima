from django.core.management import call_command
from django.test import TestCase
from django.utils import translation

from . import models


class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_all_public_pages_load_in_every_language(self):
        post = models.NewsPost.objects.first()
        program = models.Program.objects.first()
        album = models.Album.objects.first()
        paths = ["", "qabul/", "yangiliklar/", f"yangiliklar/{post.slug}/", "tadbirlar/", "yonalishlar/",
                 f"yonalishlar/{program.pk}/", "rahbariyat/", "oqituvchilar/", "galereya/",
                 f"galereya/{album.pk}/", "hujjatlar/", "aloqa/", "p/tarix/"]
        for lang in ("uz", "ru", "en"):
            for p in paths:
                with self.subTest(lang=lang, path=p):
                    r = self.client.get(f"/{lang}/{p}")
                    self.assertEqual(r.status_code, 200)

    def test_root_redirects_to_a_language(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 302)
        self.assertRegex(r["Location"], r"^/(uz|ru|en)/$")

    def test_texts_follow_the_language(self):
        self.assertContains(self.client.get("/uz/"), "Izboskan IMA")
        self.assertContains(self.client.get("/ru/"), "Избаскан ИМА")
        self.assertContains(self.client.get("/ru/"), "Приём")
        self.assertContains(self.client.get("/en/qabul/"), "How to apply")

    def test_missing_translation_falls_back_to_uzbek(self):
        post = models.NewsPost.objects.create(title_uz="Faqat o‘zbekcha", summary_uz="x")
        self.assertContains(self.client.get("/en/yangiliklar/"), "Faqat o‘zbekcha")
        self.assertTrue(post.slug)

    def test_unpublished_items_are_hidden(self):
        post = models.NewsPost.objects.first()
        post.is_published = False
        post.save()
        self.assertEqual(self.client.get(f"/uz/yangiliklar/{post.slug}/").status_code, 404)

    def test_unknown_page_is_404(self):
        self.assertEqual(self.client.get("/uz/p/yoq-sahifa/").status_code, 404)

    def test_contact_form_saves_message(self):
        r = self.client.post("/uz/aloqa/", {"name": "Ali", "phone": "+998901234567", "message": "Salom"})
        self.assertEqual(r.status_code, 302)
        msg = models.ContactMessage.objects.get()
        self.assertEqual((msg.name, msg.language), ("Ali", "uz"))

    def test_contact_form_ignores_bots(self):
        self.client.post("/uz/aloqa/", {"name": "Bot", "phone": "1234567", "message": "spam", "website": "x"})
        self.assertFalse(models.ContactMessage.objects.exists())

    def test_contact_form_rejects_bad_input(self):
        r = self.client.post("/uz/aloqa/", {"name": "", "phone": "1", "message": ""})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(models.ContactMessage.objects.exists())

    def test_pinned_post_shows_announcement_bar(self):
        pinned = models.NewsPost.objects.get(is_pinned=True)
        with translation.override("uz"):
            self.assertContains(self.client.get("/uz/"), pinned.title_uz)

    def test_settings_is_single_record(self):
        models.SiteSettings.load().save()
        models.SiteSettings().save()
        self.assertEqual(models.SiteSettings.objects.count(), 1)

    def test_sitemap_and_robots(self):
        self.assertContains(self.client.get("/sitemap.xml"), "/ru/qabul/")
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /admin/")

    def test_admin_pages_open(self):
        from django.contrib.auth.models import User
        User.objects.create_superuser("boss", "b@example.com", "pw-123456")
        self.client.login(username="boss", password="pw-123456")
        for name in ["newspost", "page", "person", "program", "event", "album", "document",
                     "admissionstep", "importantdate", "requirement", "faq", "contactmessage"]:
            with self.subTest(model=name):
                self.assertEqual(self.client.get(f"/admin/school/{name}/").status_code, 200)
                if name != "contactmessage":
                    self.assertEqual(self.client.get(f"/admin/school/{name}/add/").status_code, 200)
        self.assertEqual(self.client.get("/admin/school/sitesettings/1/change/").status_code, 200)


class ImageTests(TestCase):
    def test_big_photo_is_shrunk(self):
        from io import BytesIO
        import tempfile

        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from PIL import Image

        buf = BytesIO()
        Image.new("RGB", (4000, 3000), "red").save(buf, "JPEG")
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            post = models.NewsPost(title_uz="Rasm", image=SimpleUploadedFile("big.jpg", buf.getvalue(), "image/jpeg"))
            post.save()
            with Image.open(post.image.path) as img:
                self.assertLessEqual(max(img.size), 1600)
