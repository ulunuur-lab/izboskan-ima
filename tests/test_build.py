"""Build the site into a temp folder and check it. Run: python -m unittest"""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import build  # noqa: E402
import ui  # noqa: E402


class BuildTests(unittest.TestCase):
    base = "/izboskan-ima/"  # like GitHub Pages, the harder case

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.site = build.Site(cls.out, cls.base).build()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def read(self, rel):
        return (self.out / rel).read_text(encoding="utf-8")

    def html_files(self):
        return sorted(self.out.rglob("*.html"))

    def test_every_page_exists_in_every_language(self):
        c = self.site.c
        rels = ["", "qabul/", "yangiliklar/", "tadbirlar/", "yonalishlar/", "rahbariyat/",
                "oqituvchilar/", "galereya/", "hujjatlar/", "aloqa/", "natijalar/"]
        rels += [f"yangiliklar/{n['slug']}/" for n in c["news"]]
        rels += [f"yonalishlar/{p['slug']}/" for p in c["programs"]]
        rels += [f"galereya/{a['slug']}/" for a in c["albums"]]
        rels += [f"p/{p['slug']}/" for p in c["pages"]]
        for lang in ui.LANGS:
            for rel in rels:
                with self.subTest(lang=lang, page=rel):
                    self.assertTrue((self.out / lang / rel / "index.html").exists())
        for extra in ["index.html", "404.html", "sitemap.xml", "robots.txt", ".nojekyll", "static/css/site.css"]:
            self.assertTrue((self.out / extra).exists(), extra)

    def test_no_broken_internal_links(self):
        broken = []
        for f in self.html_files():
            for link in re.findall(r'(?:href|src)="([^"#?]+)', f.read_text(encoding="utf-8")):
                if not link.startswith(self.base):
                    continue  # external (https://, tel:, mailto:)
                target = self.out / link[len(self.base):]
                if link.endswith("/"):
                    target = target / "index.html"
                if not target.exists():
                    broken.append(f"{f.relative_to(self.out)} -> {link}")
        self.assertEqual(broken, [])

    def test_no_template_leftovers(self):
        for f in self.html_files():
            text = f.read_text(encoding="utf-8")
            with self.subTest(page=str(f.relative_to(self.out))):
                self.assertNotIn("{{", text)
                self.assertNotIn("{%", text)
                self.assertNotRegex(text, r">\s*None\s*<")

    def test_texts_follow_the_language(self):
        self.assertIn("Izboskan tuman", self.read("uz/index.html"))
        self.assertIn("Избасканский район", self.read("ru/index.html"))
        self.assertIn("Приём", self.read("ru/index.html"))
        self.assertIn("How to apply", self.read("en/qabul/index.html"))
        self.assertIn('lang="ru"', self.read("ru/aloqa/index.html"))

    def test_language_switch_keeps_the_page(self):
        page = self.read("uz/qabul/index.html")
        self.assertIn(f'href="{self.base}ru/qabul/"', page)
        self.assertIn(f'href="{self.base}en/qabul/"', page)

    def test_missing_translation_falls_back_to_uzbek(self):
        self.assertEqual(build.tx("en", {"uz": "Salom"}), "Salom")
        self.assertEqual(build.tx("ru", {"uz": "Salom", "ru": ""}), "Salom")
        self.assertEqual(build.tx("ru", "same everywhere"), "same everywhere")

    def test_pinned_news_shows_announcement_bar(self):
        pinned = next(n for n in self.site.c["news"] if n.get("pinned"))
        self.assertIn(pinned["title"]["uz"], self.read("uz/yangiliklar/index.html"))
        self.assertIn('class="announce"', self.read("uz/aloqa/index.html"))

    def test_news_newest_first(self):
        dates = [n["date"] for n in self.site.c["news"]]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_text_is_escaped(self):
        self.assertEqual(str(build.make_env().filters["linebreaks"]("a<b>\n\nc")), "<p>a&lt;b&gt;</p><p>c</p>")

    def test_content_checks_catch_mistakes(self):
        c = build.load_content()
        c["news"].append(dict(c["news"][0]))
        c["pages"].append({"slug": "Bad Slug", "section": "x", "title": {"uz": "x"}})
        problems = "\n".join(build.check_content(c))
        self.assertIn("duplicate slug", problems)
        self.assertIn("bad slug", problems)
        self.assertIn("section must be", problems)

    def test_root_build_without_subfolder(self):
        with tempfile.TemporaryDirectory() as tmp:
            build.Site(tmp, "/").build()
            self.assertIn('href="/uz/qabul/"', (Path(tmp) / "uz" / "index.html").read_text(encoding="utf-8"))


    def test_relative_preview_has_no_broken_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build.Site(out, relative=True).build()
            broken = []
            for f in out.rglob("*.html"):
                text = f.read_text(encoding="utf-8")
                self.assertNotIn(build.REL_MARK, text)
                for link in re.findall(r'(?:href|src)="([^"#?:]+)"', text):
                    if not (f.parent / link).resolve().exists():
                        broken.append(f"{f.relative_to(out)} -> {link}")
            self.assertEqual(broken, [])
            self.assertIn('href="uz/qabul/index.html"', (out / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
