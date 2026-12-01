# Izboskan IMA: school website

A plain, fast website for a state specialized (piima) school, in Uzbek (default),
Russian and English. There is no admin panel and no server: the text lives in simple
files, a script turns them into web pages, and GitHub Pages hosts them for free.

## Pages
- **Home:** "Apply" button, numbers, about, programs, latest news, upcoming events, gallery
- **Admissions (Qabul):** open/closed status, link to ariza.piima.uz, key facts, 4 steps, what you need, safety warning + call centre 1206, exam, important dates, FAQ
- **News** (with category filter), **Events** (upcoming / past), **Study programs**, **Leadership**, **Teachers**, **Photo gallery**, **Documents**
- **Free pages** for the About / Education / School life menus (mission, history, dormitory, clubs…)
- **Contact:** address, phones, email, hours, Telegram and call buttons, map, directions
- A pinned news post shows as a yellow bar on every page

## Where things are
| What | File |
|---|---|
| School name, phone, address, map, social links, numbers | `content/site.yaml` |
| Admissions: open/closed, steps, documents, dates, FAQ | `content/admissions.yaml` |
| News, events, programs, people, pages, gallery, documents | `content/*.yaml` |
| Photos and downloadable files | `assets/` |
| Menu and button words (uz/ru/en) | `ui.py` |
| Look | `templates/`, `static/css/site.css` |

Each text can be written as `{uz: ..., ru: ..., en: ...}`. If Russian or English is
missing, the Uzbek text is shown.

## Commands
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python build.py --serve          # preview at http://127.0.0.1:8000/
.venv/bin/python -m unittest discover -s tests -t .
```

## Publishing

**Vercel:** imported from GitHub (project `izboskan-ima`, https://izboskan-ima.vercel.app). `vercel.json` holds the build settings; every push to `main` redeploys.

**GitHub Pages (alternative):**
Every push to `main` runs the tests and publishes the site (`.github/workflows/pages.yml`).
It also rebuilds nightly so past events move to "past".

- One-time: on GitHub, **Settings → Pages → Build and deployment → Source: GitHub Actions**.
- Address: `https://ulunuur-lab.github.io/izboskan-ima/`
- Own domain later: put the domain in a file named `CNAME` (one line, e.g. `izboskanima.uz`),
  point the domain's DNS to GitHub Pages, then tick **Enforce HTTPS** in Settings → Pages.
