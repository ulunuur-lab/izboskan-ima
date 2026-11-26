# Izboskan IMA school website: project memory

- **Owner** is non-technical and dictates by voice. Explain in plain words, give exact clicks.
- **What:** website for a state specialized school (piima system) in Izboskan district, Andijan. Modelled on alxorazmiyandijon.uz (reviewed Nov 26, 2026). Admissions go through ariza.piima.uz; tuition is free.
- **Second example: muschool.uz** (Millat Umidi, private, reviewed Nov 26). Borrowed its structure, not its look: Results page (`/natijalar/`, `content/results.yaml`: highlights, by-year, top achievers with category filter, olympiad medal counts), "Why parents choose us" 4 reasons and parent/pupil reviews (`site.yaml` `why`, `reviews`), "Bizning natijalarimiz" as the second hero button, founded year in the stats, work hours in the top bar, sticky Call + Apply bar on phones. Not copied: their 2-step lead form (needs a server), video carousel (no videos yet).
- **Decision (Nov 26):** no admin panel. The first version was Django with an admin; the owner dropped the admin, so it became a static site. Claude edits content on request.
- **Stack:** `build.py` (Python + Jinja2 + PyYAML) turns `content/*.yaml` + `templates/` + `static/` + `assets/` into plain HTML in `dist/`. No server, no database.
- **Hosting:** GitHub Pages via `.github/workflows/pages.yml` (tests → build → deploy on push to `main`, nightly rebuild for events). Base path is `/izboskan-ima/` unless a `CNAME` file exists (then `/`). Pages must be set to "Source: GitHub Actions" in repo settings.
- **Languages:** uz (default), ru, en. URLs `/uz/…`, `/ru/…`, `/en/…`. The root `index.html` sends Russian browsers to `/ru/`, everyone else to `/uz/`. Interface words live in `ui.py`; content texts are `{uz, ru, en}` maps with fallback to uz (`tx()` in build.py).
- **Design:** the current look is a placeholder. The owner will send a design to follow. Change `templates/` and `static/css/site.css`; keep the content files and routes.
- **Privacy:** no public grade lookup by child name (the example site had one; it leaks children's marks).
- **Content status:** placeholder (names "Ism Familiya", phone "+998 XX…", approximate map point, guessed school name). Real details must come from the owner.
- **Pupils' names/photos** on the Results page only with parents' permission. All results numbers are samples.
- **Contact:** no form (a static site can't receive it). Telegram + call buttons instead.
- **Commands:** `.venv/bin/python build.py --serve`, `.venv/bin/python -m unittest discover -s tests -t .`
