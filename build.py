"""Build the school website into plain HTML files.

    python build.py                 # writes the site to dist/
    python build.py --base /izboskan-ima/   # when served from a sub-folder (GitHub Pages)
    python build.py --serve         # build, then preview at http://127.0.0.1:8000

Content: content/*.yaml. Look: templates/ and static/. Photos and files: assets/.
"""
import argparse
import datetime as dt
import html
import re
import shutil
import sys
from functools import partial
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

import ui

ROOT = Path(__file__).resolve().parent
LANGS = ui.LANGS
DEFAULT_LANG = "uz"
TZ = dt.timezone(dt.timedelta(hours=5))  # Tashkent

MONTHS = {
    "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
    "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
}

# page name -> path inside a language folder
ROUTES = {
    "home": "",
    "admissions": "qabul/",
    "news": "yangiliklar/",
    "news_detail": "yangiliklar/{}/",
    "events": "tadbirlar/",
    "programs": "yonalishlar/",
    "program": "yonalishlar/{}/",
    "leadership": "rahbariyat/",
    "teachers": "oqituvchilar/",
    "gallery": "galereya/",
    "album": "galereya/{}/",
    "documents": "hujjatlar/",
    "contact": "aloqa/",
    "results": "natijalar/",
    "page": "p/{}/",
}


# ------------------------------------------------------------------ content
def load(name):
    path = ROOT / "content" / f"{name}.yaml"
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f) or []
    except yaml.YAMLError as e:
        raise SystemExit(f"Error in content/{name}.yaml: {e}\nTip: put text with : ? # or , inside \"quotes\".")


def parse_dt(value):
    if isinstance(value, dt.datetime):
        return value if value.tzinfo else value.replace(tzinfo=TZ)
    if isinstance(value, dt.date):
        return dt.datetime.combine(value, dt.time(), TZ)
    return dt.datetime.strptime(str(value), "%Y-%m-%d %H:%M").replace(tzinfo=TZ)


def load_content():
    news = sorted(load("news"), key=lambda n: n["date"], reverse=True)
    events = sorted(load("events"), key=lambda e: parse_dt(e["starts"]))
    for e in events:
        e["starts"] = parse_dt(e["starts"])
    people = load("people")
    for p in people:
        name = p["name"]["uz"] if isinstance(p["name"], dict) else p["name"]
        p["initials"] = "".join(w[0] for w in name.split()[:2]).upper()
    return {
        "site": load("site"),
        "adm": load("admissions"),
        "pages": load("pages"),
        "people": people,
        "programs": load("programs"),
        "news": news,
        "events": events,
        "albums": sorted(load("gallery"), key=lambda a: a["date"], reverse=True),
        "documents": load("documents"),
        "results": load("results"),
        "menu": load("menu"),
    }


def check_content(c):
    """Catch typos early: duplicate or missing slugs, missing Uzbek text."""
    problems = []
    for kind in ("pages", "programs", "news", "albums"):
        slugs = [x.get("slug") for x in c[kind]]
        for s in slugs:
            if not s or not re.fullmatch(r"[a-z0-9-]+", str(s)):
                problems.append(f"{kind}: bad slug {s!r} (use a-z, 0-9 and -)")
        dupes = {s for s in slugs if slugs.count(s) > 1}
        if dupes:
            problems.append(f"{kind}: duplicate slug {sorted(dupes)}")
    for kind in ("pages", "programs", "news", "albums", "events"):
        for x in c[kind]:
            title = x.get("title")
            if not (title.get("uz") if isinstance(title, dict) else title):
                problems.append(f"{kind}: an item has no Uzbek title")
    for p in c["pages"]:
        if p.get("section") not in ("about", "education", "life", "none"):
            problems.append(f"pages/{p['slug']}: section must be about, education, life or none")
    for d in c["documents"]:
        if not (ROOT / d["file"]).exists():
            problems.append(f"documents: file not found {d['file']}")
    return problems


