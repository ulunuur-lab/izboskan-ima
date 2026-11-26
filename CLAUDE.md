# Izboskan IMA school website: project memory

- **Owner** is non-technical and dictates by voice. Explain in plain words, give exact clicks.
- **What:** website for a state specialized school (piima system) in Izboskan district, Andijan. Modelled on alxorazmiyandijon.uz (reviewed Nov 26, 2026). Admissions go through ariza.piima.uz; tuition is free.
- **Stack:** Django 5.2 + django-modeltranslation, SQLite, plain CSS/JS (no build step). Admin at `/admin/` in Uzbek.
- **Languages:** uz (default), ru, en. URLs: `/uz/…`, `/ru/…`, `/en/…`. Fixed interface words are in `school/i18n.py` (`{% t "key" %}`); staff content is translated in the admin (fields in `school/translation.py`).
  - Do not give translated fields a model `default`: modeltranslation treats a value equal to the default as empty and falls back to another language.
- **Code map:** `school/models.py` (all content), `admin.py`, `views.py`, `urls.py`, `templates/school/`, `static/school/css/site.css`, `management/commands/seed_demo.py` (placeholder content), `tests.py`.
- **Privacy:** no public grade lookup by child name (the example site had one; it leaks children's marks).
- **Content status:** everything is placeholder (names "Ism Familiya", phone "+998 XX…", approximate map point). Real school name, logo, photos, contacts must come from the owner.
- **Hosting:** not deployed yet. `deploy/` has setup for an Ubuntu server (nginx + gunicorn + certbot, daily backups). Decision pending: own $6 droplet or share the Mellonbek droplet (64.227.69.130, 1 GB RAM).
- **Commands:** `.venv/bin/python manage.py test school`, `runserver`, `seed_demo [--reset]`.