# ------------------------------------------------------------------ helpers
def make_env():
    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )

    def linebreaks(text):
        """Blank line = new paragraph, single line break = <br>."""
        if not text:
            return Markup("")
        parts = re.split(r"\n\s*\n", str(text).strip())
        return Markup("".join(
            "<p>" + html.escape(p.strip()).replace("\n", "<br>") + "</p>" for p in parts
        ))

    env.filters["linebreaks"] = linebreaks
    env.filters["tel"] = lambda v: "".join(ch for ch in (v or "") if ch.isdigit() or ch == "+")
    env.filters["dmy"] = lambda d: f"{d:%d.%m.%Y}"
    env.filters["truncatechars"] = lambda s, n: s if len(s or "") <= n else s[: n - 1].rstrip() + "…"
    return env


def tx(lang, value):
    """Pick the text for a language; fall back to Uzbek, then any."""
    if isinstance(value, dict):
        return value.get(lang) or value.get(DEFAULT_LANG) or next((v for v in value.values() if v), "")
    return "" if value is None else value


def nicedate(lang, d):
    if not d:
        return ""
    return f"{d.day} {MONTHS[lang][d.month - 1]} {d.year}"


# ------------------------------------------------------------------ brand
EMBLEM_PATH = (ROOT / "assets" / "brand" / "emblem.path").read_text().strip()
EMBLEM_BOX = "0 0 1560 1602"


BRAND_COLORS = {"navy": "#003853", "cream": "#dfccb2", "white": "#ffffff"}


def brand_files():
    """SVG files for the emblem and the symbol, one per colour (written into static/img)."""
    files = {}
    for name, col in BRAND_COLORS.items():
        files[f"emblem-{name}.svg"] = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{EMBLEM_BOX}">'
            f'<path fill="{col}" fill-rule="evenodd" d="{EMBLEM_PATH}"/></svg>')
        files[f"mark-{name}.svg"] = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="320 230 920 820">'
            f'<defs><clipPath id="c"><ellipse cx="780" cy="615" rx="455" ry="395"/></clipPath></defs>'
            f'<path clip-path="url(#c)" fill="{col}" fill-rule="evenodd" d="{EMBLEM_PATH}"/></svg>')
    return files


def _brand_img(base, kind, color, cls, alt):
    return Markup(f'<img class="{cls}" src="{base}static/img/{kind}-{color}.svg" alt="{html.escape(alt)}"'
                  f'{"" if alt else " aria-hidden=\"true\""}>')


def star_path(cx, cy, R, rot=0.0):
    """8-point star outline, the same geometry as the logo frame."""
    import math
    pts = []
    for k in range(16):
        r = R if k % 2 == 0 else R * 0.7654
        a = math.radians(rot + k * 22.5 - 90)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return "M" + "L".join(pts) + "Z"


def rosette(cls="rosette"):
    """Large layered star figure for the hero; each ring is drawn in by CSS."""
    rings = []
    for i, (R, rot) in enumerate([(470, 0), (400, 22.5), (330, 0), (262, 22.5), (196, 0), (132, 22.5), (70, 0)]):
        rings.append(f'<path class="ring r{i}" d="{star_path(500, 500, R, rot)}" pathLength="1"/>')
    circles = "".join(f'<circle class="ring c{i}" cx="500" cy="500" r="{r}" pathLength="1"/>' for i, r in enumerate((490, 362, 228)))
    spokes = []
    import math
    for k in range(16):
        a = math.radians(k * 22.5)
        spokes.append(f"M{500 + 70*math.cos(a):.1f},{500 + 70*math.sin(a):.1f}L{500 + 470*math.cos(a):.1f},{500 + 470*math.sin(a):.1f}")
    return Markup(f'<svg class="{cls}" viewBox="0 0 1000 1000" aria-hidden="true">{circles}'
                  f'<path class="ring spokes" d="{"".join(spokes)}" pathLength="1"/>{"".join(rings)}</svg>')


REL_MARK = "@@root@@/"


def make_relative(text, depth):
    """Turn @@root@@/x/ links into ../../x/index.html for a page `depth` folders deep."""
    prefix = "../" * depth

    def fix(m):
        path, _, frag = m.group(1).partition("#")
        if path == "" or path.endswith("/"):
            path += "index.html"
        return prefix + path + ("#" + frag if frag else "")

    return re.sub(re.escape(REL_MARK) + r"""([^"')\s]*)""", fix, text)


class Site:
    def __init__(self, out, base="/", relative=False):
        self.out = Path(out)
        self.relative = relative  # links like ../qabul/index.html: opens without a web server
        if relative:
            self.base = REL_MARK
        else:
            self.base = "/" + base.strip("/") + "/" if base.strip("/") else "/"
        self.env = make_env()
        self.c = load_content()
        self.now = dt.datetime.now(TZ)
        self.written = []

    def path(self, name, *args):
        return ROUTES[name].format(*args)

    def url(self, lang, name, *args):
        return f"{self.base}{lang}/{self.path(name, *args)}"

    def asset(self, rel):
        return f"{self.base}{rel}" if rel else ""

    def link(self, lang, spec):
        """menu.yaml link: page name, page:<slug>, program:<slug>, name#anchor or https://..."""
        spec = str(spec)
        if spec.startswith(("http://", "https://", "tel:", "mailto:")):
            return spec
        spec, _, frag = spec.partition("#")
        kind, _, arg = spec.partition(":")
        name = {"page": "page", "program": "program", "album": "album", "news": "news_detail"}.get(kind) if arg else kind
        u = self.url(lang, name, arg) if arg else self.url(lang, name)
        return u + ("#" + frag if frag else "")

    def search_index(self, lang):
        c, T = self.c, partial(tx, lang)
        items = [(ui.t(k, lang), self.url(lang, k)) for k in
                 ("admissions", "results", "programs", "leadership", "teachers", "news", "events",
                  "gallery", "documents", "contact")]
        items += [(T(p["title"]), self.url(lang, "page", p["slug"])) for p in c["pages"]]
        items += [(T(p["title"]), self.url(lang, "program", p["slug"])) for p in c["programs"]]
        items += [(T(n["title"]), self.url(lang, "news_detail", n["slug"])) for n in c["news"]]
        items += [(T(a["title"]), self.url(lang, "album", a["slug"])) for a in c["albums"]]
        items += [(T(f["q"]), self.url(lang, "admissions") + "#faq") for f in c["adm"].get("faq", [])]
        return [{"t": t_, "u": u} for t_, u in items if t_]

    def render(self, lang, template, rel_path, **ctx):
        c = self.c
        site = c["site"]
        switch_path = "" if rel_path.startswith("_") else rel_path  # 404 page links to home
        menu = {s: [p for p in c["pages"] if p["section"] == s] for s in ("about", "education", "life")}
        nav = c["menu"]
        pinned = next((n for n in c["news"] if n.get("pinned")), None)
        g = dict(
            lang=lang,
            t=lambda k: ui.t(k, lang),
            tx=partial(tx, lang),
            url=partial(self.url, lang),
            asset=self.asset,
            nicedate=partial(nicedate, lang),
            site=site,
            adm=c["adm"],
            menu=menu,
            nav=nav,
            link=partial(self.link, lang),
            emblem=lambda color="navy", cls="emblem", alt="": _brand_img(self.base, "emblem", color, cls, alt),
            mark=lambda color="cream", cls="mark": _brand_img(self.base, "mark", color, cls, ""),
            rosette=rosette,
            search_index=self.search_index(lang),
            pinned=pinned,
            base=self.base,
            year=self.now.year,
            lang_links=[
                {"code": L, "name": ui.LANG_NAMES[L], "url": f"{self.base}{L}/{switch_path}", "active": L == lang}
                for L in LANGS
            ],
        )
        g.update(ctx)
        html_text = self.env.get_template(template).render(**g)
        target = self.out / lang / rel_path / "index.html"
        if self.relative:
            html_text = make_relative(html_text, len(Path(lang, rel_path).parts))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html_text, encoding="utf-8")
        self.written.append(f"{lang}/{rel_path}")

    def build(self):
        problems = check_content(self.c)
        if problems:
            raise SystemExit("Content problems:\n  " + "\n  ".join(problems))
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        shutil.copytree(ROOT / "static", self.out / "static")
        for name, svg in brand_files().items():
            (self.out / "static" / "img" / name).write_text(svg, encoding="utf-8")
        if (ROOT / "assets").exists():
            shutil.copytree(ROOT / "assets", self.out / "assets",
                            ignore=shutil.ignore_patterns("brand", "README.md"))

        c, now = self.c, self.now
        upcoming = [e for e in c["events"] if e["starts"] >= now]
        past = sorted([e for e in c["events"] if e["starts"] < now], key=lambda e: e["starts"], reverse=True)

        for L in LANGS:
            r = partial(self.render, L)
            r("home.html", "", programs=c["programs"][:6], news=c["news"][:5], events=upcoming[:4],
              albums=c["albums"][:6], results=c["results"], leaders=[p for p in c["people"] if p["kind"] == "leader"][:4])
            r("admissions.html", self.path("admissions"))
            r("news_list.html", self.path("news"), news=c["news"])
            for i, post in enumerate(c["news"]):
                more = [n for n in c["news"] if n is not post][:3]
                r("news_detail.html", self.path("news_detail", post["slug"]), post=post, more=more)
            r("events.html", self.path("events"), upcoming=upcoming, past=past[:12])
            r("programs.html", self.path("programs"), programs=c["programs"])
            for p in c["programs"]:
                r("program_detail.html", self.path("program", p["slug"]), program=p)
            r("people.html", self.path("leadership"), kind="leader", title_key="leadership",
              people=[p for p in c["people"] if p["kind"] == "leader"])
            r("people.html", self.path("teachers"), kind="teacher", title_key="teachers",
              people=[p for p in c["people"] if p["kind"] == "teacher"])
            r("gallery.html", self.path("gallery"), albums=c["albums"])
            for a in c["albums"]:
                r("album.html", self.path("album", a["slug"]), album=a)
            r("documents.html", self.path("documents"), documents=c["documents"])
            r("contact.html", self.path("contact"))
            r("results.html", self.path("results"), results=c["results"])
            for p in c["pages"]:
                siblings = [s for s in c["pages"] if s["section"] == p["section"] and p["section"] != "none"]
                r("page.html", self.path("page", p["slug"]), page=p, siblings=siblings)

        if self.relative:  # preview: the root page is the Uzbek home page; no 404/sitemap needed
            home = (self.out / DEFAULT_LANG / "index.html").read_text(encoding="utf-8")
            (self.out / "index.html").write_text(home.replace('"../', '"').replace("'../", "'"), encoding="utf-8")
            return self

        # 404 page (GitHub Pages serves /404.html for unknown addresses)
        self.render(DEFAULT_LANG, "404.html", "_404")
        shutil.move(self.out / DEFAULT_LANG / "_404" / "index.html", self.out / "404.html")
        shutil.rmtree(self.out / DEFAULT_LANG / "_404")
        self.written.remove(f"{DEFAULT_LANG}/_404")

        # root: send visitors to their language (Russian browsers -> /ru/, else /uz/)
        (self.out / "index.html").write_text(f"""<!doctype html>
<html lang="uz"><head><meta charset="utf-8">
<title>{html.escape(tx(DEFAULT_LANG, c['site']['school_name']))}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="{self.base}{DEFAULT_LANG}/">
<script>
var m=(navigator.language||"").slice(0,2)==="ru"?"ru":"uz";
location.replace("{self.base}"+m+"/");
</script>
<meta http-equiv="refresh" content="1; url={self.base}{DEFAULT_LANG}/">
</head><body><a href="{self.base}{DEFAULT_LANG}/">O‘zbekcha</a> · <a href="{self.base}ru/">Русский</a> · <a href="{self.base}en/">English</a></body></html>
""", encoding="utf-8")

        (self.out / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: sitemap.xml\n", encoding="utf-8")
        urls = "".join(f"<url><loc>{self.base}{p}</loc></url>" for p in self.written)
        (self.out / "sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
            encoding="utf-8")
        if (ROOT / "CNAME").exists():
            shutil.copy(ROOT / "CNAME", self.out / "CNAME")
        (self.out / ".nojekyll").write_text("")
        return self


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(ROOT / "dist"))
    ap.add_argument("--base", default="/", help="folder the site is served from, e.g. /izboskan-ima/")
    ap.add_argument("--relative", action="store_true", help="relative links, for previews without a server")
    ap.add_argument("--serve", action="store_true", help="preview at http://127.0.0.1:8000")
    args = ap.parse_args(argv)
    site = Site(args.out, args.base, args.relative).build()
    print(f"Built {len(site.written)} pages into {args.out}")
    if args.serve:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=args.out)
        print("Preview: http://127.0.0.1:8000/  (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()


if __name__ == "__main__":
    sys.exit(main())
